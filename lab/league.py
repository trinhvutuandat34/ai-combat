"""League-format neutral_duel ladder: candidates x archetype opponents x seeds, one game per seed with sides
alternating by seed index (rulebook 3 - the league plays each seed once, 2 of 4 as blue), checkpointed JSONL, and
every game scored pass by pass with lab/league_scan.py.

  python lab/league.py --out lab/results/league_dev_v14.jsonl --opps lab/archetypes/ladder.txt \
      --seeds lab/seeds/league_dev.txt --workers 6 my_agents/SUBMIT_apex_v14.yaml [CAND2.yaml ...]
  python lab/league.py --out RUN.jsonl --report [--base CAND.yaml] [--opps FILE] [--seeds FILE] [CANDS ...]
  python lab/league.py --out lab/results/perch.jsonl --scenario perch_offense --scenario perch_defense --both ...
      (offense / defense: the candidate attacks or defends by side; the report splits results by role)

Opponent file: one YAML path per line, optional '# GROUP' label (report aggregates per group).
Seed file: one integer per line ('#' comments).
Provenance: every row stores a content hash of the candidate and opponent YAML plus a run fingerprint (engine
binaries, config/, jsbsim_data/, lab/arena.py scoring, SCAN_VERSION, LEAGUE_VERSION). Workers load immutable
hash-named snapshots of the YAMLs taken at planning time, so a file edited during a campaign cannot run under a
stale hash. A restart only skips games whose hashes and fingerprint match the current state, and reports ignore
every other row ("stale"). Rows written before provenance existed ("legacy") never count as done; a report shows
them only with --include-legacy, and says so.
Failures (engine, file system, a tree that throws, an unreadable replay) are never scored: they go to
<out>.errors.jsonl, are retried on the next run, and make the run exit non-zero. An incomplete trailing record (a
run killed mid-write) is dropped and its game rerun; corruption elsewhere aborts.
Report: per candidate points, W-D-L(-X), HP diff, kills; per group W-L and pass metrics (window-entry ATA, min ATA,
passes won); node damage; paired comparison against --base (default: first candidate): dHP per game, wins gained
(base did not win, candidate won) and wins lost (base won, candidate did not).
"""
from __future__ import annotations

import argparse
import collections
import contextlib
import hashlib
import io
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "lab"))
TMP = os.path.join(ROOT, "lab", "results", "league_tmp")
SNAP = os.path.join(ROOT, "lab", "results", "league_snap")
LEAGUE_VERSION = 2  # bump when the game setup (_job) or the stored result fields change meaning
FINGERPRINT_DIRS = ("aircombat", "config", "jsbsim_data")


def env_fingerprint():
    """Hash of everything besides the two YAMLs that decides a result or its metrics."""
    import league_scan
    h = hashlib.sha1(f"scan={league_scan.SCAN_VERSION};league={LEAGUE_VERSION}".encode())
    paths = [os.path.join(ROOT, "lab", "arena.py")]
    wez = os.environ.get("AICOMBAT_WEZ_SCHEDULE", "")
    if wez:     # lab-only time-varying gun cone (lab/wezsched.py); unset = the official engine, old hashes unchanged
        h.update(f";wez={wez}".encode())
        paths.append(os.path.join(ROOT, "lab", "wezsched.py"))
    for d in FINGERPRINT_DIRS:
        for dirpath, dirnames, filenames in os.walk(os.path.join(ROOT, d)):
            dirnames[:] = [x for x in dirnames if x != "__pycache__"]
            paths += [os.path.join(dirpath, fn) for fn in filenames if not fn.endswith(".pyc")]
    for p in sorted(paths):
        h.update(os.path.relpath(p, ROOT).replace("\\", "/").encode())
        with open(p, "rb") as f:
            h.update(f.read())
    return h.hexdigest()[:16]


def read_list(path):
    out = []
    for line in open(path, encoding="utf-8"):
        body, _, label = line.partition("#")
        body = body.strip()
        if body:
            out.append((body, label.strip() or None))
    return out


def read_cells(path):
    """'opponent seed side scenario' lines ('#' comments) -> [(opponent, seed, side, scenario)]."""
    out = []
    for body, _ in read_list(path):
        f = body.split()
        if len(f) != 4 or f[2] not in ("blue", "red"):
            raise ValueError(f"{path}: bad cell line {body!r} (want: opponent seed side scenario)")
        out.append((f[0], int(f[1]), f[2], f[3]))
    return out


