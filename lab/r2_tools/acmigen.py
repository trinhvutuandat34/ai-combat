"""Record lab games WITH ACMI and extract passfeat features (calibration of lab families against real replays).

  python lab/r2_tools/acmigen.py OUT.jsonl --cand TREE --opps LIST --seeds SEEDS [--scenario butterfly] [--workers 8]

Plays cand vs every opponent on every seed, sides alternating by seed index (league.py convention), writes the ACMI to
a temp dir, runs passfeat.feats on it, appends one JSON row per game (plus opponent / group / side) and deletes the ACMI.
"""
import argparse
import contextlib
import io
import json
import os
import sys
import tempfile
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [ROOT, HERE]


def job(args):
    cand, opp, grp, seed, side, scenario, tmp = args
    import aircombat.engine.match as M
    from aircombat.engine.factory import load_policy, make_pilot
    from aircombat.engine.scenarios import initial_conditions, wez_profile
    import passfeat
    M.auto_debrief = lambda *a, **k: None
    ic = initial_conditions(scenario, seed=seed)
    blue, red = (cand, opp) if side == "blue" else (opp, cand)
    acmi = os.path.join(tmp, f"{os.getpid()}_{seed}_{side}_{os.path.basename(opp)}.acmi")
    with contextlib.redirect_stdout(io.StringIO()):
        M.Match(make_pilot("Blue", ic["blue"], *load_policy(os.path.join(ROOT, blue))),
                make_pilot("Red", ic["red"], *load_policy(os.path.join(ROOT, red))),
                duration_s=300.0, acmi_path=acmi, progress=False, wall_limit_s=1e6, log_hz=20.0,
                wez=wez_profile(scenario), acmi_comments=f"scenario={scenario};seed={seed}").run()
    # passfeat takes OUR jet = CallSign BlackMamba, else Blue -> name our colour explicitly via a call-sign patch
    import acmi_parse
    orig = acmi_parse.own_color
    acmi_parse.own_color = lambda path, callsign="BlackMamba": "Blue" if side == "blue" else "Red"
    try:
        f = passfeat.feats(acmi)
    finally:
        acmi_parse.own_color = orig
        os.remove(acmi)
    f.update(opponent=opp, group=grp, side=side, cand=cand)
    return f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--cand", required=True)
    ap.add_argument("--opps", required=True)
    ap.add_argument("--seeds", required=True)
    ap.add_argument("--scenario", default="butterfly")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    opps = []
    for line in open(a.opps, encoding="utf-8"):
        body, _, lab = line.partition("#")
        if body.strip():
            opps.append((body.strip(), (lab.strip() or "?").split()[0]))
    seeds = [int(l.split()[0]) for l in open(a.seeds, encoding="utf-8") if l[:1].isdigit()]
    tmp = tempfile.mkdtemp(prefix="acmigen_")
    jobs = [(a.cand, o, g, s, "blue" if i % 2 == 0 else "red", a.scenario, tmp) for i, s in enumerate(seeds) for o, g in opps]
    with Pool(a.workers) as pool, open(a.out, "w", encoding="utf-8") as f:
        for n, row in enumerate(pool.imap_unordered(job, jobs), 1):
            f.write(json.dumps(row) + "\n")
            f.flush()
            if n % 50 == 0:
                print(f"{n}/{len(jobs)}", flush=True)
    print(f"{len(jobs)} games -> {a.out}")


if __name__ == "__main__":
    main()
