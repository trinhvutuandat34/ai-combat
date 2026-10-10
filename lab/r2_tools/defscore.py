"""Defense-side (perch_offense, side red) paired screen vs a base: W-L-X, points, HP, survival, flips, bootstrap.

  python lab/r2_tools/defscore.py RESULTS.jsonl --base SUBMIT_apex_v19 --cands a b c [--opps FILE] [--seeds FILE]
For changes that only touch defensive branches; the round-2 pair score is lab/r2_tools/r2score.py.
"""
import argparse
import collections
import random
import statistics as S

import freshrows


def stem(p):
    return p.replace(chr(92), "/").split("/")[-1].rsplit(".", 1)[0]


ap = argparse.ArgumentParser()
ap.add_argument("results", nargs="+")
ap.add_argument("--base", default="SUBMIT_apex_v19")
ap.add_argument("--cands", nargs="+", required=True)
ap.add_argument("--opps"); ap.add_argument("--seeds")
ap.add_argument("--side", default="red")
a = ap.parse_args()
# only rows of the current candidate / opponent files and environment (freshrows); one file per stem
rows, stale, legacy = freshrows.load(a.results, scenario="perch_offense")
print(f"(rows: {len(rows)} current, {stale} stale and {legacy} legacy dropped)")
R, owner = collections.defaultdict(dict), {}
for r in rows:
    if r["side"] != a.side:
        continue
    st = stem(r["cand"])
    if owner.setdefault(st, r["cand"]) != r["cand"]:
        raise SystemExit(f"two candidate files share the stem {st!r}: {owner[st]} and {r['cand']}")
    R[st][(r["opponent"].replace(chr(92), "/"), int(r["seed"]))] = r
ko = {l.split("#")[0].split()[0] for l in open(a.opps, encoding="utf-8") if l.split("#")[0].strip()} if a.opps else None
ks = {int(l.split("#")[0]) for l in open(a.seeds, encoding="utf-8") if l.split("#")[0].strip()} if a.seeds else None
B = R[a.base]
pts = lambda r: {"W": 3, "D": 1}.get(r["tag"], 0)
hp = lambda r: r["hp_me"] - r["hp_opp"]
for c in a.cands:
    G = R.get(c, {})
    keys = sorted(k for k in G if k in B and (ko is None or k[0] in ko) and (ks is None or k[1] in ks))
    if not keys:
        print(f"{c}: no paired rows"); continue
    def summ(X):
        t = collections.Counter(X[k]["tag"] for k in keys)
        sv = [X[k]["time_s"] for k in keys if X[k]["tag"] == "L"]
        return (f"{t['W']:3}-{t['D']}-{t['L']:3}-{t['X']:2} HP {S.mean(hp(X[k]) for k in keys):+6.1f} "
                f"surv(L) med {S.median(sv) if sv else float('nan'):5.1f}s")
    g = sum(G[k]["tag"] == "W" and B[k]["tag"] != "W" for k in keys)
    l = sum(G[k]["tag"] != "W" and B[k]["tag"] == "W" for k in keys)
    by = collections.defaultdict(list)
    for k in keys:
        by[k[0]].append(k)
    rng, ds = random.Random(1), []
    opps = list(by)
    for _ in range(2000):
        smp = [k for o in (rng.choice(opps) for _ in opps) for k in by[o]]
        ds.append(sum(pts(G[k]) - pts(B[k]) for k in smp) / len(smp))
    ds.sort()
    # two-way (opponent x seed) bootstrap: per-seed effects are large (geometry), resample both factors
    bys = collections.defaultdict(list)
    for k in keys:
        bys[k[1]].append(k)
    seeds_l, d2 = list(bys), []
    for _ in range(2000):
        oo = collections.Counter(rng.choice(opps) for _ in opps)
        ss = collections.Counter(rng.choice(seeds_l) for _ in seeds_l)
        num = den = 0
        for k in keys:
            w = oo[k[0]] * ss[k[1]]
            if w:
                num += w * (pts(G[k]) - pts(B[k])); den += w
        d2.append(num / den if den else 0.0)
    d2.sort()
    d = sum(pts(G[k]) - pts(B[k]) for k in keys) / len(keys)
    print(f"{c:10} n {len(keys)}  base {summ(B)}  cand {summ(G)}  +{g}/-{l}  d pts/game {d:+.3f} "
          f"[opp 90% {ds[100]:+.3f},{ds[1899]:+.3f} | 2-way {d2[100]:+.3f},{d2[1899]:+.3f}]  d HP {S.mean(hp(G[k]) - hp(B[k]) for k in keys):+.1f}")
