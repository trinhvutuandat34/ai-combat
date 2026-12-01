"""Butterfly pass-1 aim fix (lab/FINALS_PLAN.md 11-22 "P1 AIM STUDY", user "P1 aim study").
  python lab/r2_tools/mk_p1a.py [NAME ...]  -> my_agents/_sweep/finals/p1a/NAME.yaml (validated with load_policy)

Study (lab only): node for node our butterfly opening equals a default-doctrine mirror; P1 is decided by the doctrine
slant (ours 4,000 / 4,500 ft). Its AB_entry threshold is 2 x slant_ft_hi = 9,000 ft (default 12,000), and the
butterfly turn-in opens to ~9-12 kft, so we run afterburner in the turn while default-doctrine foes decelerate ->
20-40 kt faster, wider turn, flight path 2+ deg off the LOS at the gun window. Real butterfly scrims: P1 won 2 / 12
(mean -3.9 HP), always 500-1,000 ft below the foe. Doctrine is global (b2b / head-on tuned), so the candidates
change only the butterfly turn-in (bfly_mode child bf_turnin, aim -1,500 ft under the foe): a level or climbing
turn-in trades the extra speed for height instead of adding dive speed. Mode latches hold 300 s from < 1 s, so
every other scenario is identical by construction.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from mk_ap import last_name, subtree

SRC = "my_agents/_sweep/finals/rc3/rc3_b2b9.yaml"  # adopted league pick 11-22
OUT = "my_agents/_sweep/finals/p1a"


def turnin_aim(ft):
    def f(t):
        n = 0
        for x in subtree(t, "bfly_mode"):
            if last_name(x) != "bf_turnin":
                continue
            a = x["sequence"][-1]["action"]
            assert a["aim_above_ft"] == -1500 and a["pursuit"] == "pure", a
            a["aim_above_ft"] = ft
            n += 1
        assert n == 1, n
    return f


def ho_p1(hca=120):
    """Pass-1 stable approach from HCA >= hca (ho_pure needs 150): stable_track (pointing, ~8 g when far off)
    replaces regulate (~5 g) in the 6,500-3,000 ft approach, = what the default doctrine's initial pull (7 g at
    4,000-6,000 ft) gives mirror foes. First 20 s only (pass 1); later passes unchanged."""
    def f(t):
        sel = subtree(t, "bfly_mode")
        i = [last_name(x) for x in sel].index("ho_pure")
        node = {"sequence": [{"inverter": {"condition": {"name": "elapsed", "min_s": 20.0}}},
                             {"condition": {"name": "is_head_on", "hca_deg": hca}},
                             {"condition": {"name": "merged", "range_ft": 6500}},
                             {"inverter": {"condition": {"name": "merged", "range_ft": 3000}}},
                             {"condition": {"name": "closing", "min_fps": 600}},
                             {"action": {"pursuit": "pure", "mode": "stable", "g_burst": 1.0, "aim_above_ft": 0,
                                         "name": "ho_p1"}}]}
        sel.insert(i, node)
    return f


VARIANTS = {
    "p1a_ti0": [turnin_aim(0)],
    "p1a_ti15": [turnin_aim(1500)],
    "p1a_hp120": [ho_p1(120)],
    # S1 (11-22 16:30): ti0 / ti15 lost P1 (B -5.8 / -30.8 HP) -> the dive under the foe is the strength; go deeper
    "p1a_tim30": [turnin_aim(-3000)],
}


def build(name):
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    for f in VARIANTS[name]:
        f(t)
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: rc3_b2b9 + butterfly turn-in aim change (lab/r2_tools/mk_p1a.py)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n in sys.argv[1:] or list(VARIANTS):
        build(n)
