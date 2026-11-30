"""OSN own-tree search of the neutral subtree (blo_15 top child 5 = neutral_mode). Registered lab/FINALS_PLAN.md 11-28 OSN
before any OSN game; own study only. = OSB method on child 5; neutral is side-symmetric (same seed blue / red = same
game), so one side per seed. Racing, held-out VAL, identity + battery gate (OS1 helpers).
  python lab/r2_tools/osn.py build | cells | run | gate | report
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

BASE = "my_agents/_checkpoints/blo_15.yaml"  # read only
BN = "blo_15"
OUT = "my_agents/_sweep/finals/osn"
OUTF = "lab/results/osn.jsonl"
os1.LOG = "lab/results/osn.log"
SCEN = "neutral_duel"
IDX, FLAG = 5, "neutral_mode"
VAR = [
    ("n01", "gun_track track ATA 30 -> 20 deg", [("gun_track", "a", "track_ata_deg", 20)]),
    ("n02", "gun_track envelope ATA 30 -> 40 deg", [("gun_track", ("c", "in_gun_envelope", 0), "ata_deg", 40)]),
    ("n03", "approach lead 0.5 -> 1.0 s", [("approach_lead5", "a", "lead_time_s", 1.0)]),
    ("n04", "one_circle_slow aim +700 -> 0 ft", [("one_circle_slow", "a", "aim_above_ft", 0)]),
    ("n05", "one_circle_slow aim +700 -> +1500 ft", [("one_circle_slow", "a", "aim_above_ft", 1500)]),
    ("n06", "one_circle_slow min speed 230 -> 260 kcas", [("one_circle_slow", os1.OCS, "kcas", 260)]),
    ("n07", "one_circle_slow range 6000 -> 9000 ft", [("one_circle_slow", ("c", "merged", 0), "range_ft", 9000)]),
    ("n08", "press_always g_full_ata 20 -> 35 deg", [("press_always", "a", "g_full_ata_deg", 35)]),
    ("n09", "press_always aim 0 -> +500 ft", [("press_always", "a", "aim_above_ft", 500)]),
    ("n10", "overshoot_control lag 1500 -> 2500 ft", [("overshoot_control", "a", "lag_dist_ft", 2500)]),
]
# (round, generic pools, n generic opps, hard pools, n hard opps); each opponent x 2 fresh seeds, side alternating
ROUNDS = [("r1", ("p2val",), 24, ("a16", "a17", "a18", "a19", "a20", "a21", "a22"), 24),
          ("r2", ("p2val",), 24, ("a16", "a17", "a18", "a19", "a20", "a21", "a22"), 24),
          ("val", ("fin11",), 40, ("a27", "a28", "a29"), 24)]
SALT = 11367


def vpath(v):
    return f"{OUT}/osn{v}.yaml"


def cfile(rd):
    return f"lab/_chk/osn_{rd}.txt"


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
        name = f"osn{vid}"
        t["agent_name"] = name
        text = f"# {name}: blo_15, neutral {note} (lab/r2_tools/osn.py)\n" + yaml.safe_dump(t, sort_keys=False)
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
        sys.exit("osn cell files exist - registered, refusing to redraw")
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
        lines = [f"# OSN {rd} cells (lab/FINALS_PLAN.md 11-28 OSN, drawn before any OSN game; newseeds rule salt {SALT};"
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
    out = [f"OSN after {rd} (cumulative {'+'.join(rds)}, {ncl} cells) - {note}"]
    out += [line(S[v], "KEEP" if v in keep else "") for v in rank(S)]
    out.append("survivors: " + (" ".join(keep) if keep else "none"))
    txt = "\n".join(out)
    open(f"lab/results/osn_{rd}.txt", "w", encoding="utf-8").write(txt + "\n")
    _log(txt)


def run():
    surv = [f"osn{vid}" for vid, _, _ in VAR]
    _log(f"OSN start, {len(surv)} variants")
    play(cfile("r1"), OUTF, [BASE] + [vpath(v[3:]) for v in surv])
    S, n = standings(("r1",), surv)
    if any(s["miss"] > 0.01 * n for s in S.values()):
        return _log("OSN r1: > 1% missing - abort (rerun resumes)")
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
    open("lab/results/osn_winner.txt", "w").write(win + "\n")
    _log(f"OSN winner: {win}")


def gate():
    win = open("lab/results/osn_winner.txt").read().split()[0]
    if win == "none":
        return _log("OSN gate: no VAL winner - blo_15 stays")
    fin, ok = vpath(win[3:]), {}
    idc = os1.league.read_cells("lab/_chk/nx_id.txt")  # 60 cells, none neutral
    play("lab/_chk/nx_id.txt", "lab/results/osn_id.jsonl", [BASE, fin])
    I = os1.load("lab/results/osn_id.jsonl")
    ks = [(o.replace(chr(92), "/"), int(sd), si, sc) for o, sd, si, sc in idc]
    eq = sum((BN, k) in I and (win, k) in I and all(I[(BN, k)][x] == I[(win, k)][x] for x in
                                                   ("tag", "points", "hp_me", "hp_opp", "condition", "time_s")) for k in ks)
    ok["id"] = eq == len(ks) == 60
    _log(f"(id) identity {eq} / {len(ks)}")
    env = dict(os.environ, PYTHONPATH="lab;lab/r2_tools")
    env.pop("AICOMBAT_WEZ_SCHEDULE", None)
    with open("lab/results/osn_batt.log", "a", encoding="utf-8") as lf:
        subprocess.run([os1.PY, "lab/r2_tools/battery.py", fin, f"batt_{win}", "--workers", str(os1.WORKERS)], env=env,
                       stdout=lf, stderr=subprocess.STDOUT)
    p = f"lab/results/batt_{win}.json"
    pts = json.load(open(p))["points"] if os.path.exists(p) else None
    ok["batt"] = pts is not None and pts >= 117
    _log(f"(batt) battery {pts} >= 117")
    _log(f"OSN GATE {win} clauses {ok} => {'PASS' if all(ok.values()) else 'FAIL'} (adoption = user's call)")


def report():
    vs = [f"osn{vid}" for vid, _, _ in VAR]
    for rds in (("r1",), ("r1", "r2"), ("val",)):
        S, n = standings(rds, vs)
        S = {v: s for v, s in S.items() if s["n"]}
        if S:
            print(f"== {'+'.join(rds)} ({n} cells)")
            for v in rank(S):
                print(line(S[v]))


if __name__ == "__main__":
    {"build": build, "cells": cells, "run": run, "gate": gate, "report": report}[sys.argv[1]]()