class Files(dict):
    """path -> (content hash, snapshot path), read once. Missing files -> (None, None)."""

    def __missing__(self, path):
        full = os.path.join(ROOT, path)
        if not os.path.exists(full):
            self[path] = (None, None)
            return self[path]
        with open(full, "rb") as f:
            data = f.read()
        h = hashlib.sha1(data).hexdigest()[:16]
        os.makedirs(SNAP, exist_ok=True)
        snap = os.path.join(SNAP, h + ".yaml")
        if not os.path.exists(snap):
            tmp = f"{snap}.{os.getpid()}.tmp"
            with open(tmp, "wb") as f:
                f.write(data)
            os.replace(tmp, snap)
        self[path] = (h, snap)
        return self[path]

    def hash(self, path):
        return self[path][0]


class HashView(dict):
    """path -> content hash, backed by a Files cache (what plan() / fresh_rows() look up)."""

    def __init__(self, files):
        super().__init__()
        self.files = files

    def __missing__(self, path):
        self[path] = self.files.hash(path)
        return self[path]


def scans(rows):
    """pass-metric dicts of rows that have them (legacy rows may carry a failed scan)."""
    return [r["scan"] for r in rows if r.get("scan") and "passes" in r["scan"]]


def role(scenario, side):
    """The candidate's role: 'duel' in neutral_duel (the only symmetric start, rulebook 3), 'off' / 'def' in the perch
    scenarios (perch_offense puts BLUE 6,000 ft behind red at +100 kt, perch_defense puts RED there). Any other
    scenario (headon, neutral: headings jittered per side) is its own role, named after the scenario."""
    if scenario == "perch_offense":
        return "off" if side == "blue" else "def"
    if scenario == "perch_defense":
        return "def" if side == "blue" else "off"
    return "duel" if scenario == "neutral_duel" else scenario


def _job(job):
    (cand, cand_hash, opp, opp_hash, seed, side, scenario), env, cand_snap, opp_snap, fast = job
    import arena
    import league_scan
    ident = dict(cand=cand, cand_hash=cand_hash, opponent=opp, opp_hash=opp_hash, seed=seed, side=side, env_hash=env)
    if os.environ.get("AICOMBAT_WEZ_SCHEDULE"):
        ident["wez"] = os.environ["AICOMBAT_WEZ_SCHEDULE"]
    if scenario != "neutral_duel":
        ident["scenario"] = scenario   # rows without the field are neutral_duel (all rows before 2026-09-30)
    os.makedirs(TMP, exist_ok=True)
    # fast: no ACMI and no pass scan (~5x quicker; perch games run long). Results are identical, only scan is None.
    acmi = None if fast else os.path.join(TMP, f"{os.getpid()}_{int(time.time() * 1e6)}.acmi")
    devnull = os.open(os.devnull, os.O_WRONLY)
    saved = os.dup(1)
    os.dup2(devnull, 1)
    try:
        import aircombat.engine.match as engine_match
        from aircombat.engine.factory import load_policy, make_pilot
        from aircombat.engine.scenarios import initial_conditions, wez_profile
        # Match.run() renders a debrief PNG after every game; that matplotlib pass cost ~10x the simulation itself
        # and littered the temp folder. The metrics come from the ACMI, so skip it.
        engine_match.auto_debrief = lambda *args, **kwargs: None
        import wezsched
        wezsched.install(engine_match)    # no-op unless AICOMBAT_WEZ_SCHEDULE is set (then it is in `env`)
        # butterfly_low (lab stress test only, 2026-10-26): the butterfly start 8,000 ft lower, so fights reach the deck
        # (real scrims: deck fights / a hard-deck loss the normal lab start almost never produces)
        base = "butterfly" if scenario == "butterfly_low" else scenario
        ic = initial_conditions(base, seed=seed)
        if scenario == "butterfly_low":
            for s in ic.values():
                s["alt"] -= 8000.0
                s["pos"] = (s["pos"][0], s["pos"][1], -s["alt"])
        blue, red = (cand_snap, opp_snap) if side == "blue" else (opp_snap, cand_snap)

        def mk(color, path, s):
            policy, doctrine = load_policy(path)
            return make_pilot(color, s, policy, doctrine)

        t0 = time.time()
        with contextlib.redirect_stdout(io.StringIO()):
            # log_hz only sets the ACMI frame rate: 20 Hz gave the identical result and pass metrics as the
            # default 120 Hz (checked 2026-09-29) at a sixth of the file size.
            res = engine_match.Match(mk("Blue", blue, ic["blue"]), mk("Red", red, ic["red"]), duration_s=300.0,
                                     acmi_path=acmi, progress=False, wall_limit_s=1.0e6, log_hz=20.0,
                                     wez=wez_profile(base)).run()
        wall = time.time() - t0
        tag, pts, hp_me, hp_opp = arena.score(res.condition, res.winner, res.hp_blue, res.hp_red, side)
        sc = None
        if acmi:
            sc = league_scan.scan(acmi, me_color="Blue" if side == "blue" else "Red")
            sc["tag"] = tag
            sc["passes"] = sc["passes"][:8]
    except Exception as exc:
        # Not scored: the failure may belong to the opponent, the engine, the file system or the scanner.
        return dict(ident, failed=True, error=f"{type(exc).__name__}: {exc}")
    finally:
        os.dup2(saved, 1)
        os.close(saved)
        os.close(devnull)
        if acmi:
            try:
                os.remove(acmi)
            except OSError:
                pass
    opp_side = "red" if side == "blue" else "blue"
    wez, ata = res.wez_time or {}, res.ata_mean or {}
    return dict(ident, tag=tag, points=pts, hp_me=hp_me, hp_opp=hp_opp, condition=res.condition,
                time_s=res.time_s, wall=wall, kill=(res.condition == "health_zero" and res.winner == side),
                wez_me=wez.get(side, 0.0), wez_opp=wez.get(opp_side, 0.0),
                ata_me=ata.get(side, 0.0), ata_opp=ata.get(opp_side, 0.0),
                scan_version=league_scan.SCAN_VERSION, scan=sc)


