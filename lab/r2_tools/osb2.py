"""OSB2 = OSB second step on the OSB winner osbv02 (lab/FINALS_PLAN.md 11-28 OSB2; rules + cells registered before any
OSB2 game). Own study only. = OS1 method (lab/r2_tools/os1.py helpers) on osbv02 top children 0-3 (b2b cells c0-c3):
one-at-a-time parameter variants applied to every b2b cell that has the node; racing on fresh cells (each opponent x
4 seeds, one per energy cell seed % 4, side alternating); fitness F = mean(generic dpts, hard dpts); held-out VAL; gate.
Generic archetype opponents + the hh hold-high mirror families; nothing fitted to replays.
  python lab/r2_tools/osb.py build | cells | run | gate | report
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
from os1 import apply, line, log as _log, play, rank, read_cells, stats, used_seeds  # noqa: E402

BASE = "my_agents/_checkpoints/osbv02.yaml"  # read only (OSB winner)
BN = "osbv02"
OUT = "my_agents/_sweep/finals/osb2"
OUTF = "lab/results/osb2.jsonl"
os1.LOG = "lab/results/osb2.log"
SCEN = "back_to_back"
HO3 = ("ho_pure", "headon_stable_low", "approach_lead5")
VAR = [
    ("w01", "gun_track envelope ATA 40 -> 50 deg", [("gun_track", ("c", "in_gun_envelope", 0), "ata_deg", 50)]),
    ("w02", "gun_track envelope range 3000 -> 3500 ft", [("gun_track", ("c", "in_gun_envelope", 0), "range_ft", 3500)]),
    ("w03", "b2b_turn_down (c0) aim -2500 -> -2000 ft", [("b2b_turn_down", "a", "aim_above_ft", -2000)]),
    ("w04", "b2b_delay (c1-c3) 2 -> 1.5 s", [("b2b_delay", ("c", "elapsed", 0), "min_s", 1.5)]),
    ("w05", "one_circle_slow g_burst 1.0 -> 0.8", [("one_circle_slow", "a", "g_burst", 0.8)]),
    ("w06", "headon_stable_low foe below 800 -> 400 ft", [("headon_stable_low", ("c", "foe_below", 0), "min_ft", 400)]),
    ("w07", "reverse_in commit 8 -> 4 s", [("reverse_in", "w", "duration_s", 4.0)]),
    ("w08", "rd_chase aim +1000 -> 0 ft", [("rd_chase", "a", "aim_above_ft", 0)]),
    ("w09", "gun_track g_burst 1.0 -> 0.85", [("gun_track", "a", "g_burst", 0.85)]),
    ("w10", "approach lead 0.5 -> 0.3 s", [("approach_lead5", "a", "lead_time_s", 0.3)]),
]
# (round, generic pools, n generic opps, hard pools, n hard opps); each opponent x 4 seeds (one per cell)
ROUNDS = [("r1", ("mx10", "mut10_v", "adv10_v"), 16, ("hh3", "hh4"), 16),
          ("r2", ("mx10", "mut10_v", "adv10_v"), 16, ("hh3", "hh4"), 16),
          ("r3", ("mx8", "scan2_b2b", "val1_b2b"), 24, ("hh3", "hh4"), 16),
          ("val", ("mx7", "mut9_v", "adv9_v"), 32, ("hh5", "hh6"), 16),
          ("gate", ("mx6", "sa2", "fin10_b2b", "rf10_v"), 56, (), 0)]
SALT = 11368


def vpath(v):
    return f"{OUT}/osb2{v}.yaml"


def cfile(rd):
    return f"lab/_chk/osb2_{rd}.txt"


def b2b_children(t):
    out = []
    for i in range(4):
        top = t["selector"][i]["sequence"]
        assert top[0]["commit"]["name"] == f"b2b_c{i}"
        out.append(i)
    return out


def build():
    man = [build_one(vid, note, changes) for vid, note, changes in VAR]
    open(f"{OUT}/MANIFEST.txt", "w", encoding="utf-8", newline="\n").write("\n".join(man) + "\n")
    print("\n".join(man))


def build_one(vid, note, changes):
    from aircombat.engine.factory import load_policy
    os.makedirs(OUT, exist_ok=True)
    src = yaml.safe_load(open(BASE, encoding="utf-8"))
    t = copy.deepcopy(src)
    ch = []
    for i in b2b_children(t):
        names = {n for _, _, n in os1.items(t["selector"][i]["sequence"][1]["selector"])}
        here = [c for c in changes if c[0] in names]
        if here:
            ch += [f"c{i}:" + x for x in apply(t, i, f"b2b_c{i}", here)]
    assert ch, vid
    for i, (a, b) in enumerate(zip(src["selector"], t["selector"])):
        assert i < 4 or a == b, (vid, i)
    assert t.get("doctrine") == src.get("doctrine") and len(t["selector"]) == len(src["selector"])
    name = f"osb2{vid}"
    t["agent_name"] = name
    text = f"# {name}: osbv02, b2b {note} (lab/r2_tools/osb2.py)\n" + yaml.safe_dump(t, sort_keys=False)
    p = vpath(vid)
    if os.path.exists(p) and open(p, encoding="utf-8").read() != text:
        sys.exit(f"{p} exists with other content - refusing to overwrite")
    open(p, "w", encoding="utf-8", newline="\n").write(text)
    load_policy(p)
    return f"{hashlib.sha1(text.encode()).hexdigest()[:12]}  {name}  {note}  |  " + "; ".join(ch)


def val_ok(s, ncl):
    """registered OSB VAL PASS rule"""
    return (s["F"] > 0 and s["dG"] >= -0.02 and s["dhp"] >= 0 and s["deck_v"] <= s["deck_b"]
            and s["dn"] <= s["up"] + 2 and s["miss"] <= 0.01 * ncl)


def opps(pools):
    out = []
    for p in pools:
        out += [b for b, _ in os1.league.read_list(f"lab/archetypes/{p}.txt")]
    return out


def cells():
    if any(os.path.exists(cfile(rd)) for rd, *_ in ROUNDS):
        sys.exit("osb cell files exist - registered, refusing to redraw")
    used, rng = used_seeds(), random.Random(SALT)
    gen = {c: [] for c in range(4)}

    def seed(c):
        while True:
            s = rng.randrange(1, 2 ** 32)
            if s not in used and s % 4 == c:
                used.add(s)
                return s

    taken = set()
    for ri, (rd, gp, ng, hp, nh) in enumerate(ROUNDS):
        G = [o for o in opps(gp) if (o, "G") not in taken]
        G = random.Random(SALT + 10 + ri).sample(G, ng)
        if rd in ("r1", "r2"):  # r1 / r2 draw disjoint generic opponents from the same pools
            taken.update((o, "G") for o in G)
        H = random.Random(SALT + 20 + ri).sample(opps(hp), nh) if nh else []
        lines = [f"# OSB2 {rd} cells (lab/FINALS_PLAN.md 11-28 OSB2, drawn before any OSB2 game; newseeds rule salt {SALT};"
                 f" G {'+'.join(gp)} x {ng}, H {'+'.join(hp) or '-'} x {nh}; 4 seeds / opp, one per cell)"]
        for lab_, L in (("G", G), ("H", H)):
            for oi, o in enumerate(L):
                for c in range(4):
                    lines.append(f"{o} {seed(c)} {('blue', 'red')[(oi + c) % 2]} {SCEN}  # {lab_}")
        open(cfile(rd), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
        print(cfile(rd), len(lines) - 1, "cells")


def standings(rds, vs):
    D = os1.load(OUTF)
    cl = [c for rd in rds for c in read_cells(cfile(rd))]
    return {v: stats(D, v, cl, BN) for v in vs}, len(cl)


def report_round(rd, rds, S, ncl, keep, note):
    out = [f"OSB2 after {rd} (cumulative {'+'.join(rds)}, {ncl} cells) - {note}"]
    out += [line(S[v], "KEEP" if v in keep else "") for v in rank(S)]
    out.append("survivors: " + (" ".join(keep) if keep else "none"))
    txt = "\n".join(out)
    open(f"lab/results/osb2_{rd}.txt", "w", encoding="utf-8").write(txt + "\n")
    _log(txt)


def run():
    surv = [f"osb2{vid}" for vid, _, _ in VAR]
    _log(f"OSB2 start, {len(surv)} variants")
    dev = ("r1", "r2", "r3")
    for ri, rd in enumerate(dev):
        play(cfile(rd), OUTF, [BASE] + [f"{OUT}/{v}.yaml" for v in surv])
        rds = dev[:ri + 1]
        S, ncl = standings(rds, surv)
        if any(s["miss"] > 0.01 * ncl for s in S.values()):
            _log(f"OSB2 {rd}: more than 1% of cells missing - abort (rerun resumes)")
            return
        R = rank(S)
        if rd == "r1":
            keep, note = [v for v in R if S[v]["F"] > 0][:4], "keep top 4 with F > 0"
        elif rd == "r2":
            keep = [v for v in R if S[v]["F"] > 0 and S[v]["dG"] > -0.05][:2]
            note = "keep top 2 with F > 0 and dG > -0.05"
        else:
            keep = [v for v in R if S[v]["F"] >= 0.05 and S[v]["dG"] >= -0.02 and S[v]["dhp"] >= 0
                    and S[v]["deck_v"] <= S[v]["deck_b"] + 1 and S[v]["dn"] <= S[v]["up"]]
            note = "VAL qualify: F >= +0.05, dG >= -0.02, dHP >= 0, deckL <= base + 1, flips- <= flips+"
        report_round(rd, rds, S, ncl, keep, note)
        surv = keep
        if not surv:
            break
    win = "none"
    if surv:
        play(cfile("val"), OUTF, [BASE] + [f"{OUT}/{v}.yaml" for v in surv])
        S, ncl = standings(("val",), surv)
        ok = [v for v in rank(S) if S[v]["F"] > 0 and S[v]["dG"] >= -0.02 and S[v]["dhp"] >= 0
              and S[v]["deck_v"] <= S[v]["deck_b"] and S[v]["dn"] <= S[v]["up"] + 2 and S[v]["miss"] <= 0.01 * ncl]
        report_round("val", ("val",), S, ncl, ok[:1],
                     "VAL PASS: F > 0, dG >= -0.02, dHP >= 0, deckL <= base, flips- <= flips+ + 2; winner = best F")
        win = ok[0] if ok else "none"
    open("lab/results/osb2_winner.txt", "w").write(win + "\n")
    _log(f"OSB2 winner: {win}")


def gate():
    win = open("lab/results/osb2_winner.txt").read().split()[0]
    if win == "none":
        _log("OSB2 gate: no VAL winner - osbv02 stays")
        return
    fin = f"{OUT}/{win}.yaml"
    ok = {}
    play(cfile("gate"), OUTF, [BASE, fin])
    s = stats(os1.load(OUTF), win, read_cells(cfile("gate")), BN)
    _log("(a) broad " + line(s))
    ok["a"] = s["miss"] == 0 and s["dpts"] >= 0 and s["dhp"] >= 0 and s["deck_v"] <= s["deck_b"] + 1 and s["dn"] <= s["up"] + 1
    # (b) identity: nx_id cells of the other scenarios (45) = blo_15 rows exactly
    idc = [c for c in os1.league.read_cells("lab/_chk/nx_id.txt") if c[3] != SCEN]
    cf = "lab/_chk/osb2_id.txt"
    open(cf, "w", encoding="utf-8", newline="\n").write("# OSB gate identity = nx_id cells minus back_to_back\n"
                                                        + "\n".join(" ".join(map(str, c)) for c in idc) + "\n")
    play(cf, "lab/results/osb2_id.jsonl", [BASE, fin])
    I = os1.load("lab/results/osb2_id.jsonl")
    ks = [(o.replace(chr(92), "/"), int(sd), si, sc) for o, sd, si, sc in idc]
    eq = sum((BN, k) in I and (win, k) in I and all(I[(BN, k)][x] == I[(win, k)][x] for x in
                                                   ("tag", "points", "hp_me", "hp_opp", "condition", "time_s")) for k in ks)
    ok["b"] = eq == len(ks) == 45
    _log(f"(b) identity {eq} / {len(ks)}")
    env = dict(os.environ, PYTHONPATH="lab;lab/r2_tools")
    env.pop("AICOMBAT_WEZ_SCHEDULE", None)
    with open("lab/results/osb2_batt.log", "a", encoding="utf-8") as lf:
        subprocess.run([os1.PY, "lab/r2_tools/battery.py", fin, f"batt_{win}", "--workers", str(os1.WORKERS)], env=env,
                       stdout=lf, stderr=subprocess.STDOUT)
    p = f"lab/results/batt_{win}.json"
    pts = json.load(open(p))["points"] if os.path.exists(p) else None
    ok["c"] = pts is not None and pts >= 117
    _log(f"(c) battery {pts} >= 117")
    _log(f"OSB2 GATE {win} clauses {ok} => {'PASS' if all(ok.values()) else 'FAIL'} (adoption = user's call)")


def report():
    vs = [f"osb2{vid}" for vid, _, _ in VAR]
    for rds in (("r1",), ("r1", "r2"), ("r1", "r2", "r3"), ("val",), ("gate",)):
        S, ncl = standings(rds, vs)
        S = {v: s for v, s in S.items() if s["n"]}
        if S:
            print(f"== {'+'.join(rds)} ({ncl} cells)")
            for v in rank(S):
                print(line(S[v]))


if __name__ == "__main__":
    {"build": build, "cells": cells, "run": run, "gate": gate, "report": report}[sys.argv[1]]()
