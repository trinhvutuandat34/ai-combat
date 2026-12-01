"""UPA: b2b head-on approach when the foe is ABOVE (lab/FINALS_PLAN.md 11-27 "UPA").
  python lab/r2_tools/mk_upa.py  -> my_agents/_sweep/finals/upa/*.yaml

Real b2b pass 1 (11-18..11-26, scratchpad s1127/elsign.py): with the foe 1.0-2.4 kft above, plain-pure ho_pure leaves
our nose 5-10 deg BELOW the foe from 6 kft (wings ~level), ho_skip never latches (needs ATA <= 3.5 at 4,800-4,520 ft),
the doctrine 7 G initial pull (4,500-4,000 ft) under- or over-shoots, and the gun window starts 3-5 deg off (real: grows
to 7-9 deg; lab hh4: roll-through). Foe el error 0.5-2.6. UPA = blo_15 + ONE node in every b2b cell (top children 0-3),
right AFTER ho_skip_latch (so the latch keeps priority) and before gun_track: is_head_on 150, closing 600, foe_above H,
range R_end..6,500 ft -> pure with mode / aim_above_ft A. Everything else unchanged (asserted).
"""
import copy
import os
import sys

import yaml

SRC = "my_agents/_checkpoints/blo_15.yaml"
OUT = "my_agents/_sweep/finals/upa"


def node(h, r_end, mode, aim):
    act = {"pursuit": "pure", "g_burst": 1.0, "aim_above_ft": aim, "name": "upa_ho"}
    act.update({"mode": "stable"} if mode == "stable" else {"g_full_ata_deg": 20})
    return {"sequence": [{"condition": {"name": "is_head_on", "hca_deg": 150}},
                         {"condition": {"name": "closing", "min_fps": 600}},
                         {"condition": {"name": "foe_above", "min_ft": h}},
                         {"condition": {"name": "merged", "range_ft": 6500}},
                         {"inverter": {"condition": {"name": "merged", "range_ft": r_end}}},
                         {"action": act}]}


def build(t, h, r_end, mode, aim):
    t = copy.deepcopy(t)
    for k in range(4):
        sel = t["selector"][k]["sequence"][1]["selector"]
        i = next(j for j, c in enumerate(sel) if "ho_skip_latch" in str(c)) + 1
        assert "gun_track" in str(sel[i]), k
        sel.insert(i, node(h, r_end, mode, aim))
    return t


CAND = {  # foe_above H ft, approach end R ft, law, aim_above A ft (fixed table, 11-27 21:2x, before any bench)
    "upa_st45": (1000, 4520, "stable", 0), "upa_st39": (1000, 3950, "stable", 0),
    "upa_a5": (1000, 4520, "pure", 500), "upa_a8": (1000, 4520, "pure", 800),
    "upa_st45h5": (500, 4520, "stable", 0),
}

if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    from aircombat.engine.factory import load_policy
    base = yaml.safe_load(open(SRC, encoding="utf-8"))
    os.makedirs(OUT, exist_ok=True)
    for name, spec in CAND.items():
        t = build(base, *spec)
        for k, (a, b) in enumerate(zip(t["selector"], base["selector"])):
            assert (k < 4) == (a != b), k
        t["agent_name"] = name
        p = f"{OUT}/{name}.yaml"
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(f"# {name}: blo_15 + b2b foe-above head-on approach node {spec} (lab/r2_tools/mk_upa.py)\n"
                    + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
        load_policy(p)
        print(p)
