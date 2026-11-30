"""OS2 = OS1 follow-up on the butterfly turn-in (lab/FINALS_PLAN.md 11-23 08:29 "OS2"; registered before any OS2 game).
Own study only. OS1 r1: os1b28 (bf_turnin exit 6000 -> 8000 ft) F -0.500, flips +3/-11, dHP -19.6 = the one sensitive
butterfly parameter; its other side and the turn-in aims between P1A's 1,500 ft steps (0 / -1,500 / -3,000 / +1,500)
were never played. Variants os1b29..b32 (bfly_mode bf_turnin only). Rules = OS1:
  dev = the OS1 bf r2 + r3 cells (288; rc3_b2b9 rows exist in os1_bf.jsonl, os1b28 never played them);
  dev qualify = OS1 r3 rule, top 2 by F; VAL = lab/_chk/os1_bf_val.txt with the OS1 VAL rule; bf winner = best VAL F
  over the OS1 and OS2 bf VAL passers (same VAL cells); gate = os1.gate on rc3_b2b9 + that bf winner + the OS1 pd
  winner, run after chain298 ends, only if the bf winner comes from OS2.
  python lab/r2_tools/os2.py build | run
"""
import copy
import hashlib
import os
import sys
import time

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import os1  # noqa: E402  (chdir to the repo root)

VAR = [("b29", "bf_turnin until merged 6000 -> 5000 ft", [("bf_turnin", ("c", "merged", 0), "range_ft", 5000)]),
       ("b30", "bf_turnin until merged 6000 -> 5500 ft", [("bf_turnin", ("c", "merged", 0), "range_ft", 5500)]),
       ("b31", "bf_turnin aim -1500 -> -2000 ft", [("bf_turnin", "a", "aim_above_ft", -2000)]),
       ("b32", "bf_turnin aim -1500 -> -1000 ft", [("bf_turnin", "a", "aim_above_ft", -1000)])]
OUTF = "lab/results/os2_bf.jsonl"
DEVC = "lab/_chk/os2_bf_dev.txt"
M = os1.MODES["bf"]