def load_rows(path, repair=False):
    """Parse a results JSONL. An incomplete LAST record (a run killed mid-append) is dropped with a warning; a bad
    record anywhere else raises. repair=True (run mode, before appending) also cuts the incomplete record from the
    file and makes sure the file ends with a newline, so the next append starts on its own line."""
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        text = f.read()
    body = [line for line in text.split("\n") if line.strip()]
    rows, truncated = [], False
    for i, line in enumerate(body):
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            if i != len(body) - 1:
                raise
            truncated = True
            print(f"(incomplete trailing record in {path} dropped; that game will be rerun)")
    if repair and (truncated or (text and not text.endswith("\n"))):
        keep = body[:-1] if truncated else body
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write("".join(x + "\n" for x in keep))
        os.replace(tmp, path)
    return rows


def scen(r):
    return r.get("scenario", "neutral_duel")


def key(r):
    return (r["cand"], r.get("cand_hash"), r["opponent"], r.get("opp_hash"), int(r["seed"]), r["side"], scen(r))


def plan(cands, opps, seeds, hashes, both=False, scenarios=("neutral_duel",), side=None, only_role=None):
    """League schedule: every seed once per scenario with sides alternating by seed index (or both sides with
    both=True, or always `side`), optionally keeping only the games where the candidate has `only_role`.
    `hashes` maps path -> content hash."""
    out = []
    for sc in scenarios:
        for c in cands:
            for o in opps:
                for i, s in enumerate(seeds):
                    sides = ("blue", "red") if both else (side,) if side else ("blue",) if i % 2 == 0 else ("red",)
                    out += [(c, hashes[c], o, hashes[o], s, sd, sc) for sd in sides
                            if only_role is None or role(sc, sd) == only_role]
    return out


ENV_EQUIV = os.path.join(ROOT, "lab", "env_equiv.txt")


def env_equivalents(env):
    """Fingerprints declared result-identical to `env` in lab/env_equiv.txt ('<new> <old>  # evidence' per line).
    Only add a line after a regression run showed every game identical (an SDK drop that rebuilt the binaries
    without changing the simulation)."""
    out = {env}
    if os.path.exists(ENV_EQUIV):
        with open(ENV_EQUIV, encoding="utf-8") as fh:
            for line in fh:
                f = line.split("#", 1)[0].split()
                if len(f) == 2 and f[0] == env:
                    out.add(f[1])
    return out


def fresh_rows(rows, hashes, env):
    """-> (rows whose YAML hashes and run fingerprint match the current state, n_stale, legacy rows)."""
    envs = env_equivalents(env)
    fresh, stale, legacy = [], 0, []
    for r in rows:
        if "cand_hash" not in r:
            legacy.append(r)
        elif (r["cand_hash"] == hashes[r["cand"]] and r["opp_hash"] == hashes[r["opponent"]]
              and r.get("env_hash") in envs):
            fresh.append(r)
        else:
            stale += 1
    return fresh, stale, legacy


