"""Score candidate red stand-ins against REAL training-centre outcomes.

The real battery replays give, per cell, what the real antagonist did to a KNOWN tree of ours.
Re-running that same tree against a stand-in on the same seeds shows how faithful the stand-in is.
This runs every (candidate red x pair) and reports, per candidate:
  outcome agreement (W/D/L/X), mean |HP diff error|, mean |end time error| on kills,
and a per-cell table so disagreements are visible.

  python lab/calib_red.py --match red_prime \
      --pair my_agents/v5_cl200_sg.yaml=lab/results/real_apexv5_battery.json \
      --pair my_agents/v4c_flow.yaml=lab/results/real_apexv4c_battery.json \
      --red lab/reds/red_prime_like.yaml lab/reds/red_prime_like_v3.yaml

A pair is AGENT=REAL_JSON: the tree that was uploaded, and the parsed real result for it (arena schema).
Real rows are selected by --match on the opponent name; the candidate red replaces that opponent.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "lab"))

import arena  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--match", required=True, help="substring selecting real rows by opponent, e.g. red_prime")
    ap.add_argument("--pair", action="append", required=True, help="AGENT_YAML=REAL_JSON (repeatable)")
    ap.add_argument("--red", nargs="+", required=True, help="candidate stand-in YAMLs")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--cells", action="store_true", help="print the per-cell table")
    args = ap.parse_args()

    real, jobs = [], []
    for pair in args.pair:
        agent, _, real_json = pair.partition("=")
        rows = json.load(open(os.path.join(ROOT, real_json), encoding="utf-8"))["rows"]
        for r in rows:
            if args.match in r["opponent"]:
                real.append((agent, r))
    for red in args.red:
        for agent, r in real:
            jobs.append((agent, red, r["scenario"], r["seed"], "blue", None))

    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        sims = list(ex.map(arena._run, jobs))

    n = len(real)
    print(f"{len(real)} real rows x {len(args.red)} candidates\n")
    print(f"{'candidate':46} {'agree':>6} {'|dHP|':>7} {'|dt| kills':>11}  lab W/L")
    for k, red in enumerate(args.red):
        chunk = sims[k * n:(k + 1) * n]
        agree = sum(s["tag"] == r["tag"] for s, (_, r) in zip(chunk, real))
        dhp = sum(abs((s["hp_me"] - s["hp_opp"]) - (r["hp_me"] - r["hp_opp"]))
                  for s, (_, r) in zip(chunk, real)) / n
        kills = [(s, r) for s, (_, r) in zip(chunk, real) if r.get("kill") and s.get("kill")]
        dt = sum(abs(s["time_s"] - r["time_s"]) for s, r in kills) / max(len(kills), 1)
        wl = f"{sum(s['tag'] == 'W' for s in chunk)}W/{sum(s['tag'] != 'W' for s in chunk)}n"
        print(f"{red:46} {agree:>3}/{n:<2} {dhp:>7.1f} {dt:>11.1f}  {wl}")
        if args.cells:
            for s, (agent, r) in zip(chunk, real):
                mark = "  " if s["tag"] == r["tag"] else "XX"
                print(f"   {mark} {os.path.basename(agent)[:18]:18} {r['scenario']:13} {r['seed']:>10}  "
                      f"real {r['tag']} {r['hp_me'] - r['hp_opp']:+6.1f} {r['time_s']:6.1f}s   "
                      f"lab {s['tag']} {s['hp_me'] - s['hp_opp']:+6.1f} {s['time_s']:6.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
