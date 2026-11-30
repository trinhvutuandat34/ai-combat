"""OSG own-tree search of the butterfly subtree (osfinal top child 4 = bfly_mode). Registered lab/FINALS_PLAN.md 11-29 05:00 OSG
before any OSG game (Claude, Codex limited); = OSN method on child 4; one side per seed, side alternating
(bf near side-symmetric). Racing, held-out VAL; gate (identity + battery_v340d + new-opponent final) written only if a VAL winner exists.
  python lab/r2_tools/osg.py build | cells | run | gate | report
"""
# ponytail: near-copy of osb.py (different child / pools / cells); fold into one parametric tool if a third mode comes
import copy
import hashlib
import json
import os
import random
import subprocess
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import os1  # noqa: E402  (chdir to the repo root)
from os1 import apply, line, log as _log, play, rank, read_cells, stats, used_seeds  # noqa: E402

BASE = "my_agents/_checkpoints/osfinal.yaml"  # read only
BN = "osfinal"
OUT = "my_agents/_sweep/finals/osg"
OUTF = "lab/results/osg.jsonl"
os1.LOG = "lab/results/osg.log"
SCEN = "butterfly"
IDX, FLAG = 4, "bfly_mode"
VAR = [
    # OSF f01 (aim -750) won search 99 -> 120 W but failed VAL: mx-family specialist (+0.9 pts/game vs mx, -0.14 vs non-mx).
    # Hypothesis: arriving higher breaks the symmetric race vs lineage mirrors; a smaller shift may keep part of it at no non-mx cost.
    ("g01", "bf_turnin aim -1500 -> -1250 ft", [("bf_turnin", "a", "aim_above_ft", -1250)]),
    ("g02", "bf_turnin aim -1500 -> -1000 ft", [("bf_turnin", "a", "aim_above_ft", -1000)]),
    ("g03", "bf_turnin aim -1500 -> -750 ft (OSF f01 re-test, new seeds)", [("bf_turnin", "a", "aim_above_ft", -750)]),
    ("g04", "bf_turnin aim -1500 -> -500 ft", [("bf_turnin", "a", "aim_above_ft", -500)]),
    ("g05", "bf_turnin aim -1500 -> -2000 ft", [("bf_turnin", "a", "aim_above_ft", -2000)]),
]
# G = NON-mx (protected: r2 dG >= -0.02, VAL dG >= -0.02), H = mx lineage mutants. VAL families unused in OSF.
ROUNDS = [("r1", ("sa1", "adv12_v", "bf12_v"), 16, ("mx12", "mx13"), 16),
          ("r2", ("sa1", "adv12_v", "bf12_v"), 16, ("mx12", "mx13"), 16),
          ("val", ("bf11_v", "bf10_v", "fin9_bfadv", "adv10_v"), 32, ("mx9", "mx10"), 16)]
SALT = 11391


def vpath(v):
    return f"{OUT}/osg{v}.yaml"


def cfile(rd):
    return f"lab/_chk/osg_{rd}.txt"


def build():
    from aircombat.engine.factory import load_policy
    os.makedirs(OUT, exist_ok=True)
    src = yaml.safe_load(open(BASE, encoding="utf-8"))
    man = []
    for vid, note, changes in VAR:
        t = copy.deepcopy(src)
        ch = apply(t, IDX, FLAG, changes)
        for i, (a, b) in enumerate(zip(src["selector"], t["selector"])):
            assert (a == b) == (i != IDX), (vid, i)
        assert t.get("doctrine") == src.get("doctrine") and len(t["selector"]) == len(src["selector"])
        name = f"osg{vid}"
        t["agent_name"] = name
        text = f"# {name}: osfinal, butterfly {note} (lab/r2_tools/osg.py)\n" + yaml.safe_dump(t, sort_keys=False)
        p = vpath(vid)
        if os.path.exists(p) and open(p, encoding="utf-8").read() != text:
            sys.exit(f"{p} exists with other content - refusing to overwrite")
        open(p, "w", encoding="utf-8", newline="\n").write(text)
        load_policy(p)
        man.append(f"{hashlib.sha1(text.encode()).hexdigest()[:12]}  {name}  {note}  |  " + "; ".join(ch))
    open(f"{OUT}/MANIFEST.txt", "w", encoding="utf-8", newline="\n").write("\n".join(man) + "\n")
    print("\n".join(man))


def opps(pools):
    return [b for p in pools for b, _ in os1.league.read_list(f"lab/archetypes/{p}.txt")]


