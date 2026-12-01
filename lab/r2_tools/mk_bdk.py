"""Butterfly nose-low reversal deck crash (lab/FINALS_PLAN.md 11-26 BLO probe note, "BDK"; design probe only).
  python lab/r2_tools/mk_bdk.py [names]  -> my_agents/_sweep/finals/bdk/*.yaml (validated)

BLO probe seed 3483118924 (press-type low turners): descending head-on passes, then press_always (pure, aim 0) points
the nose -40 -> -62 deg at 3.5 kft to reverse onto a foe behind us (ATA 122) and the guard fires too late. Change on
top of blo_15: one node right before press_always in bfly_mode: below FLOOR ft (no lookahead), foe not more than 1,500
ft below, ATA > X -> pure pursuit aiming AIM ft above the foe (reverse nose-high). Only top child 4 changes (asserted).
"""
import copy
import os
import sys

import yaml

SRC = "my_agents/_sweep/finals/blo/blo_15.yaml"
OUT = "my_agents/_sweep/finals/bdk"
# name: (FLOOR ft, ATA deg, AIM ft)
CANDS = {"bdk_f45a20": (4500, 90, 2000), "bdk_f45a10": (4500, 90, 1000), "bdk_f35a20": (3500, 90, 2000)}


def node(floor, x, aim):
    return {"sequence": [
        {"condition": {"name": "low_altitude", "floor_ft": floor}},
        {"inverter": {"condition": {"name": "foe_below", "min_ft": 1500}}},
        {"condition": {"name": "nose_far", "ata_deg": x}},
        {"action": {"pursuit": "pure", "g_burst": 1.0, "g_full_ata_deg": 20, "aim_above_ft": aim, "name": "press_lo"}}]}


def build(name, spec):
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    base = copy.deepcopy(t)
    top = t["selector"][4]["sequence"]
    assert top[0]["commit"]["name"] == "bfly_mode"
    sel = top[1]["selector"]
    assert sel[-1]["action"]["name"] == "press_always"
    sel.insert(len(sel) - 1, node(*spec))
    for k, (a, b) in enumerate(zip(t["selector"], base["selector"])):
        assert k == 4 or a == b, k
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as fo:
        fo.write(f"# {name}: blo_15 + bf low nose-high press {spec} (lab/r2_tools/mk_bdk.py)\n"
                 + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n, s in CANDS.items():
        if not sys.argv[1:] or n in sys.argv[1:]:
            build(n, s)
