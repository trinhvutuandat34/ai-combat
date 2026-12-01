"""Neutral-latch identity check (lab/FINALS_PLAN.md 11-17, chain244): c56_v15nl must reproduce its reference agent game
for game - V15n in neutral_duel, c54_sk35rgh in butterfly / perch_offense / back_to_back.
  python lab/r2_tools/nlident.py      exit 0 = every scenario identical on the same, non-empty set of games"""
import sys

import freshrows

CAND = "c56_v15nl"
FILES = {"lab/results/nlid_neutral.jsonl": "v15n", "lab/results/nlid_bfly.jsonl": "c54_sk35rgh",
         "lab/results/nlid_perch.jsonl": "c54_sk35rgh", "lab/results/nlid_b2b.jsonl": "c54_sk35rgh"}
FIELDS = ("tag", "condition", "time_s", "hp_me", "hp_opp")
nm = lambda r: r["cand"].replace(chr(92), "/").split("/")[-1][:-5]
key = lambda r: (r["opponent"].replace(chr(92), "/"), r["seed"], r["side"])


def check(path, ref):
    rows, stale, _ = freshrows.load([path])
    D = {}
    for r in rows:
        D.setdefault(nm(r), {})[key(r)] = r
    a, b = D.get(CAND, {}), D.get(ref, {})
    if not a or a.keys() != b.keys():
        return f"{path}: game sets differ or empty (cand {len(a)}, ref {len(b)}, stale {stale})"
    diff = [k for k in a if any(a[k][f] != b[k][f] for f in FIELDS)]
    return f"{path}: {len(diff)} of {len(a)} games differ from {ref}, e.g. {diff[:3]}" if diff else None


def main():
    bad = 0
    for path, ref in FILES.items():
        err = check(path, ref)
        print("FAIL" if err else "OK  ", err or f"{path}: identical to {ref}")
        bad += bool(err)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
