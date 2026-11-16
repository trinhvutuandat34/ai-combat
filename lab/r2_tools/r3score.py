"""neutral_duel or butterfly rows (any WEZ rule) per candidate and opponent group, paired vs a base (lab/R3_PLAN.md,
lab/R3_BF_PLAN.md).

  python lab/r2_tools/r3score.py RESULTS.jsonl --opps LIST [LIST2 ...] --base SUBMIT_apex_v20 [--cands a b] [--boot 1000]
      [--wez 60:5,150:10,300:15]       # rows played under lab/wezsched.py: the fingerprint must match that rule
      [--scenario butterfly]           # phases 0-60 / 60-180 / 180-300 s (the timed-WEZ tier openings)
      [--scenario back_to_back]        # timed WEZ as butterfly; adds a per-energy-cell (seed % 4) breakdown

Rows are taken as stored (league.py already keeps only current-environment rows per file; files of different WEZ rules
must not be mixed). Per candidate: points/game (W3/D1/L0, no_contact X = 0), W-D-L-X, HP diff/game, kill time by
phase (0-60 / 60-150 / 150-300 s), per group W %; paired vs base: wins gained / lost, d points/game with an
opponent x seed bootstrap interval (--ci, default 0.90 = 5-95 %; --strat-cell resamples seeds within
their back_to_back energy cell; R4 rule v2 uses --ci 0.95 --strat-cell), and the group whose W
share drops most.
"""
import argparse
import collections
import os
import random
import statistics as S

import freshrows


def stem(p):
    return p.replace(chr(92), "/").split("/")[-1].rsplit(".", 1)[0]


def groups(paths):
    out = {}
    for path in paths:
        for line in open(path, encoding="utf-8"):
            if line.startswith("#") or not line.strip():
                continue
            p, _, g = line.partition("#")
            out[p.strip()] = (g.strip() or "?").split()[0]
    return out


P2_END = 150.0                     # neutral_duel lab rule; butterfly: 180 s (main sets it)


def phase(t):
    return "p1" if t < 60 else "p2" if t < P2_END else "p3"


def boot_means(idx, opps, seeds, n, strat_cell, rng_seed=1):
    """sorted bootstrap means of the paired diffs idx[(opponent, seed)] -> [d]: opponents and seeds resampled crossed;
    strat_cell resamples each seed within its back_to_back energy cell (seed % 4)."""
    rng = random.Random(rng_seed)
    by_cell = collections.defaultdict(list)
    for s in seeds:
        by_cell[s % 4].append(s)
    boots = []
    for _ in range(n):
        oo = [rng.choice(opps) for _ in opps]
        ss = [rng.choice(by_cell[s % 4]) for s in seeds] if strat_cell else [rng.choice(seeds) for _ in seeds]
        v = [x for o in oo for s in ss for x in idx.get((o, s), [])]
        if v:
            boots.append(S.mean(v))
    return sorted(boots)


