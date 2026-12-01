"""OS1 own-tree search (lab/FINALS_PLAN.md 11-23 06:46 "OS1"; rules + cells registered before any OS1 game). Own study only.
Re-tune of rc3_b2b9's butterfly subtree (bfly_mode, top child [4]) and perch-defence subtree (pdef_mode, [6]) under
the current doctrine. One-at-a-time parameter variants; racing (successive halving) on fresh pre-drawn cells;
fitness F = mean of the generic-pool and hard-pool paired point deltas; held-out validation; then the gate.
Generic archetype opponents only, nothing fitted to replays (rulebook 11).
  python lab/r2_tools/os1.py build          # variants -> my_agents/_sweep/finals/os1/<vid>.yaml + MANIFEST.txt
  python lab/r2_tools/os1.py cells          # held-out hard pools + every round's cells -> lab/_chk/os1_*.txt
  python lab/r2_tools/os1.py run bf|pd      # R1..R3 + VAL with selection (resumable); log lab/results/os1.log
  python lab/r2_tools/os1.py gate           # final tree from the VAL winners: broad / identity / battery / HARD1 info
  python lab/r2_tools/os1.py report bf|pd   # standings so far
"""
import collections
import copy
import glob
import hashlib
import json
import os
import random
import re
import statistics as st
import subprocess
import sys
import time

import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
os.chdir(ROOT)
sys.path[:0] = [ROOT, os.path.join(ROOT, "lab"), os.path.join(ROOT, "lab", "r2_tools")]
import freshrows  # noqa: E402
import league  # noqa: E402

BASE = "my_agents/_sweep/finals/rc3/rc3_b2b9.yaml"  # best checkpoint: read only, never overwritten
BN = "rc3_b2b9"
OUT = "my_agents/_sweep/finals/os1"
PY = os.path.join(ROOT, ".venv", "Scripts", "python.exe")
LOG = "lab/results/os1.log"
WORKERS = 8
HO_BF = ("ho_pure", "headon_stable_low", "approach_lead5")
HO_PD = ("headon_stable_low", "approach_lead5")
OCS = ("c", "below_fighting_speed", 0)

