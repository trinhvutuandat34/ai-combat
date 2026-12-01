"""Style-weighted paired score of perch rows vs a base (lab/V22_PLAN.md 4).

  python lab/r2_tools/v22score.py RESULTS.jsonl [...] --opps lab/archetypes/rf_dev.txt --base SUBMIT_apex_v20 \
      --cands x_bn90 x_noab [--side red|blue|both] [--seeds FILE]

Groups come from the opponent list ('# ATTACK_DEFENSE' labels from mk_realfam.py; the attack style is the part before
the last '_'). Per candidate: per-style W-D-L and points/game, the style-weighted points/game (real-field weights
press .64 / ab_cap .14 / ab_full .22; any other group weighs as press) minus the base, wins gained / lost, and a
two-way (opponent x seed) bootstrap 90 % interval of the weighted difference. Only (opponent, seed, side) cells
that both the base and the candidate have are scored.
"""
import argparse
import collections
import random

import freshrows

W = {"PRESS": 0.64, "AB_CAP": 0.14, "AB_FULL": 0.22}


def stem(p):
    return p.replace(chr(92), "/").split("/")[-1].rsplit(".", 1)[0]


def groups(path):
    out = {}
    for line in open(path, encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        p, _, g = line.partition("#")
        out[p.strip()] = g.strip().rsplit("_", 1)[0] if "_" in g else g.strip()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results", nargs="+")
    ap.add_argument("--opps", required=True)
    ap.add_argument("--base", default="SUBMIT_apex_v20")
    ap.add_argument("--cands", nargs="+", required=True)
    ap.add_argument("--side", default="red", choices=("red", "blue", "both"))
    ap.add_argument("--seeds")
    ap.add_argument("--boot", type=int, default=2000)
    a = ap.parse_args()
    grp = groups(a.opps)
    keep = None
    if a.seeds:
        keep = {int(l.split("#")[0]) for l in open(a.seeds) if l.split("#")[0].strip()}
    rows, stale, legacy = freshrows.load(a.results, scenario="perch_offense")
    R = collections.defaultdict(dict)
    for r in rows:
        if r["opponent"] not in grp or (a.side != "both" and r["side"] != a.side):
            continue
        if keep is not None and int(r["seed"]) not in keep:
            continue
        R[stem(r["cand"])][(r["opponent"], int(r["seed"]), r["side"])] = r
    base = R.get(a.base, {})
    print(f"(rows: {len(rows)} current, {stale} stale, {legacy} legacy; base cells {len(base)})")
    wt = lambda o: W.get(grp[o], W["PRESS"])
    for c in a.cands:
        cand = R.get(c, {})
        cells = sorted(set(base) & set(cand))
        if not cells:
            print(f"{c}: no paired cells")
            continue
        st = collections.defaultdict(lambda: [collections.Counter(), collections.Counter(), 0])
        gain = lose = 0
        for k in cells:
            g = grp[k[0]]
            st[g][0][base[k]["tag"]] += 1
            st[g][1][cand[k]["tag"]] += 1
            gain += base[k]["tag"] != "W" and cand[k]["tag"] == "W"
            lose += base[k]["tag"] == "W" and cand[k]["tag"] != "W"
        # weighted points/game: style mean of points, weighted by real-field share (styles present only)
        def wpts(sel):
            by = collections.defaultdict(list)
            for k in sel:
                by[grp[k[0]]].append(cand[k]["points"] - base[k]["points"])
            tot = sum(W.get(g, W["PRESS"]) for g in by)
            return sum(W.get(g, W["PRESS"]) * sum(v) / len(v) for g, v in by.items()) / tot
        d = wpts(cells)
        opps = sorted({k[0] for k in cells})
        seeds = sorted({k[1] for k in cells})
        idx = collections.defaultdict(list)
        for k in cells:
            idx[(k[0], k[1])].append(k)
        rng = random.Random(1)
        boots = []
        for _ in range(a.boot):
            oo = [rng.choice(opps) for _ in opps]
            ss = [rng.choice(seeds) for _ in seeds]
            sel = [k for o in oo for s in ss for k in idx.get((o, s), [])]
            if sel:
                boots.append(wpts(sel))
        boots.sort()
        lo, hi = boots[int(0.05 * len(boots))], boots[int(0.95 * len(boots))]
        print(f"{c:14} cells {len(cells):4}  weighted d pts/game {d:+.3f} [{lo:+.3f},{hi:+.3f}]  wins +{gain}/-{lose}")
        for g in sorted(st):
            b, n, _ = st[g]
            tb, tn = sum(b.values()), sum(n.values())
            print(f"    {g:8} base W{b['W']:3}/{tb}  cand W{n['W']:3}/{tn}  ({100 * (n['W'] - b['W']) / tb:+.1f} %)")


if __name__ == "__main__":
    main()