def interval(boots, ci):
    q = (1 - ci) / 2
    return boots[int(q * len(boots))], boots[min(len(boots) - 1, int((1 - q) * len(boots)))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results", nargs="+")
    ap.add_argument("--opps", nargs="+", required=True)
    ap.add_argument("--base", default="SUBMIT_apex_v20")
    ap.add_argument("--cands", nargs="*", default=[])
    ap.add_argument("--boot", type=int, default=1000)
    ap.add_argument("--ci", type=float, default=0.90, help="two-sided bootstrap interval level")
    ap.add_argument("--strat-cell", action="store_true",
                    help="back_to_back: resample seeds within their energy cell (seed %% 4); the real format fixes the "
                         "cell mix (each cell once per pairing), so cell-mix variance is not sampling error")
    ap.add_argument("--wez", default="", help="WEZ schedule the rows were played under (empty = official engine)")
    ap.add_argument("--scenario", default="neutral_duel", choices=("neutral_duel", "butterfly", "butterfly_low", "back_to_back"))
    a = ap.parse_args()
    global P2_END
    P2_END = 150.0 if a.scenario == "neutral_duel" else 180.0
    if a.wez:
        os.environ["AICOMBAT_WEZ_SCHEDULE"] = a.wez
    else:
        os.environ.pop("AICOMBAT_WEZ_SCHEDULE", None)
    grp = groups(a.opps)
    rows, stale, legacy = freshrows.load(a.results, scenario=a.scenario)
    R = collections.defaultdict(dict)
    for r in rows:
        if r["opponent"] in grp:
            R[stem(r["cand"])][(r["opponent"], int(r["seed"]), r["side"])] = r
    print(f"(rows: {len(rows)} current, {stale} stale, {legacy} legacy)")
    for c in [a.base] + a.cands:
        g = R.get(c, {})
        if not g:
            print(c, "no rows")
            continue
        tags = collections.Counter(r["tag"] for r in g.values())
        pts = S.mean(r["points"] for r in g.values())
        hp = S.mean(r["hp_me"] - r["hp_opp"] for r in g.values())
        kills = collections.Counter(phase(r["time_s"]) for r in g.values() if r["tag"] == "W" and r["condition"] == "health_zero")
        deaths = collections.Counter(phase(r["time_s"]) for r in g.values() if r["tag"] == "L" and r["condition"] == "health_zero")
        print(f"{c:18} n {len(g):4} pts/g {pts:.3f} W{tags['W']} D{tags['D']} L{tags['L']} X{tags['X']}  HP {hp:+.1f}"
              f"  kills p1/p2/p3 {kills['p1']}/{kills['p2']}/{kills['p3']}  deaths {deaths['p1']}/{deaths['p2']}/{deaths['p3']}")
        bg = collections.defaultdict(collections.Counter)
        for k, r in g.items():
            bg[grp[k[0]]][r["tag"]] += 1
        print("   " + "  ".join(f"{k} {v['W']}/{sum(v.values())}" for k, v in sorted(bg.items())))
        if a.scenario == "back_to_back":
            bc = collections.defaultdict(list)
            for k, r in g.items():
                bc[k[1] % 4].append(r)
            print("   cells " + "  ".join(f"c{c} W{sum(r['tag'] == 'W' for r in v)}/{len(v)} {S.mean(r['points'] for r in v):.2f}"
                                       for c, v in sorted(bc.items())))
        if c == a.base:
            continue
        base = R.get(a.base, {})
        cells = sorted(set(base) & set(g))
        if not cells:
            continue
        gain = sum(base[k]["tag"] != "W" and g[k]["tag"] == "W" for k in cells)
        lose = sum(base[k]["tag"] == "W" and g[k]["tag"] != "W" for k in cells)
        d = S.mean(g[k]["points"] - base[k]["points"] for k in cells)
        idx = collections.defaultdict(list)
        for k in cells:
            idx[(k[0], k[1])].append(g[k]["points"] - base[k]["points"])
        opps = sorted({k[0] for k in cells})
        seeds = sorted({k[1] for k in cells})
        boots = boot_means(idx, opps, seeds, a.boot, a.strat_cell)
        worst = None
        for gname in sorted({grp[k[0]] for k in cells}):
            ks = [k for k in cells if grp[k[0]] == gname]
            dw = (sum(g[k]["tag"] == "W" for k in ks) - sum(base[k]["tag"] == "W" for k in ks)) / len(ks)
            if worst is None or dw < worst[1]:
                worst = (gname, dw)
        if a.scenario == "back_to_back":
            out = []
            for c in range(4):
                dv = [g[k]["points"] - base[k]["points"] for k in cells if k[1] % 4 == c]
                if len(dv) > 1:
                    out.append(f"c{c} {S.mean(dv):+.3f} (sd/sqrt(n) {S.stdev(dv) / len(dv) ** 0.5:.3f}, n {len(dv)})")
            print("   paired by cell: " + "  ".join(out))
        lo, hi = interval(boots, a.ci)
        print(f"   paired {len(cells)} cells: d pts/game {d:+.3f} [{lo:+.3f},{hi:+.3f}] ({a.ci:.0%})  wins +{gain}/-{lose}"
              f"  worst group {worst[0]} {100 * worst[1]:+.1f} %")


if __name__ == "__main__":
    main()
