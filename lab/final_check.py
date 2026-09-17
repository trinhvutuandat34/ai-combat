"""Pre-submission gate: is this tree actually good, or just tuned to one ladder?

A single ladder score does not answer that. Four ways a tree can look good locally and
disappoint on the training centre, each with a check here:

  1. OVERFIT TO THE STAND-INS. lab/reds are hand-built approximations. A tree tuned
     against them may not generalise -> also score the shipped examples, a completely
     different opponent set.
  2. OVERFIT TO THE SEEDS. Everything so far used seeds 1 and 2. The real battery
     derives its seeds from (battery seed, scenario, antagonist) -> re-score on unseen
     seeds and check the result holds.
  3. SCENARIO SPECIALISATION. Rulebook 3: the league scores all four phases and a tree
     that only does one well will not rank -> require every scenario to be positive.
  4. SELF-INFLICTED LOSSES. hard_deck and stall are instant losses recorded as 0 HP.
     Any of them is a defect, not variance.

Usage:
  python lab/final_check.py --agent my_agents/apex_v1.yaml
  python lab/final_check.py --agent X.yaml --seeds 1 2 --alt-seeds 7 11
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ARENA = os.path.join(ROOT, "lab", "arena.py")
REDS = [f"lab/reds/red_{n}_like.yaml"
        for n in ("prime", "adaptive", "phangman", "extender", "reactive")]
EXAMPLES = ["examples/red_basic.yaml", "examples/energy_fighter.yaml",
            "examples/textbook_headon.yaml", "examples/doctrine_regulator.yaml",
            "examples/starter.yaml"]


def run(agent, opponents, seeds, tag):
    out = os.path.join(ROOT, "lab", "results", f"{tag}.json")
    cmd = [sys.executable, ARENA, "--agent", agent, "--ladder", "full",
           "--opponents", *opponents, "--seeds", *[str(s) for s in seeds],
           "--tag", tag]
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    subprocess.run(cmd, cwd=ROOT, env=env, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL, check=False)
    return json.load(open(out)) if os.path.exists(out) else None


def summarise(d):
    rows = d["rows"]
    by_scen = collections.defaultdict(int)
    for r in rows:
        by_scen[r["scenario"]] += r["points"]
    unsafe = [r for r in rows if r["condition"] in ("hard_deck", "stall")
              and r["tag"] == "L"]
    return by_scen, unsafe


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--agent", required=True)
    ap.add_argument("--seeds", type=int, nargs="*", default=[1, 2])
    ap.add_argument("--alt-seeds", type=int, nargs="*", default=[7, 11])
    args = ap.parse_args()
    stem = os.path.splitext(os.path.basename(args.agent))[0]

    print(f"agent: {args.agent}")
    print("running three ladders (120 matches) - this takes a while\n")
    legs = [
        ("reds       (primary)", REDS, args.seeds, f"chk_{stem}_reds"),
        ("examples   (generalisation)", EXAMPLES, args.seeds, f"chk_{stem}_ex"),
        ("reds/unseen seeds (robustness)", REDS, args.alt_seeds, f"chk_{stem}_alt"),
    ]
    results = {}
    for label, opps, seeds, tag in legs:
        d = run(args.agent, opps, seeds, tag)
        results[label] = d
        if d is None:
            print(f"  {label:<32} FAILED TO RUN")
            continue
        c = d["counts"]
        print(f"  {label:<32}{d['points']:>4}/{d['max_points']}  "
              f"{c['W']:>2}W {c['L']:>2}L {c['X']:>2}XX  "
              f"HP {d['avg_hp_diff']:+6.2f}  kills {d['kills']:>2}", flush=True)

    print("\n" + "=" * 68)
    print("  VERDICT")
    print("=" * 68)
    ok = True
    primary = results.get("reds       (primary)")
    general = results.get("examples   (generalisation)")
    robust = results.get("reds/unseen seeds (robustness)")

    if primary and general:
        # generalisation: a tree tuned to the stand-ins should not collapse elsewhere
        gap = general["points"] - primary["points"]
        verdict = "OK" if gap > -12 else "OVERFIT RISK"
        if gap <= -12:
            ok = False
        print(f"  generalisation   examples {general['points']} vs reds "
              f"{primary['points']}  ({gap:+d})   {verdict}")
    if primary and robust:
        gap = robust["points"] - primary["points"]
        verdict = "OK" if abs(gap) <= 12 else "SEED-SENSITIVE"
        if abs(gap) > 12:
            ok = False
        print(f"  seed robustness  unseen {robust['points']} vs tuned "
              f"{primary['points']}  ({gap:+d})   {verdict}")
    for label, d in results.items():
        if not d:
            continue
        by_scen, unsafe = summarise(d)
        weak = [s for s, p in by_scen.items() if p == 0]
        if weak:
            ok = False
            print(f"  DEAD SCENARIO    {label}: {', '.join(weak)} scored 0")
        if unsafe:
            ok = False
            for r in unsafe:
                print(f"  SELF-INFLICTED   {label}: {r['condition']} vs "
                      f"{os.path.basename(r['opponent'])} {r['scenario']} s{r['seed']}")
    if primary:
        by_scen, _ = summarise(primary)
        print("  scenario split   " + "  ".join(
            f"{s}={p}" for s, p in sorted(by_scen.items(), key=lambda x: -x[1])))
    print("=" * 68)
    print("  " + ("PASS - no structural red flags" if ok
                  else "REVIEW - see flags above"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
