"""Rank every candidate run on one ladder by rulebook 8, against the team's goal.

With dozens of candidates in flight, reading one compare at a time does not show which
tree is actually best. This loads every lab/results/<prefix>*.json for a ladder and ranks
them the way the leaderboard does - points, then average HP differential, then kill wins -
and marks whether each meets the goal, scaled to the 40-match battery:
  * W/D/L 38/0/2 or better  -> at most 2 non-wins per 40 matches (no_contact is a loss)
  * average HP diff > +73.3 -> rank 1's tiebreak value (2026-09-15)
  * a kill win in every win -> 38 kills per 40 matches

Usage:
  python lab/leaderboard.py                     # battery ladder (bat_*.json)
  python lab/leaderboard.py --prefix all_       # all-opponents ladder
  python lab/leaderboard.py --top 15 --nonwins  # also list each top tree's non-win cells
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
GOAL_NONWINS_PER_40 = 2
GOAL_HP = 73.3


def load(prefix):
    runs = []
    for path in glob.glob(os.path.join(ROOT, "lab", "results", f"{prefix}*.json")):
        try:
            d = json.load(open(path))
        except (OSError, ValueError):
            continue
        rows = d.get("rows") or []
        if not rows or "points" not in rows[0]:
            continue
        n = len(rows)
        wins = sum(r["tag"] == "W" for r in rows)
        runs.append(dict(
            tag=os.path.splitext(os.path.basename(path))[0][len(prefix):],
            n=n, points=sum(r["points"] for r in rows), wins=wins,
            draws=sum(r["tag"] == "D" for r in rows),
            losses=sum(r["tag"] in ("L", "X") for r in rows),
            hp=sum(r["hp_me"] - r["hp_opp"] for r in rows) / n,
            kills=sum(bool(r.get("kill")) for r in rows),
            errors=sum(r.get("condition") == "error" for r in rows),
            rows=rows))
    return runs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prefix", default="bat_", help="result file prefix, e.g. bat_ or all_")
    ap.add_argument("--top", type=int, default=25)
    ap.add_argument("--nonwins", action="store_true", help="list non-win cells of listed runs")
    args = ap.parse_args()

    runs = load(args.prefix)
    if not runs:
        print(f"no {args.prefix}*.json results")
        return 1
    sizes = {r["n"] for r in runs}
    if len(sizes) > 1:
        print(f"NOTE: runs cover different match counts {sorted(sizes)} - compare within a size")
    runs.sort(key=lambda r: (-r["points"] / r["n"], -r["hp"], -r["kills"] / r["n"]))

    print(f"{'#':>3}  {'tree':<30}{'n':>4}  {'W-D-L':<9}{'pts':>5}{'HPdiff':>8}{'kills':>6}"
          f"   per-40: {'nonW':>5}{'kills':>6}  goal")
    for i, r in enumerate(runs[:args.top], 1):
        nonwins40 = (r["n"] - r["wins"]) * 40 / r["n"]
        kills40 = r["kills"] * 40 / r["n"]
        met = [nonwins40 <= GOAL_NONWINS_PER_40 + 1e-9, r["hp"] > GOAL_HP, r["kills"] == r["wins"]]
        goal = "".join("Y" if m else "." for m in met)
        err = f"  ({r['errors']} ERRORS)" if r["errors"] else ""
        print(f"{i:>3}  {r['tag']:<30}{r['n']:>4}  {r['wins']}-{r['draws']}-{r['losses']:<5}"
              f"{r['points']:>5}{r['hp']:>+8.1f}{r['kills']:>6}   {nonwins40:>13.1f}{kills40:>6.1f}"
              f"  {goal}{err}")
        if args.nonwins:
            for row in sorted((x for x in r["rows"] if x["tag"] != "W"),
                              key=lambda x: (x["opponent"], x["scenario"])):
                print(f"        {row['tag']} {os.path.basename(row['opponent']):<26}"
                      f"{row['scenario']:<15}s{row['seed']:<11}{row['condition']:<12}"
                      f"HPd {row['hp_me'] - row['hp_opp']:+.1f}")
    print("\ngoal columns: [<=2 non-wins per 40] [HP diff > +73.3] [every win a kill]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
