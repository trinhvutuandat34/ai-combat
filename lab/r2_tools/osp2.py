"""OSP2 own-tree search of the perch-ATTACK tree (ospp07 top children 7-23 = the default tree; only perch attack uses it,
children 0-6 latch first everywhere else). Registered lab/FINALS_PLAN.md 11-28 OSP2 before any OSP2 game; own study only.
One-at-a-time parameter variants, racing on cells, held-out VAL, identity + battery gate (OS1 helpers).
  python lab/r2_tools/osp2.py build | cells | run | gate | report
"""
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
from os1 import conds, items, line, log as _log, play, rank, read_cells, stats  # noqa: E402

BASE = "my_agents/_checkpoints/ospp07.yaml"  # read only
BN = "ospp07"
OUT = "my_agents/_sweep/finals/osp2"
OUTF = "lab/results/osp2.jsonl"
os1.LOG = "lab/results/osp2.log"
G78 = ("recover_deck_stab", "recover_hard_deck")
G789 = G78 + ("recover_fast_dive",)
VAR = [
    ("p01", "press_always aim +500 -> +300 ft", [("press_always", "a", "aim_above_ft", 300)]),
    ("p02", "press_always aim +500 -> +800 ft", [("press_always", "a", "aim_above_ft", 800)]),
    ("p03", "press_always aim +500 -> +1000 ft", [("press_always", "a", "aim_above_ft", 1000)]),
    ("p04", "rd_chase aim +1000 -> +500 ft (OSP p02)", [("rd_chase", "a", "aim_above_ft", 500)]),
]

SALT = 11370


def vpath(v):
    return f"{OUT}/osp2{v}.yaml"


def apply_top(t, changes):
    its, out = [(k, w, s, n) for k, (w, s, n) in enumerate(items(t["selector"])) if k >= 7], []
    for node, tgt, key, val in changes:
        hit = [(w, s) for k, w, s, n in its if n == node]
        assert len(hit) == 1, (node, len(hit))
        w, s = hit[0]
        d = s[-1]["action"] if tgt == "a" else (w if tgt == "w" else conds(s, tgt[1])[tgt[2]])
        assert key in d and d[key] != val, (node, tgt, key, d.get(key), val)
        out.append(f"{node}.{tgt if isinstance(tgt, str) else tgt[1] + str(tgt[2])}.{key} {d[key]} -> {val}")
        d[key] = val
    return out


def build():
    from aircombat.engine.factory import load_policy
    os.makedirs(OUT, exist_ok=True)
    src = yaml.safe_load(open(BASE, encoding="utf-8"))
    man = []
    for vid, note, changes in VAR:
        t = copy.deepcopy(src)
        ch = apply_top(t, changes)
        for i, (a, b) in enumerate(zip(src["selector"], t["selector"])):
            assert i >= 7 or a == b, (vid, i)
        assert t.get("doctrine") == src.get("doctrine") and len(t["selector"]) == len(src["selector"])
        name = f"osp2{vid}"
        t["agent_name"] = name
        text = f"# {name}: ospp07, perch-attack tree {note} (lab/r2_tools/osp2.py)\n" + yaml.safe_dump(t, sort_keys=False)
        p = vpath(vid)
        if os.path.exists(p) and open(p, encoding="utf-8").read() != text:
            sys.exit(f"{p} exists with other content - refusing to overwrite")
        open(p, "w", encoding="utf-8", newline="\n").write(text)
        load_policy(p)
        man.append(f"{hashlib.sha1(text.encode()).hexdigest()[:12]}  {name}  {note}  |  " + "; ".join(ch))
    open(f"{OUT}/MANIFEST.txt", "w", encoding="utf-8", newline="\n").write("\n".join(man) + "\n")
    print("\n".join(man))


def cf(rd):
    return f"lab/_chk/osp2_{rd}.txt"


def cells():
    """Preserve OSP pool/count layout; replace every seed before any game."""
    if any(os.path.exists(cf(rd)) for rd in ("r1", "r2", "valL", "valB", "id")):
        sys.exit("OSP2 cells exist; refusing redraw")
    used, rng = os1.used_seeds(), random.Random(SALT)
    def fresh():
        while True:
            s = rng.randrange(1, 2**32)
            if s not in used:
                used.add(s)
                return s
    src = os1.league.read_cells("lab/_chk/px_low.txt")
    random.Random(SALT).shuffle(src)
    plans = {"r1": src[:120], "r2": src[120:],
             "valL": os1.league.read_cells("lab/_chk/px2_low2.txt"),
             "valB": os1.league.read_cells("lab/_chk/px2_broad2.txt"),
             "id": [c for c in os1.league.read_cells("lab/_chk/nx_id.txt")
                    if not (c[3] == "perch_offense" and c[2] == "blue")]}
    for rd, rows in plans.items():
        out = [f"# OSP2 {rd}; fresh unique seeds salt {SALT}; pools reused, outcomes not reused"]
        for opp, _, side, scen in rows:
            assert opp.replace(chr(92), "/").startswith("lab/archetypes/"), opp
            out.append(f"{opp} {fresh()} {side} {scen}  # {'G' if rd == 'valB' else 'H'}")
        open(cf(rd), "w", encoding="utf-8", newline="\n").write("\n".join(out)+"\n")
        print(cf(rd), len(rows))


def cl(rds):
    out = []
    for rd in rds:
        lab_ = "G" if rd == "valB" else "H"
        out += [c[:4] + (lab_,) for c in read_cells(cf(rd))]
    return out


