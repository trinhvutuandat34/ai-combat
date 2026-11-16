"""R4 FINAL RULE v2 (lab/R4_PLAN.md, locked 11-08 18:00; CI method pinned 11-09 01:00), applied mechanically.

  python lab/r2_tools/rulev2.py nominate CAND     # vbroad x vb8 vs c23_dl2dn
  python lab/r2_tools/rulev2.py nominate2 CAND    # vbroad2 x vb2s8 (for ideas derived from vbroad)
  python lab/r2_tools/rulev2.py test2 CAND        # test2 x t2s8 vs the blind c23_dl2dn rows (only after naming CAND)

nominate: pooled d 95 % CI lower > 0 AND W(CAND) >= W(base) AND HP diff/g >= -2 AND every sub-pool d >= -0.15.
test2:    d > 0 AND CI lower > 0 AND W >= W(base) AND HP diff/g >= -2 AND every cell d >= -0.25 AND sdk_ex net
          wins lost <= 2.
CI = r3score.boot_means (opponent x seed crossed bootstrap, seeds resampled within their energy cell), 1,000
resamples, rng seed 1, 95 %. Pairs = same opponent, seed, side, current environment (freshrows). Exit 0 = PASS.
Every panel must be COMPLETE before any check runs: base and candidate each cover every opponent x seed of the
registered schedule and the same games (sides included); a partial / interrupted run exits non-zero = no PASS.
"""
import argparse, collections, os, statistics as S, sys

sys.path.insert(0, os.path.dirname(__file__))
import freshrows
from r3score import boot_means, interval, stem

BASE = "c23_dl2dn"
STAGES = {"nominate": ("lab/results/vbroad.jsonl", "lab/archetypes/vbroad.txt", "lab/_chk/vb8.txt"),
          "nominate2": ("lab/results/vbroad2.jsonl", "lab/archetypes/vbroad2.txt", "lab/_chk/vb2s8.txt"),   # ideas FROM vbroad
          "test2": ("lab/results/r4_test2.jsonl", "lab/archetypes/test2.txt", "lab/_chk/t2s8.txt")}
SDK_EX = ("lab/results/sdk_ex.jsonl", "lab/archetypes/sdk_ex.txt", "lab/_chk/sx8.txt")


def opps(path):
    return {l.split("#")[0].strip() for l in open(path, encoding="utf-8") if l.strip() and not l.lstrip().startswith("#")}


def seeds(path):
    return {int(s) for s in opps(path)}


def cover_error(b, x, opp_set, seed_set, label):
    """None if base rows `b` and candidate rows `x` (dicts keyed (opponent, seed, side)) both cover every
    opponent x seed of the schedule and the very same games; else the reason (-> no verdict)."""
    want = {(o, s) for o in opp_set for s in seed_set}
    for name, rows in (("base", b), ("cand", x)):
        miss = want - {(k[0], k[1]) for k in rows}
        if miss:
            return f"{label}: {name} misses {len(miss)} of {len(want)} opponent x seed games - incomplete panel"
    if b.keys() != x.keys():
        return f"{label}: base and cand played different games ({len(b.keys() ^ x.keys())} unpaired) - incomplete panel"
    return None


def pairs(results, opp_list, cand, base=BASE, seed_file=None):
    """Paired rows. With `seed_file` the panel must be complete (cover_error), else the run stops with exit 1."""
    ok = opps(opp_list)
    want_seeds = seeds(seed_file) if seed_file else None
    R = collections.defaultdict(dict)
    rows, _, _ = freshrows.load([results], scenario="back_to_back")
    for r in rows:
        if r["opponent"] in ok and (want_seeds is None or int(r["seed"]) in want_seeds):
            R[stem(r["cand"])][(r["opponent"], int(r["seed"]), r["side"])] = r
    b, x = R.get(base, {}), R.get(cand, {})
    if want_seeds is not None:
        err = cover_error(b, x, ok, want_seeds, results)
        if err:
            sys.exit(f"{err}; no verdict (FAIL)")
    return [(k, b[k], x[k]) for k in sorted(b.keys() & x.keys())]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=STAGES); ap.add_argument("cand")
    a = ap.parse_args()
    res, ol, sf = STAGES[a.stage]
    P = pairs(res, ol, a.cand, seed_file=sf)
    if not P:
        sys.exit(f"no paired rows for {a.cand} vs {BASE} in {res}")
    d = S.mean(x["points"] - b["points"] for _, b, x in P)
    idx = collections.defaultdict(list)
    for k, b, x in P:
        idx[(k[0], k[1])].append(x["points"] - b["points"])
    lo, hi = interval(boot_means(idx, sorted({k[0] for k, _, _ in P}), sorted({k[1] for k, _, _ in P}), 1000, True), 0.95)
    wb, wx = sum(b["tag"] == "W" for _, b, _ in P), sum(x["tag"] == "W" for _, _, x in P)
    hp = S.mean((x["hp_me"] - x["hp_opp"]) - (b["hp_me"] - b["hp_opp"]) for _, b, x in P)
    checks = [(f"d {d:+.3f}, 95 % CI [{lo:+.3f},{hi:+.3f}]: lower > 0", lo > 0),
              (f"W {wx} vs base {wb}: not lower", wx >= wb),
              (f"HP diff/g {hp:+.1f} >= -2", hp >= -2)]
    if a.stage.startswith("nominate"):
        sub = collections.defaultdict(list)
        for k, b, x in P:
            sub[k[0].replace(chr(92), "/").split("/")[2]].append(x["points"] - b["points"])
        worst = min((S.mean(v), p) for p, v in sub.items())
        checks.append((f"every sub-pool d >= -0.15 (worst {worst[1]} {worst[0]:+.3f}; " +
                       ", ".join(f"{p} {S.mean(v):+.3f}" for p, v in sorted(sub.items())) + ")", worst[0] >= -0.15))
    else:
        cell = collections.defaultdict(list)
        for k, b, x in P:
            cell[k[1] % 4].append(x["points"] - b["points"])
        worst = min((S.mean(v), c) for c, v in cell.items())
        checks.insert(0, (f"d {d:+.3f} > 0", d > 0))
        checks.append((f"every cell d >= -0.25 (worst c{worst[1]} {worst[0]:+.3f})", worst[0] >= -0.25))
        sx = pairs(SDK_EX[0], SDK_EX[1], a.cand, seed_file=SDK_EX[2])
        net = sum(b["tag"] == "W" and x["tag"] != "W" for _, b, x in sx) - sum(x["tag"] == "W" and b["tag"] != "W" for _, b, x in sx)
        checks.append((f"sdk_ex net wins lost {net} <= 2 (n {len(sx)})", bool(sx) and net <= 2))
    print(f"RULE v2 {a.stage}: {a.cand} vs {BASE}, {len(P)} paired games ({res})")
    for txt, ok in checks:
        print(f"  {'PASS' if ok else 'FAIL'}  {txt}")
    allok = all(ok for _, ok in checks)
    print("  ->", "PASS" if allok else "FAIL (keep dl2dn)")
    sys.exit(0 if allok else 1)


if __name__ == "__main__":
    main()
