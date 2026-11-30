"""DX: deck recovery when the foe is behind (lab/FINALS_PLAN.md 11-25 "DX").
  python lab/r2_tools/mk_dx.py NAME AIM ATA CHILDREN [SRC]   CHILDREN = comma list of top-level child indexes or "all"
  -> my_agents/_sweep/finals/dx/NAME.yaml (validated)

Trace (FINAL b2b bb_01 s3758155854 blue, c2): after a won pass 1 we sit at 2.4 kft with the foe 1 kft below and BEHIND
(ATA 117-127); recover_deck_stab_lo / recover_hard_deck are pure pursuit toward a point above the foe, so they turn
toward the foe behind us and push the nose down (pitch -37 -> -58), hard deck at 31.8 s. Same as the PAT2 / PAT4
residual (deck_01: foe passes behind, ATA 88-122, pitch -45 -> -60). Fix: every recover_* action becomes
  selector[ sequence[ nose_far(ATA), action extend aim_above_ft AIM (origin = own altitude), g_burst 0.8 ], original ]
so with the foe behind the recovery climbs away from him (no turn toward a point behind us). extend is capped at 60 s
per game (rulebook 10.4): when spent the extend action fails and the original action flies.
"""
import copy
import os
import sys

import yaml

SRC = "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml"
OUT = "my_agents/_sweep/finals/dx"


def wrap(x, aim, ata, hits):
    if isinstance(x, list):
        for k, v in enumerate(x):
            x[k] = wrap(v, aim, ata, hits)
        return x
    if not isinstance(x, dict):
        return x
    a = x.get("action")
    if isinstance(a, dict) and str(a.get("name", "")).startswith("recover_") and len(x) == 1:
        hits.append(a["name"])
        ext = {"pursuit": "extend", "g_burst": 0.8, "aim_above_ft": int(aim), "name": a["name"] + "_x"}
        return {"selector": [{"sequence": [{"condition": {"name": "nose_far", "ata_deg": int(ata)}}, {"action": ext}]},
                             {"action": a}]}
    for k in list(x):
        x[k] = wrap(x[k], aim, ata, hits)
    return x


def build(name, aim, ata, children, src_path=SRC):
    src = yaml.safe_load(open(src_path, encoding="utf-8"))
    t = copy.deepcopy(src)
    idx = range(len(t["selector"])) if children == "all" else [int(c) for c in children.split(",")]
    hits = []
    for i in idx:
        t["selector"][i] = wrap(t["selector"][i], aim, ata, hits)
    t["agent_name"] = name
    diff = [k for k, (a, b) in enumerate(zip(src["selector"], t["selector"])) if a != b]
    assert set(diff) <= set(idx) and hits and src["doctrine"] == t["doctrine"], (diff, hits)
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: {os.path.basename(src_path)[:-5]} + DX recover_* -> extend aim {aim} when ATA > {ata} in top "
                f"children {diff} ({len(hits)} actions; lab/r2_tools/mk_dx.py)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    return path, diff, len(hits)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    a = sys.argv[1:]
    print(build(a[0], int(a[1]), int(a[2]), a[3], a[4] if len(a) > 4 else SRC))
