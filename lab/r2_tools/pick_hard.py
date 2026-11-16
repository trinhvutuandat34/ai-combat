"""Adversary selection for the R4 loop (lab/R4_PLAN.md 6): keep the k opponents of a generated pool that the current
leader scores worst against (mean points, then mean HP difference). Outcome statistics only - nothing fitted to
replays (rule D2 / rulebook 11.3).
  python lab/r2_tools/pick_hard.py RESULTS --opps POOL.txt --cand LEADER --k 16 --out HARD.txt"""
import argparse
import collections
import json


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results")
    ap.add_argument("--opps", required=True)
    ap.add_argument("--cand", required=True)
    ap.add_argument("--k", type=int, default=16)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    lines = {l.split("#")[0].strip(): l.rstrip("\n") for l in open(a.opps, encoding="utf-8") if l.split("#")[0].strip()}
    g = collections.defaultdict(list)
    for line in open(a.results, encoding="utf-8"):
        r = json.loads(line)
        if not r.get("failed") and a.cand in r["cand"] and r["opponent"] in lines:
            g[r["opponent"]].append((r["points"], r["hp_me"] - r["hp_opp"]))
    if len(g) < len(lines):
        raise SystemExit(f"only {len(g)} of {len(lines)} opponents played")
    rank = sorted(g, key=lambda o: (sum(p for p, _ in g[o]) / len(g[o]), sum(h for _, h in g[o]) / len(g[o]), o))
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(f"# hardest {a.k} of {a.opps} for {a.cand} (pick_hard.py, mean points then HP diff)\n")
        for o in rank[:a.k]:
            f.write(lines[o] + "\n")
    for o in rank[:a.k]:
        print(f"{sum(p for p, _ in g[o]) / len(g[o]):.2f}  {o}")


if __name__ == "__main__":
    main()
