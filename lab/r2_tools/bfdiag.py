"""Butterfly diagnosis per candidate (lab/R3_BF_PLAN.md P0): first-pass race, kill timing, side effect per seed.

  python lab/r2_tools/bfdiag.py RESULTS.jsonl [--cands SUBMIT_apex_v20 ...] [--opps LIST]

Needs rows played with the pass scanner (league.py without --fast). Pass fields (lab/league_scan.py): dmg = [HP we
lost, HP the foe lost], ata_in / ata_min = [ours, theirs]. A "damaging pass" is one where either side lost HP.
"""
import argparse
import collections
import statistics as S

import freshrows
from r3score import groups, stem


def q(xs, f):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(f * len(xs)))] if xs else float("nan")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results", nargs="+")
    ap.add_argument("--cands", nargs="*", default=None)
    ap.add_argument("--opps", nargs="*", default=None)
    a = ap.parse_args()
    rows, _, _ = freshrows.load(a.results, scenario="butterfly")
    keep = groups(a.opps) if a.opps else None
    by = collections.defaultdict(list)
    for r in rows:
        if keep is None or r["opponent"] in keep:
            by[stem(r["cand"])].append(r)
    for c in a.cands or sorted(by):
        rs = by.get(c, [])
        sc = [r for r in rs if r.get("scan")]
        print(f"=== {c}: {len(rs)} games ({len(sc)} scanned)")
        if not sc:
            continue
        firsts, n_pass = [], []
        for r in sc:
            dp = [p for p in r["scan"]["passes"] if sum(p["dmg"]) > 0]
            n_pass.append(len(dp))
            if dp:
                firsts.append((dp[0], r))
        won1 = [(p, r) for p, r in firsts if p["dmg"][1] > p["dmg"][0]]
        lost1 = [(p, r) for p, r in firsts if p["dmg"][1] < p["dmg"][0]]
        w = lambda xs: sum(r["tag"] == "W" for _, r in xs)
        print(f"  first damaging pass: n {len(firsts)}  t_in median {S.median(p['t_in'] for p, _ in firsts):.1f} s"
              f"  kind {dict(collections.Counter(p['kind'] for p, _ in firsts))}")
        print(f"    won it {len(won1)} -> game W {w(won1)}  |  lost it {len(lost1)} -> game W {w(lost1)}"
              f"  |  even {len(firsts) - len(won1) - len(lost1)}")
        for lab, xs in (("won", won1), ("lost", lost1)):
            if xs:
                print(f"    {lab:4}: our ATA in/min {S.median(p['ata_in'][0] for p, _ in xs):5.1f}/"
                      f"{S.median(p['ata_min'][0] for p, _ in xs):4.1f}  theirs {S.median(p['ata_in'][1] for p, _ in xs):5.1f}/"
                      f"{S.median(p['ata_min'][1] for p, _ in xs):4.1f}  dmg dealt/taken {S.mean(p['dmg'][1] for p, _ in xs):.0f}/"
                      f"{S.mean(p['dmg'][0] for p, _ in xs):.0f}  kcas {S.median(p['kcas'][0] for p, _ in xs):.0f}/"
                      f"{S.median(p['kcas'][1] for p, _ in xs):.0f}")
        print(f"  damaging passes per game: median {S.median(n_pass)}  dist {sorted(collections.Counter(n_pass).items())}")
        wt = [r["time_s"] for r in rs if r["tag"] == "W"]
        lt = [r["time_s"] for r in rs if r["tag"] == "L"]
        print(f"  end time W median {q(wt, .5):.1f} p90 {q(wt, .9):.1f} | L median {q(lt, .5):.1f} p90 {q(lt, .9):.1f}"
              f"  | games past 60 s {sum(r['time_s'] > 60 for r in rs)}, past 180 s {sum(r['time_s'] > 180 for r in rs)}")
        winhp = [r["hp_me"] for r in rs if r["tag"] == "W"]
        print(f"  winner HP when we win: median {q(winhp, .5):.0f}  share <= 20 HP {sum(h <= 20 for h in winhp) / max(1, len(winhp)):.0%}")
        pair = collections.defaultdict(dict)
        for r in rs:
            pair[(r["opponent"], int(r["seed"]))][r["side"]] = r["tag"]
        both = [v for v in pair.values() if len(v) == 2]
        if both:
            k = collections.Counter("WW" if v["blue"] == v["red"] == "W" else "LL" if v["blue"] == v["red"] == "L"
                                    else "blue_wins" if (v["blue"], v["red"]) == ("W", "L")
                                    else "red_wins" if (v["blue"], v["red"]) == ("L", "W") else "other"
                                    for v in both)
            print(f"  side pairs (same opp+seed, both sides): {len(both)}  {dict(k)}")
            per_seed = collections.defaultdict(collections.Counter)
            for (o, s), v in pair.items():
                for side, t in v.items():
                    per_seed[s][(side, t)] += 1
            for s, cnt in sorted(per_seed.items()):
                print(f"    seed {s}: W as blue {cnt[('blue', 'W')]}/{cnt[('blue', 'W')] + cnt[('blue', 'L')] + cnt[('blue', 'D')]}"
                      f"  W as red {cnt[('red', 'W')]}/{cnt[('red', 'W')] + cnt[('red', 'L')] + cnt[('red', 'D')]}")


if __name__ == "__main__":
    main()
