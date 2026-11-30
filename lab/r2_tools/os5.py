"""OS5 = perch-defence second step on top of the OS3 break-at-once opening (lab/FINALS_PLAN.md 11-23 12:30 "OS5"; rules and
cells registered before any OS5 game). Own study only. With ext_escape's exit raised (OS1 p15 / OS3 p18), def_break_lag
opens nearly every perch-defence game, so its parameters are re-tuned one at a time on top of BASE5. Rules = OS1's
(r1 top 4 with F > 0, r2 top 2 with F > 0 and dG > -0.05, r3 qualify, VAL PASS), all comparisons vs BASE5 on fresh
cells; VAL = val1 non-mut + os1vp children with fresh seeds. The OS5 winner, if any, is gated vs rc3_b2b9 with os1.gate
(final = rc3_b2b9 + the bf pick of OS3's final + the OS5 pdef child) after chain300 ends.
  python lab/r2_tools/os5.py build | cells | run
"""
import copy
import hashlib
import os
import random
import sys
import time

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import os1  # noqa: E402

def _base5():
    """OS5 base = the top-ranked variant of the OS3 dev standings (lab/results/os3_pd_dev.txt, by F)"""
    p = "lab/results/os3_pd_dev.txt"
    if not os.path.exists(p):
        return None
    return f"{os1.OUT}/{open(p, encoding='utf-8').read().splitlines()[1].split()[0]}.yaml"


BASE5 = _base5()
B5 = os.path.basename(BASE5)[:-5] if BASE5 else None
M = os1.MODES["pd"]
DBL = "def_break_lag"
VAR = [("q01", "def_break_lag aim -2000 -> -3000 ft", [(DBL, "a", "aim_above_ft", -3000)]),
       ("q02", "def_break_lag aim -2000 -> -1000 ft", [(DBL, "a", "aim_above_ft", -1000)]),
       ("q03", "def_break_lag lag 3000 -> 1500 ft", [(DBL, "a", "lag_dist_ft", 1500)]),
       ("q04", "def_break_lag lag 3000 -> 5000 ft", [(DBL, "a", "lag_dist_ft", 5000)]),
       ("q05", "def_break_lag g_burst 1.0 -> 0.7", [(DBL, "a", "g_burst", 0.7)]),
       ("q06", "def_break_lag g_full_ata 20 -> 40 deg", [(DBL, "a", "g_full_ata_deg", 40)])]
ROUNDS = [("r1", 20, 1, 20, 1), ("r2", 40, 1, 40, 1), ("r3", 72, 1, 36, 2)]
OUTF = "lab/results/os5_pd.jsonl"
SALT = 11239


def cfile(rd):
    return f"lab/_chk/os5_pd_{rd}.txt"