def short(p):
    return os.path.splitext(os.path.basename(p))[0]


def paired(R, B):
    """Paired comparison on the games both candidates played: (n, dHP per game, wins gained, wins lost)."""
    common = [q for q in R if q in B]
    if not common:
        return 0, 0.0, 0, 0
    dh = sum((R[q]["hp_me"] - R[q]["hp_opp"]) - (B[q]["hp_me"] - B[q]["hp_opp"]) for q in common)
    gained = sum(B[q]["tag"] != "W" and R[q]["tag"] == "W" for q in common)
    lost = sum(B[q]["tag"] == "W" and R[q]["tag"] != "W" for q in common)
    return len(common), dh / len(common), gained, lost


def live_game(off, de):
    """Round-2 live game (rulebook 8 「현장 경기」) from the candidate's attacking and defending game on one seed ->
    (+1 won / -1 lost / 0 undecided, my wins, opp wins). Keys: wins -> faster won game (a timeout win counts 300 s)
    -> summed HP diff; the aim-time / ATA tiebreak is left undecided (0)."""
    games = (off, de)
    mine = [g for g in games if g["tag"] == "W"]
    theirs = [g for g in games if g["tag"] == "L"]
    if len(mine) != len(theirs):
        return (1 if len(mine) > len(theirs) else -1), len(mine), len(theirs)
    if mine:
        t = lambda g: 300.0 if g["condition"] == "timeout" else g["time_s"]
        tm, to = min(t(g) for g in mine), min(t(g) for g in theirs)
        if abs(tm - to) > 1e-9:
            return (1 if tm < to else -1), len(mine), len(theirs)
    hp = sum(g["hp_me"] - g["hp_opp"] for g in games)
    return (0 if abs(hp) < 1e-9 else 1 if hp > 0 else -1), len(mine), len(theirs)


