"""Verify the hand-authored sparring reds behave like the battery antagonists they stand in for.

A stand-in that merely parses is worthless - a result measured against it only means
something if it actually fights like the original. This runs each stand-in and compares
its measured branch occupancy and per-branch geometry against the profile measured from
the real battery replays, printed side by side.

Caveat baked into the comparison: branch occupancy depends on who you are fighting. The
reference profiles were measured against the previous agent (BlackMamba), which no longer
exists here, so exact percentages will not reproduce. What should reproduce is the
SIGNATURE: which branch dominates, what pursuit geometry and burst it commands, and the
rough geometry band it fires in. Judge on that, not on matching numbers to the point.

Usage:
  python lab/verify_reds.py                       # all five, vs my_agents/apex_v1.yaml
  python lab/verify_reds.py --blue examples/red_basic.yaml --workers 2
"""
from __future__ import annotations

import argparse
import collections
import contextlib
import io
import os
import sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

# Manually measured from the participant's v3.2.1 battery replays (39 unique ACMIs;
# one reactive/neutral replay was not supplied).  These are behavioural signatures,
# not trajectory fits: use them to judge the hand-authored stand-ins qualitatively.
# name -> (share%, pursuit, burst, mean range ft, mean ATA, mean AA)
REFERENCE = {
    "red_prime_like.yaml": ("red_prime", {
        "extreme_pursuit":   (50, "lead", 0.70, 7763, 50, 106),
        "energy_regain":     (45, "lead", 0.00, 5255, 84, 116),
        "headon_deathmatch": (4,  "pure", 1.00, 2874, 62, 124),
        "guns_lethal":       (1,  "pure", 0.90, 2260, 10, 131),
    }),
    "red_adaptive_like.yaml": ("red_adaptive", {
        "pursue":     (42, "pure", 0.00, 5025,  75,  84),
        "break":      (30, "lag",  0.80, 7547,  62, 157),
        "high_yoyo":  (14, "lead", 0.80, 5078,  77,  99),
        "lead":       (9,  "lead", 0.00, 3493,  75,  49),
        "lag":        (3,  "lag",  0.00, 5816,  65,  49),
        "one_circle": (1,  "lead", 0.80, 1239, 105,  80),
        "gun_track":  (0,  "pure", 0.00, 2250,   9, 154),
    }),
    "red_phangman_like.yaml": ("red_phangman", {
        "pure_default":     (34, "pure", 0.00, 7815,  41, 118),
        "cz_regain_nose":   (34, "lead", 0.80, 5462,  95, 112),
        "cz_hold":          (23, "lag",  0.00, 5690,  85,  56),
        "break_defense":    (6,  "lag",  0.80, 3102,  90, 161),
        "as_gun_snap":      (2,  "lead", 0.80, 1833,  45, 141),
        "cs_precision_shot":(1,  "pure", 0.00, 1922,   8, 158),
    }),
    "red_extender_like.yaml": ("red_extender", {
        "break":  (52, "lag",  0.80, 7294,  63, 158),
        "level":  (30, "pure", 0.00, 4002,  97,  78),
        "extend": (18, "lag",  0.00, 7973, 104,  95),
    }),
    "red_reactive_like.yaml": ("red_reactive", {
        "pursue": (66, "pure", 0.00, 5106, 79,  82),
        "break":  (33, "lag",  0.80, 7372,  57, 151),
    }),
}

SCENARIOS = ("headon", "neutral")
OUT_DIR = os.path.join(ROOT, "lab", "results", "verify_reds_acmi")


def _run(job):
    red, blue, scenario, seed = job
    devnull = os.open(os.devnull, os.O_WRONLY)
    saved = os.dup(1)
    os.dup2(devnull, 1)
    try:
        sys.path.insert(0, ROOT)
        from aircombat.engine.factory import load_policy, make_pilot
        from aircombat.engine.match import Match
        from aircombat.engine.scenarios import initial_conditions, wez_profile

        ic = initial_conditions(scenario, seed=seed)

        def mk(color, path, side):
            policy, doctrine = load_policy(os.path.join(ROOT, path))
            return make_pilot(color, side, policy, doctrine)

        acmi = os.path.join(OUT_DIR,
                            f"{os.path.splitext(os.path.basename(red))[0]}_{scenario}.acmi")
        with contextlib.redirect_stdout(io.StringIO()):
            m = Match(mk("Blue", blue, ic["blue"]), mk("Red", red, ic["red"]),
                      duration_s=300.0, acmi_path=acmi, progress=False,
                      wall_limit_s=1.0e6, wez=wez_profile(scenario))
            res = m.run()
        wez = res.wez_time or {}
        return dict(red=red, scenario=scenario, acmi=acmi, condition=res.condition,
                    winner=res.winner, hp_red=res.hp_red, hp_blue=res.hp_blue,
                    wez_red=wez.get("red", 0.0), wez_blue=wez.get("blue", 0.0))
    except Exception as exc:
        return dict(red=red, scenario=scenario, acmi=None,
                    error=f"{type(exc).__name__}: {exc}")
    finally:
        os.dup2(saved, 1)
        os.close(saved)
        os.close(devnull)