def build():
    from aircombat.engine.factory import load_policy
    src = yaml.safe_load(open(BASE5, encoding="utf-8"))
    man = []
    for vid, note, changes in VAR:
        t = copy.deepcopy(src)
        ch = os1.apply(t, M["idx"], M["flag"], changes)
        for i, (a, b) in enumerate(zip(src["selector"], t["selector"])):
            assert (a == b) == (i != M["idx"]), (vid, i)
        assert t.get("doctrine") == src.get("doctrine")
        name = f"os5{vid}"
        t["agent_name"] = name
        text = (f"# {name}: {B5} (rc3_b2b9 + pdef ext_escape exit raised), {M['flag']} {note} (lab/r2_tools/os5.py)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
        p = f"{os1.OUT}/{name}.yaml"
        if os.path.exists(p) and open(p, encoding="utf-8").read() != text:
            sys.exit(f"{p} exists with other content - refusing to overwrite")
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        load_policy(p)
        man.append(f"{hashlib.sha1(text.encode()).hexdigest()}  {name}.yaml  pd  {note}  |  " + "; ".join(ch))
    open(f"{os1.OUT}/MANIFEST_os5.txt", "w", encoding="utf-8", newline="\n").write("\n".join(man) + "\n")
    print(len(man), "variants on", BASE5)


def cells():
    if any(os.path.exists(cfile(rd)) for rd, *_ in ROUNDS + [("val",)]):
        sys.exit("os5 cell files exist - registered, refusing to redraw")
    used, rng, fresh = os1.used_seeds(), random.Random(SALT), []
    while len(fresh) < 1000:
        s = rng.randrange(1, 2 ** 32)
        if s not in used:
            used.add(s)
            fresh.append(s)
    it = iter(fresh)
    G, H, VG, VH = os1.pools("pd")
    plan = [(rd, random.Random(26112400 + ri).sample(G, nG), sG, random.Random(26112450 + ri).sample(H, nH), sH)
            for ri, (rd, nG, sG, nH, sH) in enumerate(ROUNDS)] + [("val", VG, 1, VH, 2)]
    for rd, og, sg, oh, sh in plan:
        lines = [f"# OS5 pd {rd} cells (lab/FINALS_PLAN.md 11-23 OS5, drawn before any OS5 game; newseeds rule salt {SALT})"]
        for lab_, opps, s in (("G", og, sg), ("H", oh, sh)):
            for o in opps:
                for _ in range(s):
                    lines.append(f"{o} {next(it)} red perch_offense  # {lab_}")
        open(cfile(rd), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
        print(cfile(rd), len(lines) - 1, "cells")


def standings(rds, vs):
    D = os1.load(OUTF)
    cl = [c for rd in rds for c in os1.read_cells(cfile(rd))]
    return {v: os1.stats(D, v, cl, bn=B5) for v in vs}, len(cl)


def report(rd, rds, S, ncl, keep, note):
    out = [f"OS5 pd after {rd} (cumulative {'+'.join(rds)}, {ncl} cells, vs {B5}) - {note}"]
    out += [os1.line(S[v], "KEEP" if v in keep else "") for v in os1.rank(S)]
    out.append("survivors: " + (" ".join(keep) if keep else "none"))
    open(f"lab/results/os5_pd_{rd}.txt", "w", encoding="utf-8").write("\n".join(out) + "\n")
    os1.log("\n".join(out))


def run():
    os1.WORKERS, os1.LOG = 4, "lab/results/os5.log"
    surv = [f"os5{v}" for v, _, _ in VAR]
    path = lambda v: f"{os1.OUT}/{v}.yaml"
    os1.log(f"OS5 start on {B5}, {len(surv)} variants")
    for ri, rd in enumerate(("r1", "r2", "r3")):
        os1.play(cfile(rd), OUTF, [BASE5] + [path(v) for v in surv])
        rds = ("r1", "r2", "r3")[:ri + 1]
        S, ncl = standings(rds, surv)
        if any(s["miss"] > 0.01 * ncl for s in S.values()):
            os1.log(f"OS5 {rd}: more than 1% of cells missing - abort (rerun to resume)")
            return
        R = os1.rank(S)
        if rd == "r1":
            keep, note = [v for v in R if S[v]["F"] > 0][:4], "keep top 4 with F > 0"
        elif rd == "r2":
            keep, note = [v for v in R if S[v]["F"] > 0 and S[v]["dG"] > -0.05][:2], "keep top 2, F > 0, dG > -0.05"
        else:
            keep = [v for v in R if S[v]["F"] >= 0.05 and S[v]["dG"] >= -0.02 and S[v]["dhp"] >= 0
                    and S[v]["deck_v"] <= S[v]["deck_b"] + 1 and S[v]["dn"] <= S[v]["up"]]
            note = "VAL qualify: OS1 r3 rule"
        report(rd, rds, S, ncl, keep, note)
        surv = keep
        if not surv:
            break
    win = "none"
    if surv:
        os1.play(cfile("val"), OUTF, [BASE5] + [path(v) for v in surv])
        S, ncl = standings(("val",), surv)
        ok = [v for v in os1.rank(S) if S[v]["F"] > 0 and S[v]["dG"] >= -0.02 and S[v]["dhp"] >= 0
              and S[v]["deck_v"] <= S[v]["deck_b"] and S[v]["dn"] <= S[v]["up"] + 2 and S[v]["miss"] <= 0.01 * ncl]
        report("val", ("val",), S, ncl, ok[:1], "VAL PASS: OS1 rule; winner = best F")
        win = ok[0] if ok else "none"
    open("lab/results/os5_pd_winner.txt", "w").write(win + "\n")
    os1.log(f"OS5 pd winner: {win}")
    if win == "none":
        return
    while not os.path.exists("lab/results/os3.done"):
        time.sleep(120)
    import os3
    bf = os3.best("bf", ("os2",))  # = OS3's final bf pick (best VAL F over the OS1 + OS2 bf passers)
    ch = {"pd": win, **({"bf": bf} if bf != "none" else {})}
    os1.log(f"OS5 gate on {ch}")
    os1.WORKERS = 8
    os1.gate(ch)


if __name__ == "__main__":
    {"build": build, "cells": cells, "run": run}[sys.argv[1]]()
