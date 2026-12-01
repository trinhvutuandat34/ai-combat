"""extend seconds per game (rulebook 10.4 cap: 60 s cumulative per game, SDK v3.11.0): plays CAND vs each opponent x
seed x side with an ACMI and sums the frames whose logged pursuit is `extend` (same rule as scripts/analyze_wez.py).

  python lab/r2_tools/extuse.py OUT.jsonl --cand TREE --opps LIST --seeds SEEDS [--scenario back_to_back] [--workers 8]
"""
import argparse
import json
import os
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor, as_completed

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "lab"))


def _game(job):
    import contextlib
    import io
    import numpy as np
    import aircombat.engine.match as engine_match
    from aircombat.engine.factory import load_policy, make_pilot
    from aircombat.engine.scenarios import initial_conditions, wez_profile
    from aircombat.debrief.trace import parse_trace
    cand, opp, seed, side, scenario = job
    engine_match.auto_debrief = lambda *args, **kwargs: None
    ic = initial_conditions(scenario, seed=seed)
    blue, red = (cand, opp) if side == "blue" else (opp, cand)

    def mk(color, path, s):
        policy, doctrine = load_policy(path)
        return make_pilot(color, s, policy, doctrine)

    fd, acmi = tempfile.mkstemp(suffix=".acmi")
    os.close(fd)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            res = engine_match.Match(mk("Blue", blue, ic["blue"]), mk("Red", red, ic["red"]), duration_s=300.0,
                                     acmi_path=acmi, progress=False, wall_limit_s=1.0e6, log_hz=20.0,
                                     wez=wez_profile(scenario)).run()
            sides, _ = parse_trace(acmi)
    finally:
        os.remove(acmi)
    ext = {s.color.lower(): float(np.diff(s.t)[s.pursuit[:-1] == "extend"].sum()) for s in sides.values()}
    opp_side = "red" if side == "blue" else "blue"
    return dict(cand=cand, opponent=opp, seed=seed, side=side, scenario=scenario, winner=res.winner,
                condition=res.condition, time_s=res.time_s, ext_me=ext.get(side), ext_opp=ext.get(opp_side))


def read_list(path):
    return [ln.split("#", 1)[0].strip() for ln in open(path, encoding="utf-8") if ln.split("#", 1)[0].strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--cand", required=True)
    ap.add_argument("--opps", required=True)
    ap.add_argument("--seeds", required=True)
    ap.add_argument("--scenario", default="back_to_back")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    jobs = [(a.cand, o, int(s), side, a.scenario) for o in read_list(a.opps) for s in read_list(a.seeds)
            for side in ("blue", "red")]
    with ProcessPoolExecutor(max_workers=a.workers) as ex, open(a.out, "a", encoding="utf-8") as f:
        for fut in as_completed([ex.submit(_game, j) for j in jobs]):
            f.write(json.dumps(fut.result()) + "\n")
            f.flush()
    rows = [json.loads(ln) for ln in open(a.out, encoding="utf-8") if ln.strip()]
    me = sorted(r["ext_me"] for r in rows if r["cand"] == a.cand and r["ext_me"] is not None)
    if me:
        print(f"{a.cand}: {len(me)} games, extend s median {me[len(me) // 2]:.1f} max {me[-1]:.1f}, "
              f">= 60 s in {sum(x >= 60 for x in me)}")


if __name__ == "__main__":
    main()