# (vid, note, [(node, target, key, value)]): target "a" = the node's action, "w" = its commit / cooldown wrapper,
# ("c", name, i) = the i-th condition called name in the node's sequence (plain or inverted, document order)
BF = [
    ("b01", "ho_pure window 6500 -> 5500 ft", [("ho_pure", ("c", "merged", 0), "range_ft", 5500)]),
    ("b02", "ho_pure window 6500 -> 8000 ft", [("ho_pure", ("c", "merged", 0), "range_ft", 8000)]),
    ("b03", "ho_pure closing 600 -> 400 fps", [("ho_pure", ("c", "closing", 0), "min_fps", 400)]),
    ("b04", "ho_pure HCA 150 -> 160 deg", [("ho_pure", ("c", "is_head_on", 0), "hca_deg", 160)]),
    ("b05", "ho_pure HCA 150 -> 140 deg", [("ho_pure", ("c", "is_head_on", 0), "hca_deg", 140)]),
    ("b06", "approach lead 0.5 -> 0.25 s", [("approach_lead5", "a", "lead_time_s", 0.25)]),
    ("b07", "approach lead 0.5 -> 1.0 s", [("approach_lead5", "a", "lead_time_s", 1.0)]),
    ("b08", "head-on exit 3000 -> 2500 ft (3 nodes)", [(n, ("c", "merged", 1), "range_ft", 2500) for n in HO_BF]),
    ("b09", "head-on exit 3000 -> 3500 ft (3 nodes)", [(n, ("c", "merged", 1), "range_ft", 3500) for n in HO_BF]),
    ("b10", "headon_stable_low foe below 800 -> 1500 ft", [("headon_stable_low", ("c", "foe_below", 0), "min_ft", 1500)]),
    ("b11", "gun_track track ATA 30 -> 20 deg", [("gun_track", "a", "track_ata_deg", 20)]),
    ("b12", "gun_track track range 3000 -> 2000 ft", [("gun_track", "a", "track_rng_ft", 2000)]),
    ("b13", "gun_track envelope ATA 30 -> 40 deg", [("gun_track", ("c", "in_gun_envelope", 0), "ata_deg", 40)]),
    ("b14", "press_always g_burst 1.0 -> 0.7", [("press_always", "a", "g_burst", 0.7)]),
    ("b15", "one_circle_slow g_burst 1.0 -> 0.7", [("one_circle_slow", "a", "g_burst", 0.7)]),
    ("b16", "one_circle_slow min speed 230 -> 260 kcas", [("one_circle_slow", OCS, "kcas", 260)]),
    ("b17", "one_circle_slow min speed 230 -> 200 kcas", [("one_circle_slow", OCS, "kcas", 200)]),
    ("b18", "one_circle_slow aim 0 -> +700 ft", [("one_circle_slow", "a", "aim_above_ft", 700)]),
    ("b19", "one_circle_slow aim 0 -> -1000 ft", [("one_circle_slow", "a", "aim_above_ft", -1000)]),
    ("b20", "press_always aim 0 -> -1000 ft", [("press_always", "a", "aim_above_ft", -1000)]),
    ("b21", "press_always g_full_ata 20 -> 35 deg", [("press_always", "a", "g_full_ata_deg", 35)]),
    ("b22", "one_circle_slow range 6000 -> 9000 ft", [("one_circle_slow", ("c", "merged", 0), "range_ft", 9000)]),
    ("b23", "def_break_lag aim -500 -> -2000 ft", [("def_break_lag", "a", "aim_above_ft", -2000)]),
    ("b24", "def_break_lag lag 3000 -> 1500 ft", [("def_break_lag", "a", "lag_dist_ft", 1500)]),
    ("b25", "reverse_in commit 8 -> 4 s", [("reverse_in", "w", "duration_s", 4.0)]),
    ("b26", "rd_chase aim +1000 -> 0 ft", [("rd_chase", "a", "aim_above_ft", 0)]),
    ("b27", "bf_turnin until 20 -> 16 s", [("bf_turnin", ("c", "elapsed", 0), "min_s", 16.0)]),
    ("b28", "bf_turnin until merged 6000 -> 8000 ft", [("bf_turnin", ("c", "merged", 0), "range_ft", 8000)]),
]
PD = [
    ("p01", "def_break_lag aim -2000 -> -3000 ft", [("def_break_lag", "a", "aim_above_ft", -3000)]),
    ("p02", "def_break_lag aim -2000 -> -1000 ft", [("def_break_lag", "a", "aim_above_ft", -1000)]),
    ("p03", "def_break_lag lag 3000 -> 1500 ft", [("def_break_lag", "a", "lag_dist_ft", 1500)]),
    ("p04", "def_break_lag lag 3000 -> 5000 ft", [("def_break_lag", "a", "lag_dist_ft", 5000)]),
    ("p05", "def_break_lag g_burst 1.0 -> 0.7", [("def_break_lag", "a", "g_burst", 0.7)]),
    ("p06", "approach lead 0.5 -> 0.25 s", [("approach_lead5", "a", "lead_time_s", 0.25)]),
    ("p07", "approach lead 0.5 -> 1.0 s", [("approach_lead5", "a", "lead_time_s", 1.0)]),
    ("p08", "approach HCA 120 -> 140 deg", [("approach_lead5", ("c", "is_head_on", 0), "hca_deg", 140)]),
    ("p09", "head-on exit 3000 -> 2500 ft (2 nodes)", [(n, ("c", "merged", 1), "range_ft", 2500) for n in HO_PD]),
    ("p10", "gun_track track ATA 30 -> 20 deg", [("gun_track", "a", "track_ata_deg", 20)]),
    ("p11", "one_circle_slow aim +700 -> 0 ft", [("one_circle_slow", "a", "aim_above_ft", 0)]),
    ("p12", "one_circle_slow aim +700 -> +1500 ft", [("one_circle_slow", "a", "aim_above_ft", 1500)]),
    ("p13", "one_circle_slow min speed 230 -> 260 kcas", [("one_circle_slow", OCS, "kcas", 260)]),
    ("p14", "press_always g_burst 1.0 -> 0.7", [("press_always", "a", "g_burst", 0.7)]),
    ("p15", "ext_escape until 4000 -> 6000 ft", [("ext_escape", ("c", "merged", 1), "range_ft", 6000)]),
    ("p16", "def_break_lag defensive aspect 120 -> 135 deg", [("def_break_lag", ("c", "is_defensive", 0), "aspect_deg", 135)]),
]
# rounds: (name, generic opps, seeds each, hard opps, seeds each); "val" = every held-out opponent
MODES = {
    "bf": dict(idx=4, flag="bfly_mode", scen="butterfly", sides=("blue", "red"), var=BF, keep1=6,
               rounds=[("r1", 12, 2, 12, 2), ("r2", 24, 2, 24, 2), ("r3", 48, 2, 24, 4)], val=(2, 4)),
    "pd": dict(idx=6, flag="pdef_mode", scen="perch_offense", sides=("red",), var=PD, keep1=4,
               rounds=[("r1", 20, 1, 20, 1), ("r2", 40, 1, 40, 1), ("r3", 72, 1, 36, 2)], val=(1, 2)),
}
DEV = ("r1", "r2", "r3")
SEED_SALT = 11238
MUT = {"bf": ("lab/archetypes/os1vb", 26112321, ["--force", "slant_ft_hi"]), "pd": ("lab/archetypes/os1vp", 26112322, [])}


