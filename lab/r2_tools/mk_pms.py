"""PMS: b2b slow-cell post-pass-1 turn-around nose-LOW (lab/FINALS_PLAN.md 11-27 "PMS").
  python lab/r2_tools/mk_pms.py  -> my_agents/_sweep/finals/pms/*.yaml

Evidence: real slow-cell b2b losses (scratchpad s1126/bbp2.txt) and lab blo_15 losses vs hh4 (s1127/lab/): after the
pass-1 merge the foe is behind-below; press_always (pure, aim 0) pulls over the TOP (+2-4 kft, 370 -> 210-275 kcas)
while the foe splits low (4-8 kft below, 320-390 kcas); its nose comes around first and pass 2 opens at our ATA 13-22
vs its 6-10 (lab: we lose with 23 HP left vs the foe's 2-5). With the foe near dead astern the turn plane is set by
which side the aim point sits (R4 cycle 33): aim below the foe = split-S. R4 c0 turn_down data: the post-merge
nose-low turn wins when we leave the pass SLOWER than the foe (slow cells do). PMS = blo_15 + ONE node in b2b cell
subtree(s) right before overshoot_control (head-on / gun / defensive nodes keep priority): elapsed >= 12 AND NOT
elapsed >= 40 AND nose_far N AND foe_below 300 AND NOT low_altitude F -> pure, g_burst 1, g_full 20, aim_above -A.
"""
import copy
import os
import sys

import yaml

SRC = "my_agents/_checkpoints/blo_15.yaml"
OUT = "my_agents/_sweep/finals/pms"


def node(a, n, floor, gate="below"):
    return {"sequence": [{"condition": {"name": "elapsed", "min_s": 12.0}},
                         {"inverter": {"condition": {"name": "elapsed", "min_s": 40.0}}},
                         {"condition": {"name": "nose_far", "ata_deg": float(n)}},
                         ({"condition": {"name": "foe_below", "min_ft": 300}} if gate == "below" else
                          {"inverter": {"condition": {"name": "closing", "min_fps": 0}}}),
                         {"inverter": {"condition": {"name": "low_altitude", "floor_ft": floor}}},
                         {"action": {"pursuit": "pure", "g_burst": 1.0, "g_full_ata_deg": 20, "aim_above_ft": -a,
                                     "name": "pms_split"}}]}


def build(t, a, n, floor, cells, gate="below"):
    t = copy.deepcopy(t)
    for k in cells:
        sel = t["selector"][k]["sequence"][1]["selector"]
        i = next(j for j, c in enumerate(sel) if "overshoot_control" in str(c))
        sel.insert(i, node(a, n, floor, gate))
    return t


CAND = {  # aim A ft below the foe, nose_far N deg, floor F ft, cells (fixed table, before any PMS game)
    "pms_a30": (3000, 100, 9000, (1,)), "pms_a15": (1500, 100, 9000, (1,)), "pms_a30n60": (3000, 60, 9000, (1,)),
    "pms_a30c3": (3000, 100, 9000, (1, 3)),
    # 22:2x after the 5-game design trace (foe_below 300 fires late, after the pull-up): range-opening gate instead
    "pms_a30op": (3000, 100, 9000, (1,), "open"), "pms_a15op": (1500, 100, 9000, (1,), "open"),
}

if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    from aircombat.engine.factory import load_policy
    base = yaml.safe_load(open(SRC, encoding="utf-8"))
    os.makedirs(OUT, exist_ok=True)
    for name, spec in CAND.items():
        t = build(base, *spec)
        for k, (x, y) in enumerate(zip(t["selector"], base["selector"])):
            assert (k in spec[3]) == (x != y), k
        t["agent_name"] = name
        p = f"{OUT}/{name}.yaml"
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(f"# {name}: blo_15 + b2b post-pass-1 nose-low turn-around {spec} (lab/r2_tools/mk_pms.py)\n"
                    + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
        load_policy(p)
        print(p)
