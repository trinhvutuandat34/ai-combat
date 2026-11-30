"""OS4 = back-to-back relevance screen of the OS1 perch-defence lead (lab/FINALS_PLAN.md 11-23 11:22 "OS4"; rule registered
before any OS4 game). Own study only. os1p15 (ext_escape exit 4000 -> 6000 ft) wins perch defence; b2b c0..c3 carry the
same ext_escape node (16000 / 4000, cd 20 s). Variants os1k01 (6000) / os1k02 (8000): all four b2b cells changed
together, nothing else. Screen cells = 48 SCAN1 non-mut + 48 EVO1 slant-child back_to_back cells whose rc3_b2b9 rows
exist (scan1_b2b / evo1_b2b, opponents round-robin). Rule: a variant that changes < 5 % of the 96 rows (tag, HP, time)
is irrelevant -> closed; otherwise report and a full race needs its own registration.
  python lab/r2_tools/os4.py build | screen
"""
import copy
import os
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import os1  # noqa: E402

VAR = [("k01", 6000), ("k02", 8000)]
CELLS = "lab/_chk/os4_b2b_screen.txt"
OUTF = "lab/results/os4_b2b.jsonl"


def build():
    from aircombat.engine.factory import load_policy
    src = yaml.safe_load(open(os1.BASE, encoding="utf-8"))
    for vid, x in VAR:
        t = copy.deepcopy(src)
        for i in range(4):
            os1.apply(t, i, f"b2b_c{i}", [("ext_escape", ("c", "merged", 1), "range_ft", x)])
        for i, (a, b) in enumerate(zip(src["selector"], t["selector"])):
            assert (a == b) == (i > 3), (vid, i)
        name = f"os1{vid}"
        t["agent_name"] = name
        p = os1.vpath(vid)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(f"# {name}: rc3_b2b9, b2b_c0..c3 ext_escape until 4000 -> {x} ft (lab/r2_tools/os4.py)\n"
                    + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
        load_policy(p)
        print(p)
    if not os.path.exists(CELLS):
        G = set(os1.pool("lab/archetypes/scan1.txt"))
        H = set(os1.pool("lab/archetypes/evo1.txt", True))
        lines = ["# OS4 screen cells (rc3_b2b9 rows of scan1_b2b / evo1_b2b: per pool, opponents round-robin in file"
                 " order, first 48)"]
        for f, P, lab_ in (("scan1_b2b", G, "G"), ("evo1_b2b", H, "H")):
            D = os1.load(f"lab/results/{f}.jsonl")
            by = {}
            for (n, k) in D:
                if n == os1.BN and k[0] in P:
                    by.setdefault(k[0], []).append(k)
            ks = [g[j] for j in range(4) for g in by.values() if j < len(g)][:48]
            assert len(ks) == 48, (f, len(ks))
            lines += [f"{k[0]} {k[1]} {k[2]} {k[3]}  # {lab_}" for k in ks]
        open(CELLS, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")


def screen():
    os1.WORKERS, os1.LOG = 2, "lab/results/os4.log"
    cl = os1.read_cells(CELLS)
    os1.play(CELLS, OUTF, [os1.vpath(v) for v, _ in VAR])
    D = os1.load("lab/results/scan1_b2b.jsonl", "lab/results/evo1_b2b.jsonl", OUTF)
    for v, _ in VAR:
        s = os1.stats(D, f"os1{v}", cl)
        changed = s["n"] - s["same"]
        os1.log(os1.line(s, f"changed {changed} / {s['n']} -> " +
                         ("IRRELEVANT, closed" if changed < 0.05 * s["n"] else "RELEVANT, race needs registration")))


if __name__ == "__main__":
    {"build": build, "screen": screen}[sys.argv[1]]()