def build():
    from aircombat.engine.factory import load_policy
    src = yaml.safe_load(open(os1.BASE, encoding="utf-8"))
    man = []
    for vid, note, changes in VAR:
        t = copy.deepcopy(src)
        ch = os1.apply(t, M["idx"], M["flag"], changes)
        for i, (a, b) in enumerate(zip(src["selector"], t["selector"])):
            assert (a == b) == (i != M["idx"]), (vid, i)
        assert t.get("doctrine") == src.get("doctrine") and len(t["selector"]) == len(src["selector"])
        name = f"os1{vid}"
        t["agent_name"] = name
        text = (f"# {name}: rc3_b2b9, {M['flag']} {note} (lab/r2_tools/os2.py)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
        p = os1.vpath(vid)
        if os.path.exists(p) and open(p, encoding="utf-8").read() != text:
            sys.exit(f"{p} exists with other content - refusing to overwrite")
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        load_policy(p)
        man.append(f"{hashlib.sha1(text.encode()).hexdigest()}  {name}.yaml  bf  {note}  |  " + "; ".join(ch))
    open(f"{os1.OUT}/MANIFEST_os2.txt", "w", encoding="utf-8", newline="\n").write("\n".join(man) + "\n")
    lines = ["# OS2 dev cells = lab/_chk/os1_bf_r2.txt + os1_bf_r3.txt (lab/FINALS_PLAN.md 11-23 OS2)"]
    for rd in ("r2", "r3"):
        lines += [ln.rstrip("\n") for ln in open(os1.cfile("bf", rd), encoding="utf-8") if not ln.startswith("#")]
    if not os.path.exists(DEVC):
        open(DEVC, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    print(len(man), "variants;", len(lines) - 1, "dev cells ->", DEVC)


def run():
    os1.WORKERS, os1.LOG = 4, "lab/results/os2.log"
    vs = [f"os1{v}" for v, _, _ in VAR]
    os1.log(f"OS2 start, {len(vs)} variants")
    dev = os1.read_cells(DEVC)
    os1.play(DEVC, OUTF, [f"{os1.OUT}/{v}.yaml" for v in vs])
    D = os1.load(os1.outf("bf"))
    while sum((os1.BN, c[:4]) in D for c in dev) < len(dev):  # base rows: OS1 may still be playing r3
        time.sleep(120)
        D = os1.load(os1.outf("bf"))
    D = os1.load(os1.outf("bf"), OUTF)
    S = {v: os1.stats(D, v, dev) for v in vs}
    q = [v for v in os1.rank(S) if S[v]["F"] >= 0.05 and S[v]["dG"] >= -0.02 and S[v]["dhp"] >= 0
         and S[v]["deck_v"] <= S[v]["deck_b"] + 1 and S[v]["dn"] <= S[v]["up"] and S[v]["miss"] <= 0.01 * len(dev)][:2]
    txt = [f"OS2 bf dev (OS1 r2 + r3 cells, {len(dev)}) - VAL qualify = OS1 r3 rule, top 2"]
    txt += [os1.line(S[v], "QUALIFY" if v in q else "") for v in os1.rank(S)]
    open("lab/results/os2_bf_dev.txt", "w", encoding="utf-8").write("\n".join(txt) + "\n")
    os1.log("\n".join(txt))
    win = "none"
    if q:
        val = os1.read_cells(os1.cfile("bf", "val"))
        D = os1.load(os1.outf("bf"))
        need_base = any((os1.BN, c[:4]) not in D for c in val)
        os1.play(os1.cfile("bf", "val"), OUTF, ([os1.BASE] if need_base else []) + [f"{os1.OUT}/{v}.yaml" for v in q])
        D = os1.load(os1.outf("bf"), OUTF)
        S = {v: os1.stats(D, v, val) for v in q}
        ok = [v for v in os1.rank(S) if S[v]["F"] > 0 and S[v]["dG"] >= -0.02 and S[v]["dhp"] >= 0
              and S[v]["deck_v"] <= S[v]["deck_b"] and S[v]["dn"] <= S[v]["up"] + 2 and S[v]["miss"] <= 0.01 * len(val)]
        txt = ["OS2 bf VAL (lab/_chk/os1_bf_val.txt) - OS1 VAL PASS rule"]
        txt += [os1.line(S[v], "PASS" if v in ok else "") for v in os1.rank(S)]
        open("lab/results/os2_bf_val.txt", "w", encoding="utf-8").write("\n".join(txt) + "\n")
        os1.log("\n".join(txt))
        win = ok[0] if ok else "none"
        if win != "none":
            # compare with the OS1 bf winner on the same VAL cells, after chain298 ends
            while not os.path.exists("lab/results/os1.done"):
                time.sleep(120)
            w1 = open("lab/results/os1_bf_winner.txt").read().split()[0]
            D = os1.load(os1.outf("bf"), OUTF)
            f2 = os1.stats(D, win, val)["F"]
            f1 = os1.stats(D, w1, val)["F"] if w1 != "none" else None
            os1.log(f"OS2 bf VAL winner {win} F {f2:+.3f} vs OS1 bf winner {w1} F {f1}")
            if f1 is None or f2 > f1:
                w_pd = open("lab/results/os1_pd_winner.txt").read().split()[0]
                ch = {"bf": win, **({"pd": w_pd} if w_pd != "none" else {})}
                os1.log(f"OS2 gate on {ch}")
                os1.gate(ch)
    open("lab/results/os2_bf_winner.txt", "w").write(win + "\n")
    os1.log(f"OS2 bf winner: {win}")


if __name__ == "__main__":
    {"build": build, "run": run}[sys.argv[1]]()
