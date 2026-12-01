"""Paired R2 points check on one opponent list x seed file (both roles), candidate vs base; exit 0 = pass.

  python lab/r2_tools/pcheck.py RESULTS.jsonl OPPS.txt SEEDS.txt CAND [--base ecd20] [--min -0.02]
Passes when base and candidate have every expected pair and delta points/pair >= --min (gatecheck.perch: fresh,
hash-checked rows only)."""
import argparse
import sys

import gatecheck

ap = argparse.ArgumentParser()
ap.add_argument("results"); ap.add_argument("opps"); ap.add_argument("seeds"); ap.add_argument("cand")
ap.add_argument("--base", default="ecd20"); ap.add_argument("--min", type=float, default=-0.02)
a = ap.parse_args()
need, nb, n, d, ol = gatecheck.perch(a.results, a.opps, a.seeds, a.cand, a.base)
ok = nb == need and n == need and d >= a.min
print(f"{a.cand}: pairs base {nb}/{need} cand {n}/{need}  d pts/pair {d:+.3f} (min {a.min:+.3f})  offense wins lost {ol}"
      f"  {'ok' if ok else 'FAIL'}")
sys.exit(0 if ok else 1)
