"""BZ boom-and-zoom energy-fighter family (lab/FINALS_PLAN.md 11-27 SPD side test).
  python lab/r2_tools/mk_bzfam.py bz1  -> lab/archetypes/bz1/*.yaml + bz1.txt

GENERIC opponent type hand-built from the DSL: vertical opener, then trades height for speed whenever slow (dives
below the foe at sustained g), lead-turns head-on merges, presses / tracks with the gun. Style class only (energy
fighter); NOT fitted to any replay path (archetype-opponents-only rule). Params are a fixed table, one per member.
"""
import os
import sys

import yaml

GUN = lambda r: {"sequence": [{"condition": {"name": "in_gun_envelope", "range_ft": r, "ata_deg": 30}},
                              {"action": {"pursuit": "pure", "aim_above_ft": 0, "g_burst": 1.0, "g_full_ata_deg": 20,
                                          "track_rng_ft": 3000, "track_ata_deg": 30, "name": "gun_track"}}]}


def tree(floor, t_open, a_open, v_e, dive, g_e, ho_lead, press):
    return [
        {"commit": {"name": "deck_guard", "duration_s": 3.0, "cooldown_s": 0.0, "child": {"sequence": [
            {"condition": {"name": "low_altitude", "floor_ft": floor, "lookahead_s": 5.0}},
            {"action": {"pursuit": "pure", "g_burst": 0.8, "aim_above_ft": 4000, "name": "deck"}}]}}},
        {"sequence": [{"condition": {"name": "below_fighting_speed", "kcas": 160}},
                      {"action": {"pursuit": "lag", "lag_dist_ft": 1500, "aim_above_ft": -1500, "g_burst": 0.0,
                                  "name": "stall"}}]},
        GUN(3300),
        {"sequence": [{"inverter": {"condition": {"name": "elapsed", "min_s": float(t_open)}}},
                      {"action": {"pursuit": "pure", "g_burst": 1.0, "g_full_ata_deg": 20, "aim_above_ft": a_open,
                                  "name": "zoom_open"}}]},
        {"sequence": [{"condition": {"name": "below_fighting_speed", "kcas": v_e}},
                      {"inverter": {"condition": {"name": "merged", "range_ft": 3500}}},
                      {"action": {"pursuit": "pure", "g_burst": g_e, "aim_above_ft": -dive, "name": "boom_dive"}}]},
        {"sequence": [{"condition": {"name": "is_head_on", "hca_deg": 120}},
                      {"condition": {"name": "merged", "range_ft": 7000}},
                      {"action": {"pursuit": "lead", "lead_time_s": ho_lead, "g_burst": 1.0, "g_full_ata_deg": 20,
                                  "aim_above_ft": 0, "name": "lead_turn"}}]},
        {"action": dict(press, g_burst=1.0, g_full_ata_deg=20, aim_above_ft=0, name="press")},
    ]


P, L = {"pursuit": "pure"}, lambda s: {"pursuit": "lead", "lead_time_s": s}
POOLS = {"bz1": {  # floor, t_open, a_open, v_e, dive, g_e, ho_lead, press
    "bz1_f25_o10_v280": (2500, 10, 4000, 280, 2000, 0.0, 0.8, P),
    "bz1_f30_o12_v300": (3000, 12, 5000, 300, 2500, 0.2, 1.0, L(0.5)),
    "bz1_f20_o8_v270": (2000, 8, 3000, 270, 1500, 0.0, 0.6, P),
    "bz1_f35_o14_v290": (3500, 14, 5000, 290, 3000, 0.3, 1.2, L(0.3)),
    "bz1_f25_o6_v310": (2500, 6, 2500, 310, 2000, 0.1, 0.7, L(0.7)),
    "bz1_f30_o11_v260": (3000, 11, 4500, 260, 1500, 0.0, 0.9, P),
    "bz1_f22_o9_v295": (2200, 9, 3500, 295, 2500, 0.2, 0.5, L(0.4)),
    "bz1_f28_o13_v285": (2800, 13, 4000, 285, 3000, 0.0, 1.1, P),
}}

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
            f.write("# League archetype boom-and-zoom energy fighter - GENERIC opponent type, hand-built from the DSL "
                    f"(11-27, lab/FINALS_PLAN.md SPD side test, lab/r2_tools/mk_bzfam.py). NOT fitted to any replay. {spec}\n"
                    + yaml.safe_dump(doc, sort_keys=False, default_flow_style=False))
        load_policy(p)
        paths.append(p)
    with open(f"lab/archetypes/{pool}.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# BZ boom-and-zoom energy-fighter family {pool} (lab/r2_tools/mk_bzfam.py)\n" + "\n".join(paths) + "\n")
    print(len(paths), "members ->", f"lab/archetypes/{pool}.txt")