def profile(paths):
    """Branch occupancy + per-branch geometry for the RED side, pooled over replays."""
    import numpy as np
    from aircombat.debrief.trace import parse_trace
    acc = collections.defaultdict(lambda: collections.Counter())
    for p in paths:
        sides, _ = parse_trace(p)
        s = sides["red"]
        t = np.asarray(s.t, dtype=float)
        dt = np.diff(t, prepend=t[0])
        dt[(dt <= 0) | (dt > 1.0)] = 0.0
        nod = np.asarray(s.node, dtype=object)
        pur = np.asarray(s.pursuit, dtype=object)
        ata, aa, rng = (np.asarray(getattr(s, k), dtype=float)
                        for k in ("ata", "aa", "dist"))
        for i in np.flatnonzero(dt):
            a = acc[str(nod[i])]
            a["s"] += dt[i]
            a["ata"] += ata[i] * dt[i]
            a["aa"] += aa[i] * dt[i]
            a["rng"] += rng[i] * dt[i]
            a["pur_" + str(pur[i])] += dt[i]
    return acc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--blue", default="my_agents/apex_v1.yaml")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--reds", nargs="*", default=list(REFERENCE))
    args = ap.parse_args()

    os.makedirs(OUT_DIR, exist_ok=True)
    jobs = [(os.path.join("lab", "reds", r), args.blue, sc, args.seed)
            for r in args.reds for sc in SCENARIOS]
    print(f"reference blue : {args.blue}")
    print(f"matches        : {len(jobs)} ({args.workers} workers)\n")

    results = collections.defaultdict(list)
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for r in ex.map(_run, jobs):
            if r.get("error"):
                print(f"  [FAIL] {r['red']} {r['scenario']}: {r['error']}", flush=True)
                continue
            results[os.path.basename(r["red"])].append(r)
            print(f"  ran {os.path.basename(r['red']):<26}{r['scenario']:<10}"
                  f"{r['condition']:<13} HP {r['hp_red']:.0f}/{r['hp_blue']:.0f}  "
                  f"aim red {r['wez_red']:.1f}s blue {r['wez_blue']:.1f}s", flush=True)

    for fname, rows in results.items():
        orig, ref = REFERENCE[fname]
        acc = profile([r["acmi"] for r in rows])
        total = sum(v["s"] for v in acc.values()) or 1.0
        print(f"\n{'=' * 78}")
        print(f"  {fname}   vs   measured profile of {orig}")
        print(f"{'=' * 78}")
        print(f"  {'branch':<20}{'share':>12}{'pursuit':>16}{'range ft':>16}{'ATA':>12}")
        print(f"  {'':<20}{'mine  orig':>12}{'mine   orig':>16}"
              f"{'mine   orig':>16}{'mine orig':>12}")
        seen = set()
        for nm, v in sorted(acc.items(), key=lambda x: -x[1]["s"]):
            w = v["s"]
            share = 100 * w / total
            mypur = max((k[4:] for k in v if k.startswith("pur_")),
                        key=lambda p: v["pur_" + p], default="?")
            if nm in ref:
                seen.add(nm)
                rs, rp, _rb, rr, ra, _raa = ref[nm]
                flag = "  <-- pursuit MISMATCH" if mypur != rp else ""
                print(f"  {nm:<20}{share:>6.0f}%{rs:>6}%{mypur:>9}{rp:>7}"
                      f"{v['rng'] / w:>9.0f}{rr:>7}{v['ata'] / w:>7.0f}{ra:>5}{flag}")
            else:
                print(f"  {nm:<20}{share:>6.0f}%{'  --':>6}{mypur:>9}{'--':>7}"
                      f"{v['rng'] / w:>9.0f}{'--':>7}{v['ata'] / w:>7.0f}{'--':>5}"
                      f"  <-- not in original")
        missing = [n for n in ref if n not in seen]
        if missing:
            print(f"  never fired: {', '.join(missing)}")
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
