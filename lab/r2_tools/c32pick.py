"""rule v2s pick (lab/R4_PLAN.md 11-09 10:15): the cycle-32 variant with the higher pooled paired d vs c23_dl2dn on
the vbroad screen (lab/results/c32vb.jsonl); ties -> ll40 (smaller intervention). Prints 'll40' or 'll45'."""
import os, statistics as S, sys
sys.path.insert(0, os.path.dirname(__file__))
from rulev2 import pairs

d = {}
for k in ("ll40", "ll45"):
    P = pairs("lab/results/c32vb.jsonl", "lab/archetypes/vbroad.txt", f"c32_{k}")
    d[k] = S.mean(x["points"] - b["points"] for _, b, x in P) if P else float("-inf")
    print(f"c32_{k}: n {len(P)} d {d[k]:+.4f}", file=sys.stderr)
print("ll45" if d["ll45"] > d["ll40"] else "ll40")
