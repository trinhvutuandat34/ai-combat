"""Perch-defence screen read-out (lab/FINALS_PLAN.md 11-17): every candidate in FILE vs --base, paired on the games both
played (fresh rows only). Points / game, HP diff, W-D-L, hard-deck losses, win flips, bootstrap 95 % CI over opponents
and over (opponent, seed) cells.
  python lab/r2_tools/pdscore.py lab/results/pd_dev.jsonl [--base c56_v15nl]"""
import collections
import random
import statistics as st
import sys

import freshrows

args = sys.argv[1:]
BASE = args[args.index("--base") + 1] if "--base" in args else "c56_v15nl"
nm = lambda r: r["cand"].replace(chr(92), "/").split("/")[-1][:-5]
key = lambda r: (r["opponent"].replace(chr(92), "/"), r["seed"], r["side"], r.get("scenario"))
hp = lambda r: r["hp_me"] - r["hp_opp"]


def boot(ks, f, unit, n=4000):
    by = collections.defaultdict(list)
    for k in ks:
        by[unit(k)].append(f(k))
    us, rng = list(by), random.Random(1)
    out = sorted(st.mean([x for u in (rng.choice(us) for _ in us) for x in by[u]]) for _ in range(n))
    return out[int(0.025 * n)], out[int(0.975 * n)]


def line(lab, X, ks):
    c = collections.Counter(X[k]["tag"] for k in ks)
    deck = sum(X[k]["condition"] == "hard_deck" and X[k]["tag"] == "L" for k in ks)
    return (f"{lab:14s} {c['W']:3d}-{c['D']:2d}-{c['L']:3d}-{c['X']:2d}X pts/g {st.mean(X[k]['points'] for k in ks):.3f} "
            f"HP {st.mean(hp(X[k]) for k in ks):+6.1f} deckL {deck:2d} timeout {sum(X[k]['condition'] == 'timeout' for k in ks):3d}")


def main():
    rows, stale, _ = freshrows.load([a for a in args if a.endswith(".jsonl")])
    D = collections.defaultdict(dict)
    for r in rows:
        D[nm(r)][key(r)] = r
    B = D[BASE]
    print(f"stale rows ignored: {stale}")
    for name, C in sorted(D.items(), key=lambda x: x[0] != BASE):
        ks = sorted(set(B) & set(C))
        if not ks:
            continue
        print(line(name, C, ks), f"n {len(ks)}")
        if name == BASE:
            continue
        dp = lambda k: C[k]["points"] - B[k]["points"]
        dh = lambda k: hp(C[k]) - hp(B[k])
        up = sum(C[k]["tag"] == "W" and B[k]["tag"] != "W" for k in ks)
        dn = sum(B[k]["tag"] == "W" and C[k]["tag"] != "W" for k in ks)
        same = sum(all(C[k][f] == B[k][f] for f in ("tag", "condition", "time_s", "hp_me", "hp_opp")) for k in ks)
        po, pc = boot(ks, dp, lambda k: k[0]), boot(ks, dp, lambda k: k[:2])
        print(f"{'':14s} dpts {st.mean(map(dp, ks)):+.3f} opp-CI [{po[0]:+.3f},{po[1]:+.3f}] cell-CI [{pc[0]:+.3f},{pc[1]:+.3f}] "
              f"dHP {st.mean(map(dh, ks)):+5.1f} flips +{up}/-{dn} identical {same}")


if __name__ == "__main__":
    main()
