"""Round-2 scoring of league rows, paired against a base, with the official keys (docs/RULEBOOK.md 3, 5, 8).

  python lab/r2_tools/r2score.py RESULTS.jsonl [RESULTS2.jsonl ...] --base SUBMIT_apex_v19 --cands a b c
        [--opps FILE] [--seeds FILE] [--per-fam] [--boot 2000]

A PAIR = the same (opponent, seed) played twice in perch_offense geometry: candidate on side blue (attacker) and on
side red (defender). Only pairs where both the candidate and the base have both games are scored, so every number
is paired (identical opponent, seed and role).

Stage-1 league keys, in order (a lower key never overturns a higher one):
  1. points  W 3 / D 1 / L 0; no_contact = L for both (0 points)
  2. mean HP diff per game (my HP - opp HP; a rule-violation loser's HP is already 0 in the rows)
  3. kill wins (health_zero wins)
Live game (semis / finals) = the pair:  wins -> faster won game (timeout win = 300 s) -> summed HP diff -> WEZ time.
Reported also: offense kill time, defense survival time in losses, defense win time.

Two-way cluster bootstrap (opponents and seeds resampled independently) gives a 90 % interval for the paired
points/pair and HP/game differences.
"""
import argparse
import collections
import random
import statistics as S

import freshrows  # also puts lab/ on sys.path for league


def stem(p):
    return p.replace(chr(92), "/").split("/")[-1].rsplit(".", 1)[0]


def load(paths, scen="perch_offense"):
    """rows of the CURRENT candidate / opponent files and environment only (freshrows), keyed by candidate stem.
    Two different files with the same stem would collide, so that is refused."""
    rows, stale, legacy = freshrows.load(paths, scenario=scen)
    print(f"(rows: {len(rows)} current, {stale} stale and {legacy} legacy dropped)")
    R, owner = collections.defaultdict(dict), {}
    for r in rows:
        st = stem(r["cand"])
        if owner.setdefault(st, r["cand"]) != r["cand"]:
            raise SystemExit(f"two candidate files share the stem {st!r}: {owner[st]} and {r['cand']}")
        R[st][(r["opponent"].replace(chr(92), "/"), int(r["seed"]), r["side"])] = r
    return R


def win_time(r):
    return 300.0 if r["condition"] == "timeout" else r["time_s"]


def live(a, d):
    """live-game result of the pair (a = my attack game, d = my defense game): W / L / T. Keys (rulebook 8, 5):
    wins -> faster won game (timeout win = 300 s) -> summed HP diff (league.live_game, 1e-9 tolerance) ->
    tiebreak 1 longer cumulative aim (WEZ) time -> tiebreak 2 lower mean ATA over the game -> T (tiebreak 3, the
    stage-1 seed position, is outside a single pair)."""
    import league
    res = league.live_game(a, d)[0]
    if res:
        return "W" if res > 0 else "L"
    wz = sum(x.get("wez_me", 0.0) - x.get("wez_opp", 0.0) for x in (a, d))
    if abs(wz) > 1e-9:
        return "W" if wz > 0 else "L"
    if all("ata_me" in x and "ata_opp" in x for x in (a, d)):
        da = sum(x["ata_me"] - x["ata_opp"] for x in (a, d)) / 2
        if abs(da) > 1e-9:
            return "W" if da < 0 else "L"
    return "T"

def pts(r):
    return {"W": 3, "D": 1}.get(r["tag"], 0)


def metrics(G, pairs):
    off = [G[(o, s, "blue")] for o, s in pairs]
    dfn = [G[(o, s, "red")] for o, s in pairs]
    games = off + dfn
    lv = collections.Counter(live(G[(o, s, "blue")], G[(o, s, "red")]) for o, s in pairs)
    tag = lambda rs: collections.Counter(r["tag"] for r in rs)
    med = lambda xs: S.median(xs) if xs else float("nan")
    return dict(
        n=len(pairs), pts_pair=sum(map(pts, games)) / len(pairs),
        hp_game=S.mean(r["hp_me"] - r["hp_opp"] for r in games),
        kills=sum(r["tag"] == "W" and r["condition"] == "health_zero" for r in games),
        off=tag(off), dfn=tag(dfn), live=lv,
        kill_t=med([r["time_s"] for r in off if r["tag"] == "W" and r["condition"] == "health_zero"]),
        surv_t=med([r["time_s"] for r in dfn if r["tag"] == "L"]),
        dwin_t=med([win_time(r) for r in dfn if r["tag"] == "W"]),
        dhp_loss=med([r["hp_me"] - r["hp_opp"] for r in dfn if r["tag"] == "L"]),
        def_hp=S.mean(r["hp_me"] - r["hp_opp"] for r in dfn))


def fmt(m):
    o, d, lv = m["off"], m["dfn"], m["live"]
    return (f"pairs {m['n']:4}  pts/pair {m['pts_pair']:.3f}  HP/game {m['hp_game']:+6.2f}  kills {m['kills']:4}  "
            f"OFF {o['W']}-{o['D']}-{o['L']}-{o['X']} kill {m['kill_t']:5.1f}s  "
            f"DEF {d['W']}-{d['D']}-{d['L']}-{d['X']} HP {m['def_hp']:+6.1f} win {m['dwin_t']:5.1f}s "
            f"surv(L) {m['surv_t']:5.1f}s HP(L) {m['dhp_loss']:+6.1f}  live W-L-T {lv['W']}-{lv['L']}-{lv['T']}")