def log(*a):
    s = time.strftime("%m-%d %H:%M:%S ") + " ".join(map(str, a))
    print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(s + "\n")


def vpath(vid):
    return f"{OUT}/os1{vid}.yaml"


# ---------------------------------------------------------------------------------------------------------- build
def items(sel):
    """mode selector -> [(wrapper or None, sequence list, action name or None)]"""
    out = []
    for it in sel:
        w = next((it[k] for k in ("commit", "cooldown") if k in it), None)
        seq = w["child"].get("sequence") if w else it.get("sequence", [it] if "action" in it else None)
        name = seq[-1].get("action", {}).get("name") if seq and isinstance(seq[-1], dict) else None
        out.append((w, seq, name))
    return out


def conds(seq, cname):
    out = []
    for x in seq:
        c = x.get("condition") if isinstance(x, dict) else None
        if c is None and isinstance(x, dict) and isinstance(x.get("inverter"), dict):
            c = x["inverter"].get("condition")
        if isinstance(c, dict) and c.get("name") == cname:
            out.append(c)
    return out


def apply(t, idx, flag, changes):
    top = t["selector"][idx]["sequence"]
    assert top[0]["commit"]["name"] == flag, top[0]["commit"]["name"]
    its, log_ = items(top[1]["selector"]), []
    for node, tgt, key, val in changes:
        hit = [(w, s) for w, s, n in its if n == node]
        assert len(hit) == 1, (node, len(hit))
        w, s = hit[0]
        if tgt == "a":
            d = s[-1]["action"]
        elif tgt == "w":
            d = w
        else:
            cs = conds(s, tgt[1])
            d = cs[tgt[2]]
        assert key in d and d[key] != val, (node, tgt, key, d.get(key), val)
        log_.append(f"{node}.{tgt if isinstance(tgt, str) else tgt[1] + str(tgt[2])}.{key} {d[key]} -> {val}")
        d[key] = val
    return log_


