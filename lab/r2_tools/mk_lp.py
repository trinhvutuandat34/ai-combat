"""LP: neutral vertical-opener variants of our own tree (lab/FINALS_PLAN.md 11-26 "LP"; design / discovery).
  python lab/r2_tools/mk_lp.py [names]  -> lab/archetypes/lp0/*.yaml + lp0.txt (validated)

Real 11-26 LOVEATTACK neutral (4 / 4 L, all seeds): at the start it pulls straight up (pitch +81 at 6 s), goes over
the top inverted at ~15 s, then dives back onto us with speed while we followed it up and sat in stall_guard. LP =
blo_15 + ONE opener node in neutral_mode (after stall_guard, before gun_track): while elapsed < T, pure pursuit
aiming A ft above the foe (a climb that ends over the top once the base press takes over). Generic own-tree opener,
not fitted to the replay (no LOVEATTACK parameter is copied). Used as (1) a lab proxy opponent for that loss and
(2) a candidate opener for our own tree. Only top child 5 changes (asserted).
"""
import copy
import os
import sys

import yaml

SRC = "my_agents/_checkpoints/blo_15.yaml"
OUT = "lab/archetypes/lp0"
# name: (T s, aim_above ft)
CANDS = {"lp_t8_a3k": (8, 3000), "lp_t8_a5k": (8, 5000), "lp_t12_a3k": (12, 3000), "lp_t12_a5k": (12, 5000),
         "lp_mirror": None}


def opener(t, a):
    return {"sequence": [{"inverter": {"condition": {"name": "elapsed", "min_s": float(t)}}},
                         {"action": {"pursuit": "pure", "g_burst": 1.0, "g_full_ata_deg": 20, "aim_above_ft": a,
                                     "name": "lp_open"}}]}


def build(name, spec):
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    base = copy.deepcopy(t)
    if spec is not None:
        top = t["selector"][5]["sequence"]
        assert top[0]["commit"]["name"] == "neutral_mode"
        sel = top[1]["selector"]
        k = next(i for i, c in enumerate(sel) if c.get("sequence", [{}])[-1].get("action", {}).get("name") == "stall_guard")
        sel.insert(k + 1, opener(*spec))
        for i, (a, b) in enumerate(zip(t["selector"], base["selector"])):
            assert i == 5 or a == b, i
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as fo:
        fo.write(f"# {name}: blo_15 + neutral opener {spec} (lab/r2_tools/mk_lp.py; own-tree variant, not replay-fitted)\n"
                 + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    return path


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    names = [n for n in CANDS if not sys.argv[1:] or n in sys.argv[1:]]
    paths = [build(n, CANDS[n]) for n in names]
    with open(OUT + ".txt", "w", encoding="utf-8", newline="\n") as fo:
        fo.write("\n".join(paths) + "\n")
    print(*paths, sep="\n")
