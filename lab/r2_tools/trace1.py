"""One lab game -> ACMI file (for acmi_parse.py traces).
  python lab/r2_tools/trace1.py BLUE.yaml RED.yaml SEED SCENARIO OUT.acmi
Run from the repo root with PYTHONPATH="lab;lab/r2_tools"."""
import contextlib, io, os, sys
sys.path[:0] = [os.getcwd()]
import aircombat.engine.match as M
from aircombat.engine.factory import load_policy, make_pilot
from aircombat.engine.scenarios import initial_conditions, wez_profile
M.auto_debrief = lambda *x, **k: None
blue, red, seed, scen, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5]
ic = initial_conditions(scen, seed=seed)
with contextlib.redirect_stdout(io.StringIO()):
    res = M.Match(make_pilot("Blue", ic["blue"], *load_policy(blue)), make_pilot("Red", ic["red"], *load_policy(red)),
                  duration_s=300.0, acmi_path=out, progress=False, wall_limit_s=1e6, log_hz=20.0,
                  wez=wez_profile(scen)).run()
print(res.condition, res.winner, round(res.time_s, 1), round(res.hp_blue, 1), round(res.hp_red, 1))
