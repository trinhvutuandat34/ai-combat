"""Does a tree edit reach the engine? (lab/FINALS_PLAN.md 11-25 AUDIT)
  python lab/r2_tools/firecheck.py BASE.yaml CAND.yaml CELLS.txt [WORKERS=3] [DUR=120]
Plays BASE and CAND on the same cells (ACMI, 20 Hz) and reports per cell the first tick where our flight differs
(node name, altitude > 1 ft or speed > 0.5 kt), the node each tree flew there, and how many ticks CAND spent in action
names that do not exist in BASE. Summary: share of cells that diverge at all, median first divergence, share of cells
where a new node fired. An edit with 0 % divergence never reached the engine on these cells.
Needs PYTHONPATH=D:/ai-combat-sdk2 (imports the lab)."""
import contextlib
import io
import multiprocessing as mp
import os
import re
import statistics
import sys
import tempfile

ROOT = "D:/ai-combat-sdk2"
sys.path[:0] = [ROOT, ROOT + "/lab"]


def run(a):
    tree, opp, seed, side, scen, dur = a
    import aircombat.engine.match as M
    import league_scan as ls
    from aircombat.engine.factory import load_policy, make_pilot
    from aircombat.engine.scenarios import initial_conditions, wez_profile
    M.auto_debrief = lambda *x, **k: None
    ic = initial_conditions(scen, seed=int(seed))
    blue, red = (tree, opp) if side == "blue" else (opp, tree)

    def mk(color, path, s):
        p, d = load_policy(path)
        return make_pilot(color, s, p, d)
    fd, acmi = tempfile.mkstemp(suffix=".acmi")
    os.close(fd)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            M.Match(mk("Blue", blue, ic["blue"]), mk("Red", red, ic["red"]), duration_s=dur, acmi_path=acmi,
                    progress=False, wall_limit_s=1e6, log_hz=20.0, wez=wez_profile(scen)).run()
        d = ls.read(acmi, me_color="Blue" if side == "blue" else "Red", dt=0.05)
    finally:
        os.remove(acmi)
    return [(t, str(m["node"]), m["z"], m["kcas"]) for t, m in zip(d["t"], d["me"])]


def names(path):
    return set(re.findall(r"^\s*name:\s*(\S+)", open(path, encoding="utf-8").read(), re.M))


if __name__ == "__main__":
    base, cand, cf = sys.argv[1:4]
    wk = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    dur = float(sys.argv[5]) if len(sys.argv) > 5 else 120.0
    cells = [ln.split("#")[0].split() for ln in open(cf, encoding="utf-8")]
    cells = [c for c in cells if len(c) == 4]
    new = names(cand) - names(base)
    jobs = [(t, o, s, sd, sc, dur) for o, s, sd, sc in cells for t in (base, cand)]
    with mp.Pool(wk) as pool:
        res = pool.map(run, jobs)
    div, fired = [], 0
    for k, (o, s, sd, sc) in enumerate(cells):
        b, c = res[2 * k], res[2 * k + 1]
        first = next((i for i, (x, y) in enumerate(zip(b, c))
                      if x[1] != y[1] or abs(x[2] - y[2]) > 1 or abs(x[3] - y[3]) > 0.5), None)
        nt = sum(1 for y in c if y[1] in new)
        fired += nt > 0
        if first is not None:
            div.append(b[first][0])
        print(f"{os.path.basename(o)} {s} {sd} {sc}: " + (f"diverge {b[first][0]:.2f} s base {b[first][1]} cand {c[first][1]}"
              if first is not None else "IDENTICAL") + (f"  new-node ticks {nt}" if new else ""))
    n = len(cells)
    print(f"SUMMARY {os.path.basename(cand)}: diverged {len(div)}/{n}"
          + (f", median first divergence {statistics.median(div):.1f} s" if div else "")
          + (f", new nodes {sorted(new)} fired in {fired}/{n}" if new else ", no new node names (parameter edit)"))
