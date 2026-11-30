"""OS6 = butterfly screen + race of the OS3 perch-defence lever (lab/FINALS_PLAN.md 11-23 "OS6"; rules registered
before any OS6 game). Own study only. os1p19 (pdef_mode ext_escape exit 4000 -> 8000 ft = break at once instead of
extending straight) wins perch defence (VAL W 125 -> 160 / 168); bfly_mode carries the same ext_escape node
(16000 / 4000, cd 20 s), never varied by OS1 (b01-b28) or OS2 (b29-b32). Variants os1b33 (6000) / os1b34 (8000):
bfly_mode only.
  screen = lab/_chk/os1_bf_r1.txt (48 cells; rc3_b2b9 rows from OS1): a variant changing < 5 % of its rows (tag, HP,
           time) is irrelevant -> closed.
  dev    = relevant variants on the OS1 bf r2 + r3 cells too; standings cumulative r1 + r2 + r3 (336); qualify =
           OS1 r3 rule (F >= +0.05, dG >= -0.02, dHP >= 0, deckL <= base + 1, flips- <= flips+), top 2 by F.
  VAL    = lab/_chk/os1_bf_val.txt (336; rc3_b2b9 rows from OS2) with the OS1 VAL PASS rule; winner = best VAL F.
  A winner is gated (os1.gate clauses) only under its own registration (its pd child = the gated pd pick then).
  python lab/r2_tools/os6.py build | run
"""
import copy
import hashlib
import os
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import os1  # noqa: E402  (chdir to the repo root)

VAR = [(f"b{33 + i}", f"ext_escape until 4000 -> {x} ft", [("ext_escape", ("c", "merged", 1), "range_ft", x)])
       for i, x in enumerate((6000, 8000))]
OUTF = "lab/results/os6_bf.jsonl"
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
        text = (f"# {name}: rc3_b2b9, {M['flag']} {note} (lab/r2_tools/os6.py)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
        p = os1.vpath(vid)
        if os.path.exists(p) and open(p, encoding="utf-8").read() != text:
            sys.exit(f"{p} exists with other content - refusing to overwrite")
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        load_policy(p)
        man.append(f"{hashlib.sha1(text.encode()).hexdigest()}  {name}.yaml  bf  {note}  |  " + "; ".join(ch))
    open(f"{os1.OUT}/MANIFEST_os6.txt", "w", encoding="utf-8", newline="\n").write("\n".join(man) + "\n")
    print(len(man), "variants")


def write(fn, txt):
    open(f"lab/results/{fn}", "w", encoding="utf-8").write("\n".join(txt) + "\n")
    os1.log("\n".join(txt))


def run():
    os1.WORKERS, os1.LOG = 3, "lab/results/os6.log"
    vs = [f"os1{v}" for v, _, _ in VAR]
    path = lambda v: f"{os1.OUT}/{v}.yaml"
    load = lambda: os1.load(os1.outf("bf"), "lab/results/os2_bf.jsonl", OUTF)
    os1.log(f"OS6 start, {len(vs)} variants")
    scr = os1.read_cells(os1.cfile("bf", "r1"))
    os1.play(os1.cfile("bf", "r1"), OUTF, [path(v) for v in vs])
    D = load()
    S = {v: os1.stats(D, v, scr) for v in vs}
    rel = [v for v in vs if S[v]["miss"] <= 0.01 * len(scr) and S[v]["n"] - S[v]["same"] >= 0.05 * S[v]["n"]]
    write("os6_bf_screen.txt", [f"OS6 bf screen (lab/_chk/os1_bf_r1.txt, {len(scr)}) - relevant = >= 5 % rows changed"]
          + [os1.line(S[v], f"changed {S[v]['n'] - S[v]['same']} / {S[v]['n']} "
                      + ("RELEVANT" if v in rel else "IRRELEVANT, closed")) for v in vs])
    win = "none"
    if rel:
        for rd in ("r2", "r3"):
            os1.play(os1.cfile("bf", rd), OUTF, [path(v) for v in rel])
        dev = [c for rd in ("r1", "r2", "r3") for c in os1.read_cells(os1.cfile("bf", rd))]
        D = load()
        S = {v: os1.stats(D, v, dev) for v in rel}
        q = [v for v in os1.rank(S) if S[v]["F"] >= 0.05 and S[v]["dG"] >= -0.02 and S[v]["dhp"] >= 0
             and S[v]["deck_v"] <= S[v]["deck_b"] + 1 and S[v]["dn"] <= S[v]["up"] and S[v]["miss"] <= 0.01 * len(dev)][:2]
        write("os6_bf_dev.txt", [f"OS6 bf dev (OS1 bf r1 + r2 + r3 cells, {len(dev)}) - VAL qualify = OS1 r3 rule, top 2"]
              + [os1.line(S[v], "QUALIFY" if v in q else "") for v in os1.rank(S)])
        if q:
            val = os1.read_cells(os1.cfile("bf", "val"))
            os1.play(os1.cfile("bf", "val"), OUTF, [path(v) for v in q])
            D = load()
            S = {v: os1.stats(D, v, val) for v in q}
            ok = [v for v in os1.rank(S) if S[v]["F"] > 0 and S[v]["dG"] >= -0.02 and S[v]["dhp"] >= 0
                  and S[v]["deck_v"] <= S[v]["deck_b"] and S[v]["dn"] <= S[v]["up"] + 2
                  and S[v]["miss"] <= 0.01 * len(val)]
            write("os6_bf_val.txt", ["OS6 bf VAL (lab/_chk/os1_bf_val.txt) - OS1 VAL PASS rule"]
                  + [os1.line(S[v], "PASS" if v in ok else "") for v in os1.rank(S)])
            win = ok[0] if ok else "none"
    open("lab/results/os6_bf_winner.txt", "w").write(win + "\n")
    os1.log(f"OS6 bf winner: {win}")


if __name__ == "__main__":
    {"build": build, "run": run}[sys.argv[1]]()
