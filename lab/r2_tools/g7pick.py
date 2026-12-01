"""cycle-7 gate pick (lab/R3_BF_PLAN.md 1b8, amendment 18:55): validation pass = combined paired d > 0 with lower
bound > 0 and no part (gap_val / bf_val3lad / strong_val) below -0.05; of the passing candidates the higher combined d
goes to the gate. Prints that stem (nothing if none passes); reads validation rows only, never the gate file."""
import os
import re
import subprocess
import sys

CANDS = ("hf8_gb0", "hf10_gb0")
R, A = "lab/results/", "lab/archetypes/"
PARTS = {"gap_val": ([R + "bf_val4.jsonl"], [A + "gap_val.txt"]),
         "bf_val3lad": ([R + "bf_val3.jsonl"], [A + "bf_val3lad.txt"]),
         "strong_val": ([R + "bf_val3.jsonl"], [A + "strong_val.txt"])}
ALL = ([R + "bf_val4.jsonl", R + "bf_val3.jsonl"], [A + "gap_val.txt", A + "bf_val3lad.txt", A + "strong_val.txt"])
CELLS = {"gap_val": 624, "bf_val3lad": 648, "strong_val": 48}


def paired(cand, res, opps):
    out = subprocess.run([sys.executable, "lab/r2_tools/r3score.py", *res, "--opps", *opps, "--base", "bfc_oc_lo_hs",
                          "--cands", cand, "--scenario", "butterfly"], capture_output=True, text=True, encoding="utf-8",
                         env=dict(os.environ, PYTHONIOENCODING="utf-8"), check=True).stdout
    m = re.search(r"paired (\d+) cells: d pts/game ([+-][\d.]+) \[([+-][\d.]+),", out)
    return (int(m[1]), float(m[2]), float(m[3])) if m else (0, 0.0, -1.0)  # no paired rows = fail


best = None
for c in CANDS:
    parts = {k: paired(c, *v) for k, v in PARTS.items()}
    n, d, lb = paired(c, *ALL)
    full = all(parts[k][0] == CELLS[k] for k in CELLS)
    ok = full and d > 0 and lb > 0 and all(p[1] >= -0.05 for p in parts.values())
    print(c, parts, (n, d, lb), "PASS" if ok else "FAIL", file=sys.stderr)
    if ok and (best is None or d > best[1]):
        best = (c, d)
if best:
    print(best[0])
