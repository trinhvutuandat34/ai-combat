"""SV: neutral - do not chase a foe far above into the vertical while slow (lab/FINALS_PLAN.md 11-26 "SV"; design).
  python lab/r2_tools/mk_sv.py [names]  -> my_agents/_sweep/finals/sv/*.yaml (validated)

Real 11-26 LOVEATTACK neutral 0-4: the foe loops (pitch +81 at 6 s, over the top ~15 s); press_always (pure, aim 0)
follows it nose-high to 160-185 kt and stall_guard (lag, g 0) floats us for 12-14 s while it dives back with speed.
SV = blo_15 + ONE neutral_mode node right before one_circle_slow / press_always: foe above by > H ft AND we below
V kcas [AND foe climbing] -> pure pursuit aiming A ft BELOW the foe (keep the nose down, keep speed). Only top child 5
changes (asserted).
"""
import copy
import os
import sys

import yaml

SRC = "my_agents/_checkpoints/blo_15.yaml"
OUT = "my_agents/_sweep/finals/sv"
CANDS = {  # name: (H ft, V kcas, A ft below, climbing gate)
    "sv_h20v25a25": (2000, 250, 2500, False),
    "sv_h20v25a10": (2000, 250, 1000, False),
    "sv_h15v27a25": (1500, 270, 2500, False),
    "sv_h20v25a25c": (2000, 250, 2500, True),
}


def node(h, v, a, climb):
    seq = [{"condition": {"name": "foe_above", "min_ft": h}},
           {"condition": {"name": "below_fighting_speed", "kcas": v}}]
    if climb:
        seq.append({"condition": {"name": "foe_climbing", "min_fps": 50}})
    seq.append({"action": {"pursuit": "pure", "g_burst": 1.0, "g_full_ata_deg": 20, "aim_above_ft": -a,
                           "name": "sv_low"}})
    return {"sequence": seq}


def build(name, spec):
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    base = copy.deepcopy(t)
    top = t["selector"][5]["sequence"]
    assert top[0]["commit"]["name"] == "neutral_mode"
    sel = top[1]["selector"]
    k = next(i for i, c in enumerate(sel) if c.get("sequence", [{}])[-1].get("action", {}).get("name") == "one_circle_slow")
    sel.insert(k, node(*spec))
    for i, (a, b) in enumerate(zip(t["selector"], base["selector"])):
        assert i == 5 or a == b, i
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as fo:
        fo.write(f"# {name}: blo_15 + neutral no-vertical-chase-when-slow {spec} (lab/r2_tools/mk_sv.py)\n"
                 + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    return path


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n, s in CANDS.items():
        if not sys.argv[1:] or n in sys.argv[1:]:
            print(build(n, s))
