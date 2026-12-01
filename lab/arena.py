"""Batch tournament runner - scores a tree over (opponent x scenario x seed) in parallel.

Why this exists rather than `run_match.py --roster`: roster mode scores a match by raw
HP comparison, which does not implement rulebook 5/8. Specifically it misses
  * `no_contact` = DOUBLE LOSS (both sides 0 points), not a draw,
  * judgement losses (hard_deck / stall / disqualified) record the loser's HP as 0,
and it runs a single scenario per invocation. Ranking here follows rulebook 8:
points (W3/D1/L0) -> average HP differential -> kill wins.

Usage:
  python lab/arena.py --agent my_agents/apex_v1.yaml --ladder screen
  python lab/arena.py --agent my_agents/apex_v1.yaml --ladder full --tag apex_v1
  python lab/arena.py --agent A.yaml --ladder screen --acmi      # keep replays
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

SCENARIOS = ("headon", "perch_offense", "perch_defense", "neutral")

# The shipped examples serve as the sparring ladder. There are five, which mirrors the
# real training battery's shape (5 antagonists x 4 scenarios x 2 seeds = 40 matches).
FULL_OPPONENTS = (
    "examples/red_basic.yaml",
    "examples/energy_fighter.yaml",
    "examples/textbook_headon.yaml",
    "examples/doctrine_regulator.yaml",
    "examples/starter.yaml",
)
# Screening ladder: one seed, two opponents -> 8 matches. Cheap enough to iterate on.
# For A/B work the seed is fixed, so initial-condition luck is identical between the
# two runs and cancels out in the paired comparison.
SCREEN_OPPONENTS = ("examples/red_basic.yaml", "examples/energy_fighter.yaml")

# Rulebook 5: these are judgement losses; the loser's HP is recorded as 0 so that a
# violation can never score better than a draw.
JUDGEMENT = ("hard_deck", "stall", "disqualified")


def score(condition, winner, hp_blue, hp_red, my_side):
    """-> (tag, points, hp_me, hp_opp). Implements rulebook 5 and 8."""
    if condition in JUDGEMENT:
        if winner == "blue":
            hp_red = 0.0
        elif winner == "red":
            hp_blue = 0.0
    hp_me, hp_opp = (hp_blue, hp_red) if my_side == "blue" else (hp_red, hp_blue)
    if condition == "no_contact":        # rulebook 5 #6 - both sides lose, 0 points
        return "X", 0, hp_me, hp_opp
    if winner == "draw":
        return "D", 1, hp_me, hp_opp
    if winner == my_side:
        return "W", 3, hp_me, hp_opp
    return "L", 0, hp_me, hp_opp


def _run(job):
    agent, opponent, scenario, seed, my_side, acmi_dir = job
    # JSBSim writes its banner straight to fd 1, so redirect at the OS level to keep the
    # parent's table readable. Results return over the pool's pickle channel, not stdout.
    devnull = os.open(os.devnull, os.O_WRONLY)
    saved = os.dup(1)
    os.dup2(devnull, 1)
    try:
        sys.path.insert(0, ROOT)
        from aircombat.engine.factory import load_policy, make_pilot
        from aircombat.engine.match import Match
        from aircombat.engine.scenarios import initial_conditions, wez_profile

        ic = initial_conditions(scenario, seed=seed)
        blue_yaml, red_yaml = ((agent, opponent) if my_side == "blue"
                               else (opponent, agent))

        def mk(color, path, side):
            policy, doctrine = load_policy(os.path.join(ROOT, path))
            return make_pilot(color, side, policy, doctrine)

        acmi = None
        if acmi_dir:
            stem = os.path.splitext(os.path.basename(opponent))[0]
            acmi = os.path.join(acmi_dir, f"{stem}_{scenario}_s{seed}_{my_side}.acmi")

        t0 = time.time()
        with contextlib.redirect_stdout(io.StringIO()):
            match = Match(mk("Blue", blue_yaml, ic["blue"]),
                          mk("Red", red_yaml, ic["red"]),
                          duration_s=300.0, acmi_path=acmi, progress=False,
                          # Default is 120s. One 300s match takes ~91s solo and much
                          # longer under parallel load - the default guard would fire
                          # and silently score the match a draw.
                          wall_limit_s=1.0e6, wez=wez_profile(scenario))
            res = match.run()
        wall = time.time() - t0
    except Exception as exc:              # a tree that throws is a real result: DQ
        return dict(opponent=opponent, scenario=scenario, seed=seed, side=my_side,
                    tag="L", points=0, hp_me=0.0, hp_opp=100.0, condition="error",
                    error=f"{type(exc).__name__}: {exc}", wall=0.0, time_s=0.0,
                    wez_me=0.0, wez_opp=0.0, ata_me=180.0, ata_opp=180.0, kill=False)
    finally:
        os.dup2(saved, 1)
        os.close(saved)
        os.close(devnull)

    tag, pts, hp_me, hp_opp = score(res.condition, res.winner,
                                    res.hp_blue, res.hp_red, my_side)
    opp_side = "red" if my_side == "blue" else "blue"
    wez = res.wez_time or {}
    ata = res.ata_mean or {}
    return dict(opponent=opponent, scenario=scenario, seed=seed, side=my_side,
                tag=tag, points=pts, hp_me=hp_me, hp_opp=hp_opp,
                condition=res.condition, time_s=res.time_s, wall=wall,
                wez_me=wez.get(my_side, 0.0), wez_opp=wez.get(opp_side, 0.0),
                ata_me=ata.get(my_side, 0.0), ata_opp=ata.get(opp_side, 0.0),
                kill=(res.condition == "health_zero" and res.winner == my_side))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--agent", required=True)
    ap.add_argument("--ladder", choices=("screen", "full"), default="screen")
    ap.add_argument("--seeds", type=int, nargs="*", default=None)
    ap.add_argument("--opponents", nargs="*", default=None)
    ap.add_argument("--scenarios", nargs="*", default=list(SCENARIOS))
    ap.add_argument("--mirror", action="store_true",
                    help="also run each pairing with sides swapped (the league does "
                         "this; doubles cost, cancels seed luck)")
    ap.add_argument("--workers", type=int, default=4,
                    help="4 physical cores on this box; more does not help")
    ap.add_argument("--acmi", action="store_true", help="keep replays for diagnosis")
    ap.add_argument("--tag", default=None)
    ap.add_argument("--cells", default=None,
                    help="file of 'opponent scenario seed' lines (e.g. lab/battery_v321.txt)"
                         " - runs exactly those cells instead of the opponent x scenario"
                         " x seed product; --opponents/--scenarios/--seeds are ignored")
    args = ap.parse_args()

    opponents = args.opponents or (FULL_OPPONENTS if args.ladder == "full"
                                   else SCREEN_OPPONENTS)
    seeds = args.seeds if args.seeds is not None else (
        [1, 2] if args.ladder == "full" else [1])
    tag = args.tag or os.path.splitext(os.path.basename(args.agent))[0]
    acmi_dir = None
    if args.acmi:
        acmi_dir = os.path.join(ROOT, "lab", "results", f"{tag}_acmi")
        os.makedirs(acmi_dir, exist_ok=True)

    sides = ["blue", "red"] if args.mirror else ["blue"]
    if args.cells:
        # The real battery's seeds are per cell, derived from (battery seed, scenario,
        # antagonist) - rulebook 7.1 - so they cannot be expressed as a product.
        cells = []
        with open(os.path.join(ROOT, args.cells)) as f:
            for line in f:
                fields = line.split("#", 1)[0].split()
                if fields:
                    cells.append((fields[0], fields[1], int(fields[2])))
        jobs = [(args.agent, o, sc, sd, side, acmi_dir)
                for o, sc, sd in cells for side in sides]
        opponents = sorted({c[0] for c in cells})
        seeds = sorted({c[2] for c in cells})
    else:
        jobs = [(args.agent, o, sc, sd, side, acmi_dir)
                for o in opponents for sc in args.scenarios
                for sd in seeds for side in sides]
    # A missing YAML would otherwise score every game as an error-loss (a tree that throws is a DQ, _run).
    missing = [p for p in [args.agent, *opponents] if not os.path.isfile(os.path.join(ROOT, p))]
    if missing:
        ap.error("missing agent/opponent file(s): " + ", ".join(missing)
                 + " (git-ignored candidates: python lab/r2_tools/mk_r4.py --all)")

    print(f"agent    : {args.agent}")
    print(f"ladder   : {args.cells or args.ladder}  {len(jobs)} matches, "
          f"{args.workers} workers")
    print(f"opponents: {', '.join(os.path.basename(o) for o in opponents)}")
    print(f"seeds    : {seeds}{'  (mirrored)' if args.mirror else ''}")
    print()

    t0 = time.time()
    rows = []
    hdr = (f"{'opponent':<20}{'scenario':<15}{'sd':>3}{'res':>5}"
           f"{'HPd':>8}{'aim s':>7}{'ATA':>6}  condition")
    print(hdr)
    print("-" * (len(hdr) + 4))
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for r in ex.map(_run, jobs):
            rows.append(r)
            name = os.path.splitext(os.path.basename(r["opponent"]))[0]
            print(f"{name:<20}{r['scenario']:<15}{r['seed']:>3}{r['tag']:>5}"
                  f"{r['hp_me'] - r['hp_opp']:>8.1f}"
                  f"{r['wez_me']:>7.1f}{r['ata_me']:>6.0f}  {r['condition']}"
                  + (f"  [{r['error']}]" if r.get("error") else ""), flush=True)

    n = len(rows)
    pts = sum(r["points"] for r in rows)
    hpd = sum(r["hp_me"] - r["hp_opp"] for r in rows) / n
    kills = sum(1 for r in rows if r.get("kill"))
    counts = {t: sum(1 for r in rows if r["tag"] == t) for t in "WDLX"}
    aim_me = sum(r["wez_me"] for r in rows)
    aim_opp = sum(r["wez_opp"] for r in rows)

    print()
    print("=" * 68)
    print(f"  points        : {pts} of {3 * n}   "
          f"({counts['W']}W {counts['D']}D {counts['L']}L {counts['X']}XX)")
    print(f"  avg HP diff   : {hpd:+.2f}         <- rulebook 8 tiebreak #2")
    print(f"  kill wins     : {kills}            <- rulebook 8 tiebreak #3")
    print(f"  aim time      : {aim_me:.1f}s vs opponent {aim_opp:.1f}s")
    print(f"  mean ATA      : {sum(r['ata_me'] for r in rows) / n:.1f} deg")
    print(f"  XX            : no_contact double loss (0 points, worse than a draw)")
    print(f"  wall clock    : {time.time() - t0:.0f}s")
    print("=" * 68)

    out = os.path.join(ROOT, "lab", "results", f"{tag}.json")
    json.dump(dict(agent=args.agent, ladder=args.ladder, opponents=list(opponents),
                   seeds=seeds, mirror=args.mirror, points=pts, max_points=3 * n,
                   avg_hp_diff=hpd, kills=kills, counts=counts,
                   aim_me=aim_me, aim_opp=aim_opp, rows=rows),
              open(out, "w"), indent=1)
    print(f"  saved -> {os.path.relpath(out, ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
