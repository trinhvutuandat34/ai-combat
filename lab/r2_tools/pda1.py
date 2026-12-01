"""PDA1 = adversarial stress of the perch-defence pick os1p19 (lab/FINALS_PLAN.md 11-23 "PDA1"; rules registered before
any PDA1 game). Own study only, generic doctrine mutants (nothing fitted to replays).
  parents  = the 16 hardest opponents for os1p19 over its OS3 dev + VAL perch-defence rows (pick_hard rule: mean
             points asc, then mean HP diff asc) -> lab/_chk/pda1_parents.txt
  children = mutate.py --parents lab/_chk/pda1_parents.txt --seed 26112330 --per 4 --genes 3 --out lab/archetypes/pda1
  cells    = each child x 2 fresh seeds (newseeds rule, salt 11240), perch_offense, we red (defence) -> lab/_chk/pda1_cells.txt
  trees    = rc3_b2b9 + os1p19 -> lab/results/pda1.jsonl ; report lab/results/pda1.txt
  verdict  = REGRESSION if paired dpts (p19 - base) < 0 and its opp-CI upper bound < 0, else ROBUST.
  python lab/r2_tools/pda1.py prep | run
"""
import collections
import os
import random
import statistics as st
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import os1  # noqa: E402  (chdir to the repo root)

V = "os1p19"
PAR, KIDS, CELLS, OUTF = "lab/_chk/pda1_parents.txt", "lab/archetypes/pda1", "lab/_chk/pda1_cells.txt", "lab/results/pda1.jsonl"


def prep():
    if any(os.path.exists(p) for p in (PAR, KIDS, CELLS)):
        sys.exit("pda1 files exist - registered, refusing to redraw")
    D = os1.load(os1.outf("pd"), "lab/results/os3_pd.jsonl")
    cl = os1.read_cells("lab/_chk/os3_pd_dev.txt") + os1.read_cells("lab/_chk/os1_pd_val.txt")
    g = collections.defaultdict(list)
    for c in cl:
        r = D.get((V, c[:4]))
        if r:
            g[c[0]].append((r["points"], os1.hp(r)))
    rank = sorted(g, key=lambda o: (st.mean(p for p, _ in g[o]), st.mean(h for _, h in g[o]), o))[:16]
    open(PAR, "w", encoding="utf-8", newline="\n").write(
        f"# PDA1 parents: 16 hardest for {V} over OS3 dev + VAL perch-defence rows (mean points, then HP diff)\n"
        + "\n".join(rank) + "\n")
    for o in rank:
        print("%.2f %+6.1f  %s" % (st.mean(p for p, _ in g[o]), st.mean(h for _, h in g[o]), o))
    subprocess.run([os1.PY, "lab/r2_tools/mutate.py", "--parents", PAR, "--seed", "26112330", "--per", "4",
                    "--genes", "3", "--out", KIDS], check=True)
    kids = [ln.split("#")[0].strip() for ln in open(KIDS + ".txt", encoding="utf-8") if ln.split("#")[0].strip()]
    used, rng, lines = os1.used_seeds(), random.Random(11240), ["# PDA1 cells (each child x 2 fresh seeds, salt 11240)"]
    for k in kids:
        for _ in range(2):
            s = rng.randrange(1, 2 ** 32)
            while s in used:
                s = rng.randrange(1, 2 ** 32)
            used.add(s)
            lines.append(f"{k} {s} red perch_offense  # H")
    open(CELLS, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    print(len(kids), "children,", len(lines) - 1, "cells")


def run():
    os1.WORKERS, os1.LOG = 4, "lab/results/pda1.log"
    os1.play(CELLS, OUTF, [os1.BASE, f"{os1.OUT}/{V}.yaml"])
    D, cl = os1.load(OUTF), os1.read_cells(CELLS)
    s = os1.stats(D, V, cl)
    verdict = "REGRESSION" if s["dpts"] < 0 and s["ci"][1] < 0 else "ROBUST"
    out = [f"PDA1 ({len(cl)} cells, 64 mutants of the 16 hardest for {V}) - {verdict}", os1.line(s)]
    for v in (os1.BN, V):
        R = [D[(v, c[:4])] for c in cl if (v, c[:4]) in D]
        out.append("%-9s W %3d L %3d own HP mean %5.1f deckL %d" % (v, sum(r["tag"] == "W" for r in R),
                   sum(r["tag"] in ("L", "X") for r in R), st.mean(r["hp_me"] for r in R),
                   sum(os1.deck(r) for r in R)))
    by = collections.defaultdict(list)
    for c in cl:
        if (V, c[:4]) in D:
            by[c[0]].append(D[(V, c[:4])]["points"])
    out.append("children beating " + V + " in both seeds: " + " ".join(
        o.split("/")[-1] for o, p in sorted(by.items()) if len(p) == 2 and max(p) == 0))
    open("lab/results/pda1.txt", "w", encoding="utf-8").write("\n".join(out) + "\n")
    os1.log("\n".join(out))


if __name__ == "__main__":
    {"prep": prep, "run": run}[sys.argv[1]]()
