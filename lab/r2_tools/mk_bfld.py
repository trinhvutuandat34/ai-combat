"""Butterfly pass-2 approach without level_descend (lab/FINALS_PLAN.md 11-23 "BFLD", SCAN1 butterfly losses).
  python lab/r2_tools/mk_bfld.py [bf_nold|pd_nold]  -> my_agents/_sweep/finals/bfld/NAME.yaml (validated)
pd_nold (11-23 "PDLD"): the same node deleted from pdef_mode only (SCAN1 perch-defence losses at 72-75 s, same
pass-2 dive shape: trace rf_06 s2438687928 red).

bfly_mode's level_descend (pure, aim 2,000 ft UNDER a foe > 800 ft below at 5-9 kft) dives us at -50..-80 deg into
pass 2; ho_pure then has to pull the nose back up through the 10 deg window while the climbing foe is already on
(SCAN1 rf_09 s2712237866 blue: ATA 6 -> 11 vs 6 -> 4, dead 26.9 s). The same node was R4 cycle 7's b2b lever
(c7_r4nl: +0.22 pts/game, flips +21/-2) and is already absent from b2b_c0..c3. Only bfly_mode changes.
"""
import os
import sys

import yaml

SRC = "my_agents/_sweep/finals/rc3/rc3_b2b9.yaml"  # best checkpoint (league pick 11-22)
OUT = "my_agents/_sweep/finals/bfld"


MODES = {"bf_nold": (4, "bfly_mode"), "pd_nold": (6, "pdef_mode")}


def mode(t, name):
    i, want = MODES[name]
    top = t["selector"][i]["sequence"]
    assert top[0]["commit"]["name"] == want, top[0]["commit"]["name"]
    return top[1]["selector"]


def last_action(node):
    return node["sequence"][-1].get("action", {}).get("name") if "sequence" in node else None


def build(name="bf_nold"):
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    sel = mode(t, name)
    hit = [i for i, x in enumerate(sel) if last_action(x) == "level_descend"]
    assert len(hit) == 1, hit
    del sel[hit[0]]
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as fo:
        fo.write(f"# {name}: rc3_b2b9 without {MODES[name][1]} level_descend (lab/r2_tools/mk_bfld.py)\n"
                 + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n in sys.argv[1:] or ["bf_nold"]:
        build(n)
