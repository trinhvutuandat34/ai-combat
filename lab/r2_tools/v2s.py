"""Paired score of CAND vs BASE on one results file (rule v2s helper, lab/R4_PLAN.md 11-09 10:15).

  python lab/r2_tools/v2s.py RESULTS OPPLIST CAND [--base c23_dl2dn] [--seeds FILE] [--minalt FT --maxalt FT]

Prints n, d pts/g with the pinned 95 % CI (r3score.boot_means, opp x seed, seeds within cell, 1,000, rng 1),
W, HP diff/g, per cell, per sub-pool, identical-game count, median win time. --seeds keeps only those seeds.
"""
import argparse, collections, os, statistics as S, sys

sys.path.insert(0, os.path.dirname(__file__))
from rulev2 import pairs
from r3score import boot_means, interval

ap = argparse.ArgumentParser()
ap.add_argument("results"); ap.add_argument("opps"); ap.add_argument("cand")
ap.add_argument("--base", default="c23_dl2dn"); ap.add_argument("--seeds", default="")
a = ap.parse_args()
P = pairs(a.results, a.opps, a.cand, a.base)
if a.seeds:
    keep = {int(l.split("#")[0]) for l in open(a.seeds) if l.split("#")[0].strip()}
    P = [p for p in P if p[0][1] in keep]
if not P:
    sys.exit("no pairs")
dd = lambda b, x: x["points"] - b["points"]
d = S.mean(dd(b, x) for _, b, x in P)
idx = collections.defaultdict(list)
for k, b, x in P:
    idx[(k[0], k[1])].append(dd(b, x))
lo, hi = interval(boot_means(idx, sorted({k[0] for k, _, _ in P}), sorted({k[1] for k, _, _ in P}), 1000, True), 0.95)
W = lambda i: sum(p[i]["tag"] == "W" for p in P)
hp = lambda r: r["hp_me"] - r["hp_opp"]
same = sum(b["tag"] == x["tag"] and abs(b["time_s"] - x["time_s"]) < 1e-6 and abs(hp(b) - hp(x)) < 1e-6 for _, b, x in P)
wt = lambda i: S.median([p[i]["time_s"] for p in P if p[i]["tag"] == "W"] or [0])
print(f"{a.cand} vs {a.base}: n {len(P)} d {d:+.3f} 95% [{lo:+.3f},{hi:+.3f}]  W {W(2)} vs {W(1)} "
      f"(+{sum(x['tag']=='W' and b['tag']!='W' for _,b,x in P)} / -{sum(b['tag']=='W' and x['tag']!='W' for _,b,x in P)})"
      f"  HP {S.mean(hp(x)-hp(b) for _,b,x in P):+.1f}/g  identical {same}  winT med {wt(2):.0f} vs {wt(1):.0f} s")
for name, key in (("cell", lambda k: f"c{k[1] % 4}"), ("pool", lambda k: k[0].replace(chr(92), "/").split("/")[2])):
    g = collections.defaultdict(list)
    for k, b, x in P:
        g[key(k)].append((b, x))
    print(f"  {name}: " + "  ".join(f"{c} {S.mean(dd(b,x) for b,x in v):+.3f} W{sum(x['tag']=='W' for _,x in v)}/{sum(b['tag']=='W' for b,_ in v)}/{len(v)}" for c, v in sorted(g.items())))
