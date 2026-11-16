"""Cross-candidate learning audit (lab/R4_PLAN.md, 11-08): every screened candidate, rejected ones included, paired
game by game vs a base on every result file where both played (same opponent, seed, side, current environment).

  python lab/r2_tools/xcand.py lab/results/mx3h.jsonl lab/results/mx1t.jsonl ... --base c23_dl2dn [--min-n 100]

Per candidate: pooled d pts/game +- se, wins gained / lost, HP diff; d per file; d per energy cell (seed % 4) with the
per-file sign string; ROBUST marks a cell effect with |d| >= 2 se pooled AND no file of n >= 16 in that cell showing
the opposite sign beyond its own se AND >= 2 such files agreeing (the only kind worth re-testing gated to that cell).
Pass-1 isolation: share of games whose first pass (entry time, damage) differs from the base, and d split into those
games vs the rest (a post-merge idea should leave pass 1 untouched; 11-08: otp / hyy leaked into the opening).
Flips: which base loss classes (losstax) the candidate fixes, which it creates. Matchups: best / worst opponent group.
se is the naive paired sd / sqrt(n) (screening only; decisions use r3score's bootstrap on fresh pools).
"""
import argparse, collections, glob, math, os, statistics as S, sys

sys.path.insert(0, os.path.dirname(__file__))
import freshrows
from losstax import loss_class


def stem(p):
    return p.replace(chr(92), "/").split("/")[-1].rsplit(".", 1)[0]


def group_map():
    g = {}
    for path in glob.glob("lab/archetypes/*.txt"):
        for line in open(path, encoding="utf-8"):
            p, _, tag = line.partition("#")
            if p.strip() and not line.lstrip().startswith("#"):
                g.setdefault(p.strip(), (tag.strip() or "?").split()[0])
    return g


def win_class(r):
    """how a won row was won: foe_deck / p1 / later / timeout."""
    ps = (r.get("scan") or {}).get("passes") or []
    if r["condition"] not in ("health_zero", "timeout"):
        return "foe_deck"
    if r["condition"] == "timeout":
        return "timeout"
    return "p1" if ps and ps[0]["dmg"][1] > ps[0]["dmg"][0] else "later"


def p1(r):
    ps = (r.get("scan") or {}).get("passes") or []
    return (round(ps[0]["t_in"], 1), ps[0]["dmg"]) if ps else None


def ms(xs):
    n = len(xs)
    return (S.mean(xs), (S.stdev(xs) / math.sqrt(n)) if n > 1 else 0.0) if n else (0.0, 0.0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--base", default="c23_dl2dn")
    ap.add_argument("--min-n", type=int, default=100, help="skip candidates with fewer paired games")
    a = ap.parse_args()
    grp = group_map()
    R = collections.defaultdict(lambda: collections.defaultdict(dict))  # file -> cand -> key -> row
    for f in a.files:
        rows, _, _ = freshrows.load([f], scenario="back_to_back")
        for r in rows:
            R[stem(f)][stem(r["cand"])][(r["opponent"], int(r["seed"]), r["side"])] = r
    cands = sorted({c for fr in R.values() for c in fr if c != a.base})
    summary = []
    for c in cands:
        pairs = []  # (file, cell, group, d, hp_d, base_row, cand_row)
        for f, fr in R.items():
            b, x = fr.get(a.base, {}), fr.get(c, {})
            for k in b.keys() & x.keys():
                rb, rx = b[k], x[k]
                pairs.append((f, k[1] % 4, grp.get(k[0], "?"), rx["points"] - rb["points"],
                              (rx["hp_me"] - rx["hp_opp"]) - (rb["hp_me"] - rb["hp_opp"]), rb, rx))
        if len(pairs) < a.min_n:
            continue
        d, se = ms([p[3] for p in pairs])
        gain = sum(p[6]["tag"] == "W" and p[5]["tag"] != "W" for p in pairs)
        lost = sum(p[5]["tag"] == "W" and p[6]["tag"] != "W" for p in pairs)
        hp = S.mean(p[4] for p in pairs)
        files = sorted({p[0] for p in pairs})
        per_f = "  ".join(f"{f} {ms([p[3] for p in pairs if p[0] == f])[0]:+.2f}/{sum(p[0] == f for p in pairs)}"
                          for f in files)
        print(f"\n{c:16s} n {len(pairs):4d}  d {d:+.3f} +- {se:.3f}  wins +{gain}/-{lost}  HP {hp:+.1f}  | {per_f}")
        ch = [p for p in pairs if p1(p[5]) != p1(p[6])]
        print(f"   pass 1 changed in {len(ch) / len(pairs):.0%} (cells {dict(sorted(collections.Counter(p[1] for p in ch).items()))})"
              f"  d from those {sum(p[3] for p in ch) / len(pairs):+.3f}, from pass-1-same {(sum(p[3] for p in pairs) - sum(p[3] for p in ch)) / len(pairs):+.3f}")
        cells = []
        for cell in range(4):
            cp = [p for p in pairs if p[1] == cell]
            cd, cse = ms([p[3] for p in cp])
            signs, contra, agree = "", False, 0
            for f in files:
                fp = [p[3] for p in cp if p[0] == f]
                fd, fse = ms(fp)
                signs += "0" if abs(fd) < 0.02 or not fp else "+" if fd > 0 else "-"
                if len(fp) >= 16 and fd * cd < 0 and abs(fd) > fse:
                    contra = True
                agree += len(fp) >= 16 and fd * cd > 0
            rob = "ROBUST" if cse and abs(cd) >= 2 * cse and not contra and agree >= 2 else ""
            cells.append(f"c{cell} {cd:+.2f}+-{cse:.2f} {signs} {rob}".rstrip())
            if rob:
                summary.append((c, cell, cd, cse, len(cp)))
        print("   cells  " + " | ".join(cells))
        fix = collections.Counter(loss_class(p[5]) for p in pairs if p[5]["tag"] == "L" and p[6]["tag"] == "W")
        brk = collections.Counter(loss_class(p[6]) for p in pairs if p[6]["tag"] == "L" and p[5]["tag"] == "W")
        how = collections.Counter(win_class(p[6]) for p in pairs if p[5]["tag"] == "L" and p[6]["tag"] == "W")
        print("   fixes base losses " + " ".join(f"{k} {v}" for k, v in fix.most_common()) +
              "  (won by " + " ".join(f"{k} {v}" for k, v in how.most_common()) + ")" +
              "  | creates losses " + " ".join(f"{k} {v}" for k, v in brk.most_common()))
        g = collections.defaultdict(list)
        for p in pairs:
            g[p[2]].append(p[3])
        gs = sorted((ms(v)[0], k, len(v)) for k, v in g.items() if len(v) >= 16)
        if gs:
            print(f"   matchups best {gs[-1][1]} {gs[-1][0]:+.2f}/{gs[-1][2]}  worst {gs[0][1]} {gs[0][0]:+.2f}/{gs[0][2]}")
    print("\nROBUST cell effects (re-test only gated to that cell, on fresh pools):")
    for c, cell, cd, cse, n in sorted(summary, key=lambda s: -s[2]):
        print(f"   {c:16s} c{cell} {cd:+.3f} +- {cse:.3f}  n {n}")


if __name__ == "__main__":
    main()