def build():
    from aircombat.engine.factory import load_policy
    os.makedirs(OUT, exist_ok=True)
    src = yaml.safe_load(open(BASE, encoding="utf-8"))
    man = []
    for mode, m in MODES.items():
        for vid, note, changes in m["var"]:
            t = copy.deepcopy(src)
            ch = apply(t, m["idx"], m["flag"], changes)
            for i, (a, b) in enumerate(zip(src["selector"], t["selector"])):
                assert (a == b) == (i != m["idx"]), (vid, i)
            assert t.get("doctrine") == src.get("doctrine") and len(t["selector"]) == len(src["selector"])
            name = f"os1{vid}"
            t["agent_name"] = name
            text = (f"# {name}: rc3_b2b9, {m['flag']} {note} (lab/r2_tools/os1.py)\n"
                    + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
            p = vpath(vid)
            if os.path.exists(p) and open(p, encoding="utf-8").read() != text:
                sys.exit(f"{p} exists with other content - refusing to overwrite (registered variants)")
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            load_policy(p)
            man.append(f"{hashlib.sha1(text.encode()).hexdigest()}  {name}.yaml  {mode}  {note}  |  " + "; ".join(ch))
    open(f"{OUT}/MANIFEST.txt", "w", encoding="utf-8", newline="\n").write("\n".join(man) + "\n")
    print(len(man), "variants ->", OUT)


# ---------------------------------------------------------------------------------------------------------- cells
def slant(p):
    return "slant_ft_hi" in open(p, encoding="utf-8").readlines()[1]


def pool(path, hard_slant=False):
    out = [b for b, _ in league.read_list(path) if "_mut/" not in b.replace(chr(92), "/")]
    return [b for b in out if slant(b)] if hard_slant else out


def pools(mode):
    """(dev generic, dev hard, val generic, val hard); mut excluded (near-mirrors of our own tree)"""
    bf = mode == "bf"
    return (pool("lab/archetypes/scan1.txt"), pool("lab/archetypes/evo1.txt", bf),
            pool("lab/archetypes/val1.txt"), pool(MUT[mode][0] + ".txt", bf))


def used_seeds():
    """= the scratchpad newseeds.py rule: every seed in lab/_chk, lab/seeds and lab/results rows is used"""
    used = set()
    for p in glob.glob("lab/_chk/*.txt") + glob.glob("lab/seeds/*.txt"):
        for ln in open(p, encoding="utf-8", errors="replace"):
            used.update(int(x) for x in re.findall(r"\b\d{5,10}\b", ln.split("#")[0]))
    for p in glob.glob("lab/results/**/*.jsonl", recursive=True):
        for ln in open(p, encoding="utf-8", errors="replace"):
            mm = re.search(r'"seed": (\d+)', ln)
            if mm:
                used.add(int(mm.group(1)))
    return used


def cfile(mode, rd):
    return f"lab/_chk/os1_{mode}_{rd}.txt"


def cells():
    for mode, (out, seed, extra) in MUT.items():
        if not os.path.exists(out + ".txt"):
            subprocess.run([PY, "lab/r2_tools/mutate.py", "--parents", "lab/_chk/evo1_parents.txt", "--seed", str(seed),
                            "--per", "2", "--genes", "3", "--out", out] + extra, check=True)
    files = [cfile(mo, rd) for mo, m in MODES.items() for rd in DEV + ("val", "gate")]
    if any(os.path.exists(f) for f in files):
        sys.exit("os1 cell files exist - registered, refusing to redraw")
    used, rng, fresh = used_seeds(), random.Random(SEED_SALT), []
    while len(fresh) < 5000:
        s = rng.randrange(1, 2 ** 32)
        if s not in used:
            used.add(s)
            fresh.append(s)
    it = iter(fresh)
    gate_opps = [b for b, _ in league.read_list("lab/_chk/rc2_gate_opps.txt")]
    for mi, (mode, m) in enumerate(MODES.items()):
        G, H, VG, VH = pools(mode)
        if mode == "bf":
            assert all(slant(p) for p in VH), "bf held-out hard pool must be slant-mutated"
        plan = [(rd, random.Random(26112300 + 10 * mi + ri).sample(G, nG), sG,
                 random.Random(26112350 + 10 * mi + ri).sample(H, nH), sH)
                for ri, (rd, nG, sG, nH, sH) in enumerate(m["rounds"])]
        plan += [("val", VG, m["val"][0], VH, m["val"][1]), ("gate", gate_opps, 2, [], 0)]
        for rd, og, sg, oh, sh in plan:
            lines = [f"# OS1 {mode} {rd} cells (lab/FINALS_PLAN.md 11-23 OS1, drawn before any OS1 game; seeds = "
                     f"newseeds rule, salt {SEED_SALT}; opponent draw Random(2611230x/2611235x))"]
            for lab_, opps, s in (("G", og, sg), ("H", oh, sh)):
                for o in opps:
                    for j in range(s):
                        lines.append(f"{o} {next(it)} {m['sides'][j % len(m['sides'])]} {m['scen']}  # {lab_}")
            open(cfile(mode, rd), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
            print(cfile(mode, rd), len(lines) - 1, "cells")


def read_cells(path):
    out = []
    for ln in open(path, encoding="utf-8"):
        body, _, lab_ = ln.partition("#")
        f = body.split()
        if f:
            out.append((f[0].replace(chr(92), "/"), int(f[1]), f[2], f[3], lab_.strip()))
    return out


# ---------------------------------------------------------------------------------------------------------- score
nm = lambda r: os.path.basename(r["cand"].replace(chr(92), "/"))[:-5]
key = lambda r: (r["opponent"].replace(chr(92), "/"), int(r["seed"]), r["side"], league.scen(r))
hp = lambda r: r["hp_me"] - r["hp_opp"]
deck = lambda r: r["tag"] == "L" and r["condition"] == "hard_deck"


def load(*files):
    D = {}
    rr, stale, _ = freshrows.load([f for f in files if os.path.exists(f)])
    if stale:
        log("stale rows ignored", stale)
    for r in rr:
        D[(nm(r), key(r))] = r
    return D


def boot_opp(ks, f, n=4000):
    by = collections.defaultdict(list)
    for k in ks:
        by[k[0]].append(f(k))
    us, rng = list(by), random.Random(1)
    out = sorted(st.mean([x for u in (rng.choice(us) for _ in us) for x in by[u]]) for _ in range(n))
    return out[int(0.025 * n)], out[int(0.975 * n)]


def stats(D, v, cl, bn=BN):
    ks = [c for c in cl if (bn, c[:4]) in D and (v, c[:4]) in D]
    B, C = (lambda c: D[(bn, c[:4])]), (lambda c: D[(v, c[:4])])
    dp = lambda c: C(c)["points"] - B(c)["points"]
    g = [dp(c) for c in ks if c[4] == "G"]
    h = [dp(c) for c in ks if c[4] == "H"]
    s = dict(v=v, n=len(ks), miss=len(cl) - len(ks), nG=len(g), nH=len(h),
             dG=st.mean(g) if g else 0.0, dH=st.mean(h) if h else 0.0, dpts=st.mean(map(dp, ks)) if ks else 0.0,
             dhp=st.mean(hp(C(c)) - hp(B(c)) for c in ks) if ks else 0.0,
             up=sum(C(c)["tag"] == "W" and B(c)["tag"] != "W" for c in ks),
             dn=sum(B(c)["tag"] == "W" and C(c)["tag"] != "W" for c in ks),
             deck_b=sum(deck(B(c)) for c in ks), deck_v=sum(deck(C(c)) for c in ks),
             wb=sum(B(c)["tag"] == "W" for c in ks), wv=sum(C(c)["tag"] == "W" for c in ks),
             same=sum(all(B(c)[x] == C(c)[x] for x in ("tag", "hp_me", "hp_opp", "time_s")) for c in ks))
    s["F"] = (s["dG"] + s["dH"]) / 2 if g and h else s["dpts"]
    s["ci"] = boot_opp([c for c in ks], dp) if ks else (0.0, 0.0)
    return s


def line(s, note=""):
    return ("%-7s n %4d (G %3d H %3d) F %+.3f  dG %+.3f dH %+.3f  dpts %+.3f opp-CI [%+.3f,%+.3f] dHP %+6.1f  "
            "W %d -> %d flips +%d/-%d deckL %d -> %d same %d miss %d  %s") % (
        s["v"], s["n"], s["nG"], s["nH"], s["F"], s["dG"], s["dH"], s["dpts"], s["ci"][0], s["ci"][1], s["dhp"],
        s["wb"], s["wv"], s["up"], s["dn"], s["deck_b"], s["deck_v"], s["same"], s["miss"], note)


def rank(S):
    return sorted(S, key=lambda v: (-S[v]["F"], -S[v]["dhp"], v))


def outf(mode):
    return f"lab/results/os1_{mode}.jsonl"


DRY = False  # smoke test of the gate plumbing: plan files, play nothing


def play(cf, out, trees):
    if DRY:
        log("DRY play", cf, "->", out, len(trees), "trees")
        return
    env = dict(os.environ, PYTHONPATH="lab;lab/r2_tools")
    env.pop("AICOMBAT_WEZ_SCHEDULE", None)
    cmd = [PY, "lab/league.py", "--cells", cf, "--workers", str(WORKERS), "--fast", "--out", out] + list(trees)
    for attempt in (1, 2):
        with open(out[:-6] + ".log", "a", encoding="utf-8") as lf:
            rc = subprocess.run(cmd, env=env, stdout=lf, stderr=subprocess.STDOUT).returncode
        log("league", cf, "->", out, "trees", len(trees), "exit", rc, "attempt", attempt)
        if rc == 0:
            return
    log("league failures remain after retry:", cf)


def standings(mode, rds, vs):
    D = load(outf(mode))
    cl = [c for rd in rds for c in read_cells(cfile(mode, rd))]
    return {v: stats(D, v, cl) for v in vs}, len(cl)


def report_round(mode, rd, rds, S, ncl, keep, note):
    out = [f"OS1 {mode} after {rd} (cumulative {'+'.join(rds)}, {ncl} cells) - {note}"]
    out += [line(S[v], "KEEP" if v in keep else "") for v in rank(S)]
    out.append("survivors: " + (" ".join(keep) if keep else "none"))
    txt = "\n".join(out)
    open(f"lab/results/os1_{mode}_{rd}.txt", "w", encoding="utf-8").write(txt + "\n")
    log(txt)


def run(mode):
    m = MODES[mode]
    surv = [f"os1{vid}" for vid, _, _ in m["var"]]
    log(f"OS1 {mode} start, {len(surv)} variants")
    for ri, rd in enumerate(DEV):
        play(cfile(mode, rd), outf(mode), [BASE] + [f"{OUT}/{v}.yaml" for v in surv])
        rds = DEV[:ri + 1]
        S, ncl = standings(mode, rds, surv)
        if any(s["miss"] > 0.01 * ncl for s in S.values()):
            log(f"OS1 {mode} {rd}: more than 1% of cells missing - abort (rerun to resume)")
            return
        R = rank(S)
        if rd == "r1":
            keep = [v for v in R if S[v]["F"] > 0][:m["keep1"]]
            note = f"keep top {m['keep1']} with F > 0"
        elif rd == "r2":
            keep = [v for v in R if S[v]["F"] > 0 and S[v]["dG"] > -0.05][:2]
            note = "keep top 2 with F > 0 and dG > -0.05"
        else:
            keep = [v for v in R if S[v]["F"] >= 0.05 and S[v]["dG"] >= -0.02 and S[v]["dhp"] >= 0
                    and S[v]["deck_v"] <= S[v]["deck_b"] + 1 and S[v]["dn"] <= S[v]["up"]]
            note = "VAL qualify: F >= +0.05, dG >= -0.02, dHP >= 0, deckL <= base + 1, flips- <= flips+"
        report_round(mode, rd, rds, S, ncl, keep, note)
        surv = keep
        if not surv:
            break
    win = "none"
    if surv:
        play(cfile(mode, "val"), outf(mode), [BASE] + [f"{OUT}/{v}.yaml" for v in surv])
        S, ncl = standings(mode, ("val",), surv)
        ok = [v for v in rank(S) if S[v]["F"] > 0 and S[v]["dG"] >= -0.02 and S[v]["dhp"] >= 0
              and S[v]["deck_v"] <= S[v]["deck_b"] and S[v]["dn"] <= S[v]["up"] + 2 and S[v]["miss"] <= 0.01 * ncl]
        report_round(mode, "val", ("val",), S, ncl, ok[:1],
                     "VAL PASS: F > 0, dG >= -0.02, dHP >= 0, deckL <= base, flips- <= flips+ + 2; winner = best F")
        win = ok[0] if ok else "none"
    open(f"lab/results/os1_{mode}_winner.txt", "w").write(win + "\n")
    log(f"OS1 {mode} winner: {win}")


# ---------------------------------------------------------------------------------------------------------- gate
ID_SETS = {"neutral_duel": "b2b9i_neu", "patt": "b2b9i_patt", "pdef": "b2b9i_pdef", "butterfly": "b2b9i_bf",
           "back_to_back": "b2b9g_b2b"}


def gate(ch=None):
    from aircombat.engine.factory import load_policy
    if ch is None:
        win = {mo: open(f"lab/results/os1_{mo}_winner.txt").read().split()[0] for mo in MODES}
        ch = {mo: w for mo, w in win.items() if w != "none"}
    if not ch:
        log("OS1 gate: no VAL winner - rc3_b2b9 stays")
        return
    t = yaml.safe_load(open(BASE, encoding="utf-8"))
    for mo, w in ch.items():
        t["selector"][MODES[mo]["idx"]] = yaml.safe_load(open(f"{OUT}/{w}.yaml", encoding="utf-8"))["selector"][MODES[mo]["idx"]]
    name = "os1f_" + "".join(ch.get(mo, "os1x")[3:] for mo in MODES)
    t["agent_name"] = name
    fin = f"{OUT}/{name}.yaml"
    with open(fin, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: rc3_b2b9 + OS1 winners {ch} (lab/r2_tools/os1.py gate)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    load_policy(fin)
    log("OS1 gate start", fin)
    ok = {}
    # (a) broad: rc2_gate_opps x 2 fresh seeds per changed mode, base + final
    D, cl = {}, []
    for mo in ch:
        play(cfile(mo, "gate"), f"lab/results/os1g_{mo}.jsonl", [BASE, fin])
        D.update(load(f"lab/results/os1g_{mo}.jsonl"))
        cl += [c for c in read_cells(cfile(mo, "gate"))]
    s = stats(D, name, cl)
    per = {mo: stats(D, name, read_cells(cfile(mo, "gate"))) for mo in ch}
    log("(a) broad pooled " + line(s))
    for mo, x in per.items():
        log(f"(a) broad {mo} " + line(x))
    ok["a"] = (s["miss"] == 0 and s["dpts"] > 0 and s["ci"][0] > -0.05 and s["dhp"] >= 0 and s["deck_v"] <= s["deck_b"]
               and all(x["dpts"] >= -0.02 for x in per.values()))
    # (b) identity on every unchanged scenario: final rows == rc3_b2b9 rows (tag, points, HP, condition, time)
    skip = {"bf": "butterfly", "pd": "pdef"}
    idopps = {b.replace(chr(92), "/") for b, _ in league.read_list("lab/_chk/b2b9_id_opps.txt")}
    idc, ref = [], {}
    for sc, f in ID_SETS.items():
        if sc in [skip[mo] for mo in ch]:
            continue
        R = load(f"lab/results/{f}.jsonl")
        for (n, k), r in R.items():
            if n == BN and (f != "b2b9g_b2b" or k[0] in idopps):  # b2b9g_b2b: 166 opps, identity = 12 id opps
                ref[k] = r
                idc.append(k)
    cf = "lab/_chk/os1_id_cells.txt"
    open(cf, "w", encoding="utf-8", newline="\n").write(
        "# OS1 gate identity cells = rc3_b2b9 rows of " + ", ".join(ID_SETS.values()) + " (unchanged scenarios)\n"
        + "\n".join(f"{o} {sd} {si} {sc}" for o, sd, si, sc in idc) + "\n")
    play(cf, "lab/results/os1i.jsonl", [fin])
    I = load("lab/results/os1i.jsonl")
    eq = sum((name, k) in I and all(I[(name, k)][x] == ref[k][x] for x in
                                    ("tag", "points", "hp_me", "hp_opp", "condition", "time_s")) for k in idc)
    ok["b"] = eq == len(idc) > 0
    log(f"(b) identity {eq} / {len(idc)} rows identical on unchanged scenarios")
    # (c) lab battery >= 117 (= rc3_b2b9)
    env = dict(os.environ, PYTHONPATH="lab;lab/r2_tools")
    env.pop("AICOMBAT_WEZ_SCHEDULE", None)
    with open("lab/results/os1_batt.log", "a", encoding="utf-8") as lf:
        DRY or subprocess.run([PY, "lab/r2_tools/battery.py", fin, f"batt_{name}", "--workers", str(WORKERS)], env=env,
                       stdout=lf, stderr=subprocess.STDOUT)
    p = f"lab/results/batt_{name}.json"
    pts = json.load(open(p))["points"] if os.path.exists(p) else None
    ok["c"] = pts is not None and pts >= 117
    log(f"(c) battery {pts} >= 117")
    # info (no veto): HARD1 stress cells of the changed scenarios vs the rc3_b2b9 hard1s rows
    hf = {"bf": "hard1s_bf", "pd": "hard1s_pdef"}
    hc, H = [], {}
    for mo in ch:
        R = load(f"lab/results/{hf[mo]}.jsonl")
        H.update(R)
        hc += [k + ("H",) for (n, k) in R if n == BN]
    cf = "lab/_chk/os1_h1_cells.txt"
    open(cf, "w", encoding="utf-8", newline="\n").write("# OS1 gate HARD1 info cells (rc3_b2b9 hard1s rows)\n"
                                                         + "\n".join(f"{c[0]} {c[1]} {c[2]} {c[3]}" for c in hc) + "\n")
    play(cf, "lab/results/os1h.jsonl", [fin])
    H.update(load("lab/results/os1h.jsonl"))
    log("info HARD1 " + line(stats(H, name, hc)))
    log(f"OS1 GATE {name} clauses {ok} => {'PASS' if all(ok.values()) else 'FAIL'} (adoption = user's call)")


def report(mode):
    vs = [f"os1{vid}" for vid, _, _ in MODES[mode]["var"]]
    for rds in (DEV[:1], DEV[:2], DEV, ("val",)):
        S, ncl = standings(mode, rds, vs)
        S = {v: s for v, s in S.items() if s["n"]}
        if S:
            print(f"== {mode} {'+'.join(rds)} ({ncl} cells)")
            for v in rank(S):
                print(line(S[v]))


if __name__ == "__main__":
    cmd = sys.argv[1]
    {"build": build, "cells": cells, "gate": gate}.get(cmd, lambda: None)()
    if cmd in ("run", "report"):
        (run if cmd == "run" else report)(sys.argv[2])