def boot(Gc, Gb, pairs, n, seed=1):
    """two-way (opponent x seed) cluster bootstrap of the paired differences: per-seed geometry effects are as large
    as per-opponent ones, so resampling opponents alone understates the interval."""
    opps = sorted({o for o, _ in pairs}); seeds = sorted({s for _, s in pairs})
    dpt = {p: sum(pts(Gc[p + (sd,)]) - pts(Gb[p + (sd,)]) for sd in ("blue", "red")) for p in pairs}
    dhp = {p: sum((Gc[p + (sd,)]["hp_me"] - Gc[p + (sd,)]["hp_opp"]) - (Gb[p + (sd,)]["hp_me"] - Gb[p + (sd,)]["hp_opp"])
                  for sd in ("blue", "red")) / 2 for p in pairs}
    rng = random.Random(seed)
    dp, dh = [], []
    for _ in range(n):
        oo = collections.Counter(rng.choice(opps) for _ in opps)
        ss = collections.Counter(rng.choice(seeds) for _ in seeds)
        w = {p: oo[p[0]] * ss[p[1]] for p in pairs}
        tw = sum(w.values()) or 1
        dp.append(sum(w[p] * dpt[p] for p in pairs) / tw)
        dh.append(sum(w[p] * dhp[p] for p in pairs) / tw)
    q = lambda xs: (sorted(xs)[int(0.05 * len(xs))], sorted(xs)[int(0.95 * len(xs)) - 1])
    return q(dp), q(dh)


def fam(o):
    s = stem(o)
    return s.split("__")[-1] if "__" in s else s.rsplit("_", 1)[0] if s[-1].isdigit() else s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results", nargs="+")
    ap.add_argument("--base", default="SUBMIT_apex_v19")
    ap.add_argument("--cands", nargs="+", required=True)
    ap.add_argument("--opps"); ap.add_argument("--seeds")
    ap.add_argument("--per-fam", action="store_true")
    ap.add_argument("--boot", type=int, default=2000)
    a = ap.parse_args()
    R = load(a.results)
    keep_o = {l.split("#")[0].split()[0] for l in open(a.opps, encoding="utf-8") if l.split("#")[0].strip()} if a.opps else None
    keep_s = {int(l.split("#")[0]) for l in open(a.seeds, encoding="utf-8") if l.split("#")[0].strip()} if a.seeds else None
    Gb = R[a.base]
    for c in a.cands:
        Gc = R.get(c, {})
        pairs = sorted({(o, s) for (o, s, _) in Gc
                        if all((o, s, sd) in Gc and (o, s, sd) in Gb for sd in ("blue", "red"))
                        and (keep_o is None or o in keep_o) and (keep_s is None or s in keep_s)})
        if not pairs:
            print(f"{c}: no paired rows"); continue
        mb, mc = metrics(Gb, pairs), metrics(Gc, pairs)
        flips = collections.Counter()
        for o, s in pairs:
            for sd in ("blue", "red"):
                tb, tc = Gb[(o, s, sd)]["tag"], Gc[(o, s, sd)]["tag"]
                if tb != tc:
                    flips[("off" if sd == "blue" else "def", "+" if tc == "W" else "-" if tb == "W" else "~")] += 1
            lb, lc = live(Gb[(o, s, "blue")], Gb[(o, s, "red")]), live(Gc[(o, s, "blue")], Gc[(o, s, "red")])
            if lb != lc:
                flips[("live", "+" if lc == "W" else "-" if lb == "W" else "~")] += 1
        (p0, p1), (h0, h1) = boot(Gc, Gb, pairs, a.boot)
        print(f"== {c} vs {a.base}")
        print(f"  base  {fmt(mb)}")
        print(f"  cand  {fmt(mc)}")
        print(f"  d pts/pair {mc['pts_pair'] - mb['pts_pair']:+.3f} [90% {p0:+.3f},{p1:+.3f}]  "
              f"d HP/game {mc['hp_game'] - mb['hp_game']:+.2f} [{h0:+.2f},{h1:+.2f}]  "
              f"flips off +{flips[('off','+')]}/-{flips[('off','-')]} def +{flips[('def','+')]}/-{flips[('def','-')]}"
              f" (other {flips[('def','~')] + flips[('off','~')]}) live +{flips[('live','+')]}/-{flips[('live','-')]}")
        if a.per_fam:
            F = collections.defaultdict(list)
            for p in pairs:
                F[fam(p[0])].append(p)
            for f, ps in sorted(F.items()):
                b, m = metrics(Gb, ps), metrics(Gc, ps)
                print(f"    {f:22} n {len(ps):3}  pts {b['pts_pair']:.2f}->{m['pts_pair']:.2f}  HP {b['hp_game']:+6.1f}->{m['hp_game']:+6.1f}"
                      f"  DEF W {b['dfn']['W']}->{m['dfn']['W']} L {b['dfn']['L']}->{m['dfn']['L']} X {b['dfn']['X']}->{m['dfn']['X']}"
                      f"  live W {b['live']['W']}->{m['live']['W']}")


if __name__ == "__main__":
    main()
