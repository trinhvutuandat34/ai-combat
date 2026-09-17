"""Paired A/B diff of two arena result files, cell by cell.

Totals hide the shape of a change: +3 points can be one new win, or four new wins and
three new losses somewhere you were not looking. Every A/B in this lab has been read from
totals so far, and the single-cell tests that looked promising (v323) collapsed on the
wider ladder. This pairs rows on (opponent, scenario, seed, side) - the engine is
deterministic, so a paired cell differs only by the tree - and reports:
  1. every cell whose result flipped (W->L, X->W, ...), largest HP swing first
  2. net points / HP differential by scenario and by opponent
  3. cells present in only one file (the two runs did not cover the same ladder)

Opponents are keyed by their full path, not the file name: lab/reds/red_prime_like.yaml and
lab/reds/baseline_v321/red_prime_like.yaml share a basename and are different trees.

Usage:
  python lab/compare.py lab/results/chk_apex_v1_reds.json lab/results/chk_apex_v4_reds.json
  python lab/compare.py A.json B.json --all          # also list unchanged cells
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import sys


def norm(path):
    return os.path.normpath(path).replace("\\", "/")


def label(path):
    """Short display name: lab/reds/baseline_v321/red_prime_like.yaml -> baseline_v321/red_prime_like."""
    p = norm(path)
    for prefix in ("lab/reds/", "examples/"):
        if p.startswith(prefix):
            p = p[len(prefix):]
    return p[:-5] if p.endswith(".yaml") else p


def key(r):
    return (norm(r["opponent"]), r["scenario"], r["seed"], r["side"])


def hpd(r):
    return r["hp_me"] - r["hp_opp"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("base", help="reference result JSON (e.g. the incumbent)")
    ap.add_argument("cand", help="candidate result JSON")
    ap.add_argument("--all", action="store_true", help="list unchanged cells too")
    args = ap.parse_args()

    base = json.load(open(args.base))
    cand = json.load(open(args.cand))
    a = {key(r): r for r in base["rows"]}
    b = {key(r): r for r in cand["rows"]}
    for name, d, m in (("base", base, a), ("cand", cand, b)):
        if len(m) != len(d["rows"]):
            print(f"WARNING: {name} has {len(d['rows']) - len(m)} duplicate cells - later rows win")
    shared = sorted(a.keys() & b.keys())

    print(f"base: {base['agent']}  ({os.path.basename(args.base)})")
    print(f"cand: {cand['agent']}  ({os.path.basename(args.cand)})")
    print(f"paired cells: {len(shared)}")

    only = [("base", k) for k in sorted(a.keys() - b.keys())] + \
           [("cand", k) for k in sorted(b.keys() - a.keys())]
    if only:
        print(f"WARNING: {len(only)} cells are not paired - totals below cover shared "
              f"cells only")
        for who, k in only:
            print(f"  only in {who}: {' '.join(map(str, k))}")
    if not shared:
        return 1

    by_scen = collections.defaultdict(lambda: [0, 0.0])
    by_opp = collections.defaultdict(lambda: [0, 0.0])
    changed = []
    for k in shared:
        ra, rb = a[k], b[k]
        dp = rb["points"] - ra["points"]
        dh = hpd(rb) - hpd(ra)
        for bucket in (by_scen[k[1]], by_opp[label(k[0])]):
            bucket[0] += dp
            bucket[1] += dh
        if args.all or ra["tag"] != rb["tag"]:
            changed.append((k, ra, rb, dp, dh))

    hdr = (f"{'opponent':<32}{'scenario':<15}{'sd':>11}{'side':>6}  "
           f"{'result':<7}{'dPts':>5}{'HPd base':>10}{'HPd cand':>10}  condition")
    print()
    print(hdr)
    print("-" * (len(hdr) + 10))
    for k, ra, rb, dp, dh in sorted(changed, key=lambda c: (-abs(c[3]), -abs(c[4]))):
        print(f"{label(k[0]):<32}{k[1]:<15}{k[2]:>11}{k[3]:>6}  "
              f"{ra['tag'] + '->' + rb['tag']:<7}{dp:>+5}{hpd(ra):>10.1f}{hpd(rb):>10.1f}"
              f"  {ra['condition']} -> {rb['condition']}")
    if not changed:
        print("  (no result flips)")

    n = len(shared)
    pa = sum(a[k]["points"] for k in shared)
    pb = sum(b[k]["points"] for k in shared)
    ha = sum(hpd(a[k]) for k in shared) / n
    hb = sum(hpd(b[k]) for k in shared) / n
    ka = sum(1 for k in shared if a[k].get("kill"))
    kb = sum(1 for k in shared if b[k].get("kill"))
    unsafe = [k for k in shared if b[k]["condition"] in ("hard_deck", "stall")
              and b[k]["tag"] == "L" and a[k]["condition"] != b[k]["condition"]]

    print()
    for name, table in (("scenario", by_scen), ("opponent", by_opp)):
        print(f"  by {name}: " + "  ".join(
            f"{k}={p:+d} ({h / n:+.1f}HP)" for k, (p, h) in sorted(table.items())))
    print("=" * 68)
    print(f"  points      : {pa} -> {pb}   ({pb - pa:+d})")
    print(f"  avg HP diff : {ha:+.2f} -> {hb:+.2f}   ({hb - ha:+.2f})")
    print(f"  kill wins   : {ka} -> {kb}   ({kb - ka:+d})")
    if unsafe:
        print(f"  NEW SELF-INFLICTED LOSSES: " + ", ".join(
            f"{b[k]['condition']} {' '.join(map(str, k))}" for k in unsafe))
    print("=" * 68)
    return 0


if __name__ == "__main__":
    sys.exit(main())