def cells():
    if any(os.path.exists(cfile(rd)) for rd, *_ in ROUNDS):
        sys.exit("osg cell files exist - registered, refusing to redraw")
    used, rng, taken = used_seeds(), random.Random(SALT), set()

    def seed():
        while True:
            s = rng.randrange(1, 2 ** 32)
            if s not in used:
                used.add(s)
                return s

    for ri, (rd, gp, ng, hp, nh) in enumerate(ROUNDS):
        G = random.Random(SALT + 10 + ri).sample([o for o in opps(gp) if o not in taken], ng)
        H = random.Random(SALT + 20 + ri).sample([o for o in opps(hp) if o not in taken], nh)
        if rd == "r1":  # r2 draws opponents disjoint from r1
            taken.update(G + H)
        lines = [f"# OSG {rd} cells (lab/FINALS_PLAN.md 11-29 OSG, drawn before any OSG game; newseeds rule salt {SALT};"
                 f" G {'+'.join(gp)} x {ng}, H {'+'.join(hp)} x {nh}; 2 seeds / opp, side alternating)"]
        for lab_, L in (("G", G), ("H", H)):
            for oi, o in enumerate(L):
                for j in range(2):
                    lines.append(f"{o} {seed()} {('blue', 'red')[(oi + j) % 2]} {SCEN}  # {lab_}")
        open(cfile(rd), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
        print(cfile(rd), len(lines) - 1, "cells")


def standings(rds, vs):
    D = os1.load(OUTF)
    cl = [c for rd in rds for c in read_cells(cfile(rd))]
    return {v: stats(D, v, cl, BN) for v in vs}, len(cl)


def report_round(rd, rds, S, ncl, keep, note):
    out = [f"OSG after {rd} (cumulative {'+'.join(rds)}, {ncl} cells) - {note}"]
    out += [line(S[v], "KEEP" if v in keep else "") for v in rank(S)]
    out.append("survivors: " + (" ".join(keep) if keep else "none"))
    txt = "\n".join(out)
    open(f"lab/results/osg_{rd}.txt", "w", encoding="utf-8").write(txt + "\n")
    _log(txt)


def run():
    surv = [f"osg{vid}" for vid, _, _ in VAR]
    _log(f"OSG start, {len(surv)} variants")
    play(cfile("r1"), OUTF, [BASE] + [vpath(v[3:]) for v in surv])
    S, n = standings(("r1",), surv)
    if any(s["miss"] > 0.01 * n for s in S.values()):
        return _log("OSG r1: > 1% missing - abort (rerun resumes)")
    keep = [v for v in rank(S) if S[v]["F"] > 0 and S[v]["deck_v"] <= S[v]["deck_b"] + 1][:3]
    report_round("r1", ("r1",), S, n, keep, "keep top 3 with F > 0 and deckL <= base + 1")
    if keep:
        play(cfile("r2"), OUTF, [BASE] + [vpath(v[3:]) for v in keep])
        S, n = standings(("r1", "r2"), keep)
        keep = [v for v in rank(S) if S[v]["F"] >= 0.05 and S[v]["dG"] >= -0.02 and S[v]["dhp"] >= 0
                and S[v]["deck_v"] <= S[v]["deck_b"] + 1 and S[v]["dn"] <= S[v]["up"]][:2]
        report_round("r2", ("r1", "r2"), S, n, keep,
                     "VAL qualify: F >= +0.05, dG >= -0.02, dHP >= 0, deckL <= base + 1, flips- <= flips+; top 2")
    win = "none"
    if keep:
        play(cfile("val"), OUTF, [BASE] + [vpath(v[3:]) for v in keep])
        S, n = standings(("val",), keep)
        ok = [v for v in rank(S) if S[v]["miss"] == 0 and S[v]["F"] > 0 and S[v]["dG"] >= -0.02 and S[v]["dhp"] >= 0
              and S[v]["deck_v"] <= S[v]["deck_b"] and S[v]["dn"] <= S[v]["up"] + 1]
        report_round("val", ("val",), S, n, ok[:1],
                     "VAL PASS: no missing cell, F > 0, dG >= -0.02, dHP >= 0, deckL <= base, flips- <= flips+ + 1")
        win = ok[0] if ok else "none"
    open("lab/results/osg_winner.txt", "w").write(win + "\n")
    _log(f"OSG winner: {win}")


def gate():
    # ponytail: gate (non-bf identity + battery_v340d >= 117 + new-opponent final) is written only if a VAL winner exists
    win = open("lab/results/osg_winner.txt").read().split()[0]
    _log("OSG gate: no VAL winner - osfinal stays" if win == "none" else f"OSG gate: VAL winner {win}; gate to be registered")


def report():
    vs = [f"osg{vid}" for vid, _, _ in VAR]
    for rds in (("r1",), ("r1", "r2"), ("val",)):
        S, n = standings(rds, vs)
        S = {v: s for v, s in S.items() if s["n"]}
        if S:
            print(f"== {'+'.join(rds)} ({n} cells)")
            for v in rank(S):
                print(line(S[v]))


if __name__ == "__main__":
    {"build": build, "cells": cells, "run": run, "gate": gate, "report": report}[sys.argv[1]]()
