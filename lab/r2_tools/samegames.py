"""Game-for-game identity of two candidates in one results file (current environment only):

  python lab/r2_tools/samegames.py RESULTS.jsonl NEW_STEM REF_STEM [--scenario butterfly] [--battery NEW.json REF.json]

Every game NEW played must exist for REF and match it (tag, condition, HP of both sides, end time). Exit 0 only when
NEW has rows and all of them match. Used to prove a release file replays the tree that passed the gate (ApexV23 =
butterfly-gated bfc_oc_lo_hs: identical to ApexV20 outside butterfly, to bfc_oc_lo_hs inside).
"""
import argparse
import json
import sys

import freshrows
from envregr import key, outcome
from r3score import stem


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results", nargs="?")
    ap.add_argument("new", nargs="?")
    ap.add_argument("ref", nargs="?")
    ap.add_argument("--scenario", default=None)
    ap.add_argument("--battery", nargs=2)
    a = ap.parse_args()
    if a.battery:
        rows = [json.load(open(p, encoding="utf-8")) for p in a.battery]
        new, ref = [{key(r): r for r in (d if isinstance(d, list) else d["rows"])} for d in rows]
    else:
        rows, _, _ = freshrows.load([a.results], scenario=a.scenario)
        new = {key(r): r for r in rows if stem(r["cand"]) == a.new}
        ref = {key(r): r for r in rows if stem(r["cand"]) == a.ref}
    missing = [k for k in new if k not in ref]
    diff = [k for k in new if k in ref and outcome(new[k]) != outcome(ref[k])]
    print(f"new {len(new)}  ref {len(ref)}  compared {len(new) - len(missing)}  identical {len(new) - len(missing) - len(diff)}"
          f"  different {len(diff)}  missing in ref {len(missing)}")
    for k in diff[:20]:
        print("  DIFF", k, outcome(ref[k]), "->", outcome(new[k]))
    return 0 if new and not diff and not missing else 1


if __name__ == "__main__":
    sys.exit(main())
