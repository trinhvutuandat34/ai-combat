"""Pre-registered eligibility check (lab/V20_PLAN.md 8.1): FINAL6 diverse-zoo R2 pairs, candidate vs ApexV19.

  python lab/r2_tools/zoocheck.py CAND_STEM [--min -0.02] [--pairs 400]
Only rows of the CURRENT candidate, base and opponent files and environment count (freshrows: hash-matched, stale
rows dropped). Exit 0 when the candidate has all `--pairs` pairs and delta points/pair >= --min, else exit 1 (so a
chain stops).
"""
import argparse
import sys

import freshrows

ap = argparse.ArgumentParser()
ap.add_argument("cand"); ap.add_argument("--min", type=float, default=-0.02); ap.add_argument("--pairs", type=int, default=400)
ap.add_argument("--base", default="SUBMIT_apex_v19")
a = ap.parse_args()
cells = set()
for line in open("lab/cells/r2s6.txt", encoding="utf-8"):
    f = line.split("#")[0].split()
    if len(f) == 4:
        cells.add((f[0], int(f[1]), f[2]))
rows, stale, legacy = freshrows.load(["lab/results/r2_final6.jsonl"], scenario="perch_offense")
R, owner = {}, {}
for r in rows:
    k = (r["opponent"], int(r["seed"]), r["side"])
    if k not in cells:
        continue
    st = r["cand"].replace(chr(92), "/").split("/")[-1].rsplit(".", 1)[0]
    if owner.setdefault(st, r["cand"]) != r["cand"]:
        sys.exit(f"two candidate files share the stem {st!r}: {owner[st]} and {r['cand']}")
    R[(st, k)] = r
pts = lambda r: {"W": 3, "D": 1}.get(r["tag"], 0)
pairs = {(o, s) for (o, s, _) in cells}
ok = [p for p in pairs if all((st, p + (sd,)) in R for st in (a.cand, a.base) for sd in ("blue", "red"))]
d = sum(pts(R[(a.cand, p + (sd,))]) - pts(R[(a.base, p + (sd,))]) for p in ok for sd in ("blue", "red"))
d = d / len(ok) if ok else float("nan")
print(f"{a.cand}: {len(ok)} paired pairs from current rows ({stale} stale, {legacy} legacy dropped), "
      f"delta points/pair {d:+.3f} (min {a.min:+.3f}, need {a.pairs} pairs)")
sys.exit(0 if len(ok) >= a.pairs and d >= a.min else 1)
