"""HH hold-high b2b fighter family (lab/FINALS_PLAN.md 11-27 "HH").
  python lab/r2_tools/mk_hhfam.py hh1  -> lab/archetypes/hh1/*.yaml + hh1.txt

GENERIC opponent type hand-built from the DSL: holds height in the opening turn-around (pure pursuit aimed above the
foe), dives late into the first head-on pass, splits nose-low after the merge while slow, then presses / tracks with
the gun. Style class only (real slow-cell b2b foes 11-19..11-26 arrive 1.3-2.4 kft above us at pass 1); NOT fitted to
any replay path (archetype-opponents-only rule). Params are a fixed table, one per member.
"""
import os
import sys

import yaml

GUN = lambda r: {"sequence": [{"condition": {"name": "in_gun_envelope", "range_ft": r, "ata_deg": 30}},
                              {"action": {"pursuit": "pure", "aim_above_ft": 0, "g_burst": 1.0, "g_full_ata_deg": 20,
                                          "track_rng_ft": 3000, "track_ata_deg": 30, "name": "gun_track"}}]}


def tree(a_hold, t_hold, g_hold, v_split, dive, ho_lead, t_split=0.0):
    return [
        {"commit": {"name": "deck_guard", "duration_s": 3.0, "cooldown_s": 0.0, "child": {"sequence": [
            {"condition": {"name": "low_altitude", "floor_ft": 2000, "lookahead_s": 5.0}},
            {"action": {"pursuit": "pure", "g_burst": 0.8, "aim_above_ft": 4000, "name": "deck"}}]}}},
        {"sequence": [{"condition": {"name": "below_fighting_speed", "kcas": 160}},
                      {"action": {"pursuit": "lag", "lag_dist_ft": 1500, "aim_above_ft": -1500, "g_burst": 0.0,
                                  "name": "stall"}}]},
        GUN(3300),
        {"sequence": [{"inverter": {"condition": {"name": "elapsed", "min_s": float(t_hold)}}},
                      {"inverter": {"condition": {"name": "merged", "range_ft": 9000}}},
                      {"action": {"pursuit": "pure", "g_burst": g_hold, "g_full_ata_deg": 20, "aim_above_ft": a_hold,
                                  "name": "hold_high"}}]},
        {"sequence": [{"condition": {"name": "elapsed", "min_s": float(max(t_hold, t_split))}},
                      {"condition": {"name": "nose_far", "ata_deg": 90}},
                      {"condition": {"name": "below_fighting_speed", "kcas": v_split}},
                      {"inverter": {"condition": {"name": "merged", "range_ft": 3000}}},
                      {"action": {"pursuit": "pure", "g_burst": 1.0, "g_full_ata_deg": 20, "aim_above_ft": -dive,
                                  "name": "split_down"}}]},
        {"sequence": [{"condition": {"name": "is_head_on", "hca_deg": 150}},
                      {"condition": {"name": "merged", "range_ft": 6500}},
                      {"action": {"pursuit": "lead", "lead_time_s": ho_lead, "g_burst": 1.0, "g_full_ata_deg": 20,
                                  "aim_above_ft": 0, "name": "ho_lead"}}]},
        {"action": {"pursuit": "pure", "g_burst": 1.0, "g_full_ata_deg": 20, "aim_above_ft": 0, "name": "press"}},
    ]


POOLS = {"hh1": {  # a_hold, t_hold, g_hold, v_split, dive, ho_lead
    "hh1_a10_t8_v380": (1000, 8, 1.0, 380, 2500, 0.0),
    "hh1_a15_t9_v400": (1500, 9, 0.8, 400, 3000, 0.2),
    "hh1_a05_t7_v360": (500, 7, 1.0, 360, 2000, 0.0),
    "hh1_a20_t10_v390": (2000, 10, 0.7, 390, 3000, 0.3),
    "hh1_a10_t6_v420": (1000, 6, 0.9, 420, 3500, 0.1),
    "hh1_a15_t8_v370": (1500, 8, 1.0, 370, 2500, 0.0),
    "hh1_a00_t9_v400": (0, 9, 0.8, 400, 2000, 0.2),
    "hh1_a25_t7_v380": (2500, 7, 0.9, 380, 3000, 0.0),
}}
# hh2 = hh1 with the split only after the first pass (t_split 17 s; b2b pass 1 is at 13-16 s). hh1 split fired
# before pass 1 (nose far / slow at the end of the hold) -> it never aimed at pass 1 (design bug, 11-27 14:4x).
POOLS["hh2"] = {k.replace("hh1", "hh2"): v + (17.0,) for k, v in POOLS["hh1"].items()}

if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    from aircombat.engine.factory import load_policy
    pool = sys.argv[1]
    out = f"lab/archetypes/{pool}"
    assert not os.path.exists(out), f"{pool} exists - refusing to rebuild"
    os.makedirs(out)
    paths = []
    for name, spec in POOLS[pool].items():
        p = f"{out}/{name}.yaml"
        doc = {"agent_name": "".join(w.capitalize() for w in name.split("_")), "selector": tree(*spec)}
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write("# League archetype hold-high b2b fighter - GENERIC opponent type, hand-built from the DSL "
                    f"(11-27, lab/FINALS_PLAN.md HH, lab/r2_tools/mk_hhfam.py). NOT fitted to any replay. {spec}\n"
                    + yaml.safe_dump(doc, sort_keys=False, default_flow_style=False))
        load_policy(p)
        paths.append(p)
    with open(f"lab/archetypes/{pool}.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# HH hold-high b2b fighter family {pool} (lab/r2_tools/mk_hhfam.py)\n" + "\n".join(paths) + "\n")
    print(len(paths), "members ->", f"lab/archetypes/{pool}.txt")