def pair_lines(R, B=None):
    """Per-seed role pairs (perch_offense, both sides): live-game record, pair points, and paired vs base."""
    pairs = {}
    for (o, s, sd, sc), r in R.items():
        if sc == "perch_offense":
            pairs.setdefault((o, s), {})[sd] = r
    pairs = {k: v for k, v in pairs.items() if len(v) == 2}
    if not pairs:
        return
    res = {k: live_game(v["blue"], v["red"]) for k, v in pairs.items()}
    c = collections.Counter(x[0] for x in res.values())
    pts = sum(v["blue"]["points"] + v["red"]["points"] for v in pairs.values()) / len(pairs)
    php = sum(v[s]["hp_me"] - v[s]["hp_opp"] for v in pairs.values() for s in ("blue", "red")) / len(pairs)
    shape = collections.Counter(f"{x[1]}-{x[2]}" for x in res.values())
    off_t = [v["blue"]["time_s"] for v in pairs.values() if v["blue"]["tag"] == "W"]
    def_t = [v["red"]["time_s"] for v in pairs.values() if v["red"]["tag"] == "L"]
    med = lambda xs: sorted(xs)[len(xs) // 2] if xs else float("nan")
    line = (f"  pairs {len(pairs)}: live games {c[1]}-{c[0]}-{c[-1]} (W-undecided-L)  pts/pair {pts:.2f}  HP/pair {php:+.1f}  "
            f"wins me-opp {dict(sorted(shape.items()))}  median off-kill {med(off_t):.1f}s  median def-death {med(def_t):.1f}s")
    if B is not None:
        bp = {}
        for (o, s, sd, sc), r in B.items():
            if sc == "perch_offense":
                bp.setdefault((o, s), {})[sd] = r
        common = [k for k in pairs if len(bp.get(k, {})) == 2]
        if common:
            br = {k: live_game(bp[k]["blue"], bp[k]["red"])[0] for k in common}
            gained = sum(res[k][0] > br[k] for k in common)
            lost = sum(res[k][0] < br[k] for k in common)
            line += f"  | vs base live games better {gained} worse {lost} on {len(common)}"
    print(line)


def report(rows, base=None, cands=None, groups=None, per_opp=False):
    import league_scan
    groups = groups or {}
    by = collections.OrderedDict()
    for r in rows:
        by.setdefault(r["cand"], {})[(r["opponent"], int(r["seed"]), r["side"], scen(r))] = r
    names = cands or list(by)
    base = base or (names[0] if names else None)
    B = by.get(base, {})
    for c in names:
        R = by.get(c, {})
        if not R:
            continue
        vals = list(R.values())
        cnt = collections.Counter(r["tag"] for r in vals)
        pts = sum(r["points"] for r in vals)
        hp = sum(r["hp_me"] - r["hp_opp"] for r in vals) / len(vals)
        k = sum(bool(r.get("kill")) for r in vals)
        viol = sum(r["condition"] in ("hard_deck", "stall", "disqualified") and r["tag"] != "W" for r in vals)
        legacy = sum("cand_hash" not in r for r in vals)
        cmp_ = ""
        if c != base:
            n, dh, gained, lost = paired(R, B)
            if n:
                cmp_ = f"  vs base: dHP/game {dh:+.2f}  wins gained {gained}  wins lost {lost}  on {n}"
        print(f"{short(c)[:30]:30s} {pts:5d} pts  {cnt['W']}-{cnt['D']}-{cnt['L']}"
              f"{'-' + str(cnt['X']) + 'X' if cnt['X'] else ''}  HP {hp:+6.2f}  K {k}  viol {viol}{cmp_}"
              + (f"  [{legacy} LEGACY rows]" if legacy else ""))
        per = collections.OrderedDict()
        for (o, s, sd, _), r in sorted(R.items(), key=lambda kv: (groups.get(kv[0][0]) or "~", kv[0])):
            per.setdefault(groups.get(o) or "-", []).append(r)
        for g, rs in per.items():
            w = sum(r["tag"] == "W" for r in rs)
            sm = league_scan.summarize(scans(rs))
            ghp = sum(r["hp_me"] - r["hp_opp"] for r in rs) / len(rs)
            print(f"  [{g:10s}] {w:3d}-{len(rs) - w:<3d} HP {ghp:+6.1f} | entry {sm['entry_me']:5.1f}/{sm['entry_opp']:5.1f}"
                  f" ({sm['entry_diff']:+5.1f})  min {sm['min_me']:5.1f}/{sm['min_opp']:5.1f}  won {100 * sm['won']:3.0f}%"
                  f"  p1 {sm['p1_diff']:+5.1f} p2 {sm['p2_diff']:+5.1f}  defK {sm['def_kill']}")
        if scans(vals):
            print(league_scan.fmt_summary(league_scan.summarize(scans(vals)), prefix="  all: "))
        pair_lines(R, B if c != base else None)
        if per_opp:
            by_o = collections.OrderedDict()
            for (o, s, sd, _), r in sorted(R.items(), key=lambda kv: (groups.get(kv[0][0]) or "~", kv[0])):
                by_o.setdefault(o, []).append(r)
            for o, rs in by_o.items():
                w = sum(r["tag"] == "W" for r in rs)
                sm = league_scan.summarize(scans(rs))
                print(f"    {short(o)[:24]:24s} {w:3d}-{len(rs) - w:<3d} HP {sum(r['hp_me'] - r['hp_opp'] for r in rs) / len(rs):+6.1f}"
                      f"  entry {sm['entry_diff']:+5.1f}  won {100 * sm['won']:3.0f}%")


def report_roles(rows, base=None, cands=None, groups=None, per_opp=False):
    """report() once per candidate role (duel / off / def) when the rows mix roles, then all roles together."""
    roles = collections.OrderedDict()
    for r in rows:
        roles.setdefault(role(scen(r), r["side"]), []).append(r)
    if len(roles) <= 1:
        report(rows, base, cands, groups, per_opp)
        return
    for rl, rs in roles.items():
        print(f"===== role {rl} ({len(rs)} games) =====")
        report(rs, base, cands, groups, per_opp)
    print("===== all roles =====")
    report(rows, base, cands, groups, False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--opps", default=None)
    ap.add_argument("--seeds", default=None, help="seed file")
    ap.add_argument("--both", action="store_true", help="play both sides of every seed (default: alternate)")
    ap.add_argument("--side", choices=("blue", "red"), default=None,
                    help="always play this side (screening one role, e.g. --scenario perch_defense --side blue)")
    ap.add_argument("--role", default=None,
                    help="only play the games where the candidate has this role (same schedule, subset): off / def "
                         "(perch), duel (neutral_duel) or the scenario name for headon / neutral")
    ap.add_argument("--scenario", action="append", default=None,
                    help="scenario(s) to play (repeatable; default neutral_duel). Perch scenarios give the candidate "
                         "the attacker or defender role by side; the report splits results by role")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--include-legacy", action="store_true",
                    help="report: also show rows written before provenance existed (flagged LEGACY)")
    ap.add_argument("--base", default=None)
    ap.add_argument("--per-opp", action="store_true", help="also print one line per opponent")
    ap.add_argument("--fast", action="store_true", help="run without ACMI / pass scan (no pass metrics)")
    ap.add_argument("--cells", default=None,
                    help="file of 'opponent seed side scenario' lines: play exactly those games per candidate (paired "
                         "re-tests of chosen games) instead of the opps x seeds product; with --report, keep only "
                         "those games")
    ap.add_argument("cands", nargs="*")
    a = ap.parse_args()
    files = Files()
    hashes = HashView(files)
    env = env_fingerprint()
    groups = {p: g for p, g in read_list(a.opps)} if a.opps else {}
    rows, stale, legacy = fresh_rows(load_rows(a.out, repair=not a.report), hashes, env)
    if stale or legacy:
        print(f"(ignoring {stale} stale rows - YAML, engine, config or scanner changed since - and "
              f"{len(legacy)} legacy rows without provenance" + (", shown as LEGACY)" if a.include_legacy and a.report
                                                                  else ")"))
    if a.report:
        if a.include_legacy:
            rows = legacy + rows    # fresh rows override legacy rows of the same game
        # --opps / --seeds restrict the report to that subset (paired comparisons on a screening set)
        if a.opps:
            rows = [r for r in rows if r["opponent"] in groups]
        if a.seeds:
            keep = {int(s) for s, _ in read_list(a.seeds)}
            rows = [r for r in rows if int(r["seed"]) in keep]
        if a.scenario:
            rows = [r for r in rows if scen(r) in a.scenario]
        if a.cells:
            keep = set(read_cells(a.cells))
            rows = [r for r in rows if (r["opponent"], int(r["seed"]), r["side"], scen(r)) in keep]
        report_roles(rows, a.base, a.cands or None, groups, a.per_opp)
        return 0
    if a.cells:
        cells = [x for x in read_cells(a.cells) if a.role is None or role(x[3], x[2]) == a.role]
        planned = list(dict.fromkeys((c, hashes[c], o, hashes[o], s, sd, sc) for c in a.cands for o, s, sd, sc in cells))
        scenarios = tuple(dict.fromkeys(x[3] for x in read_cells(a.cells)))
    else:
        opps = [p for p, _ in read_list(a.opps)]
        seeds = [int(s) for s, _ in read_list(a.seeds)]
        scenarios = tuple(dict.fromkeys(a.scenario or ("neutral_duel",)))   # a repeated flag must not double the games
        planned = plan(a.cands, opps, seeds, hashes, a.both, scenarios, a.side, a.role)
    if a.role is not None and not planned:
        print(f"no game gives the candidate role {a.role!r} in scenarios {scenarios}")
        return 2
    done = {key(r) for r in rows}
    jobs = [j for j in planned if j not in done]
    print(f"{len(jobs)} games to run ({len(planned) - len(jobs)} of {len(planned)} already in {a.out})", flush=True)
    t0 = time.time()
    failed = 0
    with ProcessPoolExecutor(max_workers=a.workers) as ex, open(a.out, "a", encoding="utf-8") as f, \
            open(a.out + ".errors.jsonl", "a", encoding="utf-8") as ferr:
        futs = [ex.submit(_job, (j, env, files[j[0]][1], files[j[2]][1], a.fast)) for j in jobs]
        for n, fu in enumerate(as_completed(futs), 1):
            r = fu.result()
            if r.get("failed"):
                failed += 1
                ferr.write(json.dumps(r) + "\n")
                ferr.flush()
                print(f"  FAILED (not scored, will retry): {short(r['cand'])} vs {short(r['opponent'])} "
                      f"s{r['seed']} {r['side']}: {r['error']}", flush=True)
                continue
            f.write(json.dumps(r) + "\n")
            f.flush()
            rows.append(r)
            if n % 25 == 0:
                print(f"  {n}/{len(jobs)}  {time.time() - t0:.0f}s", flush=True)
    active = set(planned)
    report_roles([r for r in rows if key(r) in active], a.base, a.cands, groups, a.per_opp)
    if failed:
        print(f"{failed} games FAILED and were not scored - see {a.out}.errors.jsonl; rerun to retry")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
