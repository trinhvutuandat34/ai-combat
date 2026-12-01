"""Pass-1 outcome of league rows with a pass scan (R4_PLAN 4b calibration): per candidate, the share of games whose
first pass is lost (HP taken > dealt and taken >= 25), points/game, W/D/L, by opponent group.
  python lab/r2_tools/ttp1.py lab/results/tt_cal.jsonl --opps lab/archetypes/tt_cal.txt"""
import argparse
import collections
import json


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results")
    ap.add_argument("--opps", required=True)
    a = ap.parse_args()
    group = {}
    for line in open(a.opps, encoding="utf-8"):
        if line.split("#")[0].strip():
            group[line.split("#")[0].strip()] = line.split("#")[1].strip() if "#" in line else "?"
    by = collections.defaultdict(list)
    for line in open(a.results, encoding="utf-8"):
        r = json.loads(line)
        if r.get("failed") or r["opponent"] not in group or not (r.get("scan") or {}).get("passes"):
            continue
        taken, dealt = r["scan"]["passes"][0]["dmg"]
        by[r["cand"]].append((group[r["opponent"]], taken > dealt and taken >= 25, r["points"], r["tag"], taken, dealt))
    for cand, g in by.items():
        n = len(g)
        tags = collections.Counter(x[3] for x in g)
        print(f"{cand}  n {n}  pass-1 lost {sum(x[1] for x in g)}/{n} = {sum(x[1] for x in g) / n:.0%}  "
              f"pts/g {sum(x[2] for x in g) / n:.3f}  {dict(tags)}  p1 HP taken/dealt "
              f"{sum(x[4] for x in g) / n:.1f}/{sum(x[5] for x in g) / n:.1f}")
        for k in sorted({x[0] for x in g}):
            s = [x for x in g if x[0] == k]
            print(f"   {k:24s} n {len(s):3d}  p1 lost {sum(x[1] for x in s) / len(s):4.0%}  "
                  f"pts/g {sum(x[2] for x in s) / len(s):.2f}")


if __name__ == "__main__":
    main()