def standings(rds, vs):
    D = os1.load(OUTF)
    C = cl(rds)
    return {v: stats(D, v, C, BN) for v in vs}, len(C)


def report_round(rd, rds, S, ncl, keep, note):
    out = [f"OSP2 after {rd} (cumulative {'+'.join(rds)}, {ncl} cells) - {note}"]
    out += [line(S[v], "KEEP" if v in keep else "") for v in rank(S)]
    out.append("survivors: " + (" ".join(keep) if keep else "none"))
    txt = "\n".join(out)
    open(f"lab/results/osp2_{rd}.txt", "w", encoding="utf-8").write(txt + "\n")
    _log(txt)


def run():
    surv = [f"osp2{vid}" for vid, _, _ in VAR]
    _log(f"OSP2 start, {len(surv)} variants")
    play(cf("r1"), OUTF, [BASE] + [f"{OUT}/{v}.yaml" for v in surv])  # ospp07 rows: px_low.jsonl
    S, n = standings(("r1",), surv)
    if any(s["miss"] > 0.01 * n for s in S.values()):
        return _log("OSP2 r1: > 1% missing - abort (rerun resumes)")
    keep = [v for v in rank(S) if S[v]["dpts"] > 0 and S[v]["deck_v"] <= S[v]["deck_b"] + 1][:3]
    report_round("r1", ("r1",), S, n, keep, "keep top 3 with dpts > 0 and deckL <= base + 1")
    if keep:
        play(cf("r2"), OUTF, [BASE] + [f"{OUT}/{v}.yaml" for v in keep])
        S, n = standings(("r1", "r2"), keep)
        keep = [v for v in rank(S) if S[v]["dpts"] >= 0.05 and S[v]["dhp"] >= 0 and S[v]["deck_v"] <= S[v]["deck_b"] + 1
                and S[v]["dn"] <= S[v]["up"]][:2]
        report_round("r2", ("r1", "r2"), S, n, keep,
                     "VAL qualify (r1 + r2 = 160 fresh low cells): dpts >= +0.05, dHP >= 0, deckL <= base + 1, flips- <= flips+; top 2")
    win = "none"
    if keep:
        for rd in ("valL", "valB"):
            play(cf(rd), OUTF, [BASE] + [f"{OUT}/{v}.yaml" for v in keep])
        S, n = standings(("valL", "valB"), keep)
        SL, _ = standings(("valL",), keep)
        ok = [v for v in rank(S) if S[v]["miss"] == 0 and S[v]["dpts"] >= 0 and SL[v]["dpts"] > 0 and S[v]["dhp"] >= 0
              and S[v]["deck_v"] <= S[v]["deck_b"] + 1 and S[v]["dn"] <= S[v]["up"]]
        for v in keep:
            _log("VAL low2 " + line(SL[v]))
        report_round("val", ("valL", "valB"), S, n, ok[:1], "VAL PASS: no missing cell, pooled dpts >= 0, LOW2 dpts > 0, "
                     "dHP >= 0, deckL <= base + 1, flips- <= flips+; winner = best F")
        win = ok[0] if ok else "none"
    open("lab/results/osp2_winner.txt", "w").write(win + "\n")
    _log(f"OSP2 winner: {win}")


def gate():
    win = open("lab/results/osp2_winner.txt").read().split()[0]
    if win == "none":
        return _log("OSP2 gate: no VAL winner - ospp07 stays")
    fin, ok = f"{OUT}/{win}.yaml", {}
    f = cf("id")
    idc = os1.league.read_cells(f)
    play(f, "lab/results/osp2_id.jsonl", [BASE, fin])
    I = os1.load("lab/results/osp2_id.jsonl")
    ks = [(o.replace(chr(92), "/"), int(sd), si, sc) for o, sd, si, sc in idc]
    eq = sum((BN, k) in I and (win, k) in I and all(I[(BN, k)][x] == I[(win, k)][x] for x in
                                                   ("tag", "points", "hp_me", "hp_opp", "condition", "time_s")) for k in ks)
    ok["id"] = eq == len(ks) == 45
    _log(f"(id) identity {eq} / {len(ks)}")
    env = dict(os.environ, PYTHONPATH="lab;lab/r2_tools")
    env.pop("AICOMBAT_WEZ_SCHEDULE", None)
    with open("lab/results/osp2_batt.log", "a", encoding="utf-8") as lf:
        subprocess.run([os1.PY, "lab/r2_tools/battery.py", fin, f"batt_{win}", "--workers", str(os1.WORKERS)], env=env,
                       stdout=lf, stderr=subprocess.STDOUT)
    p = f"lab/results/batt_{win}.json"
    pts = json.load(open(p))["points"] if os.path.exists(p) else None
    ok["batt"] = pts is not None and pts >= 117
    _log(f"(batt) battery {pts} >= 117")
    _log(f"OSP2 GATE {win} clauses {ok} => {'PASS' if all(ok.values()) else 'FAIL'} (adoption = user's call)")


def report():
    vs = [f"osp2{vid}" for vid, _, _ in VAR]
    for rds in (("r1",), ("r1", "r2"), ("valL",), ("valB",), ("valL", "valB")):
        S, n = standings(rds, vs)
        S = {v: s for v, s in S.items() if s["n"]}
        if S:
            print(f"== {'+'.join(rds)} ({n} cells)")
            for v in rank(S):
                print(line(S[v]))


if __name__ == "__main__":
    {"build": build, "cells": cells, "run": run, "gate": gate, "report": report}[sys.argv[1]]()
