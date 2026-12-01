"""SPD: neutral speed floor above the foe (lab/FINALS_PLAN.md 11-27 "SPD"; design).
  python lab/r2_tools/mk_spd.py [names]  -> my_agents/_sweep/finals/spd/*.yaml (validated)

Real 11-26 LOVEATTACK neutral 0-8 (4 unique games, scratchpad merge.py): from the 2nd merge on we enter every merge
3-5 kft ABOVE the foe and 50-90 kcas SLOWER (217-252 vs 283-317 kcas): it trades height for corner speed, we keep
pulling full g (press_always / one_circle_slow, g_full 20) high and slow, so it out-turns us into each merge
(ATA 15-25 deg better). SPD = blo_15 with ONE node added in neutral_mode, after gun_track / approach_lead5 /
overshoot_control and before one_circle_slow: slow AND foe well below AND not merged -> ACTION (sustained g, nose to
or below the foe = dive for speed). stall_guard (< 190 kcas), deck guards, gun_track and every other mode unchanged
(asserted: only top child 5 differs).
"""
import copy
import os
import sys

import yaml

SRC = "my_agents/_checkpoints/blo_15.yaml"
OUT = "my_agents/_sweep/finals/spd"


def gate(v, below):
    return [{"condition": {"name": "below_fighting_speed", "kcas": v}},
            {"condition": {"name": "foe_below", "min_ft": below}},
            {"inverter": {"condition": {"name": "merged", "range_ft": 3000}}}]


A = lambda **k: dict({"pursuit": "pure", "g_burst": 0.0, "aim_above_ft": 0}, **k)
CANDS = {  # name: (kcas floor, foe at least ft below, action)
    "spd_v260": (260, 1500, A()),
    "spd_v260d": (260, 1500, A(aim_above_ft=-1000)),
    "spd_v280": (280, 1500, A()),
    "spd_v260g5": (260, 1500, A(g_burst=0.5)),
}


def build(name, spec):
    v, below, act = spec
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    base = copy.deepcopy(t)
    top = t["selector"][5]["sequence"]
    assert top[0]["commit"]["name"] == "neutral_mode"
    sel = top[1]["selector"]
    i = next(k for k, c in enumerate(sel) if any(isinstance(x, dict) and x.get("action", {}).get("name") == "one_circle_slow"
                                                 for x in c.get("sequence", [])))
    sel.insert(i, {"sequence": gate(v, below) + [{"action": dict(act, name="spd_floor")}]})
    for k, (a, b) in enumerate(zip(t["selector"], base["selector"])):
        assert k == 5 or a == b, k
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as fo:
        fo.write(f"# {name}: blo_15 + neutral speed floor {spec} (lab/r2_tools/mk_spd.py)\n"
                 + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    return path


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n, s in CANDS.items():
        if not sys.argv[1:] or n in sys.argv[1:]:
            print(build(n, s))
