"""Held-out low-fight family A13 for the RX2 gate (lab/FINALS_PLAN.md 11-22 "RX2"): 4 level turners + 2 deck-huggers.
  python lab/r2_tools/mk_a13.py  -> lab/archetypes/a13/*.yaml + lab/archetypes/a13.txt (validated with load_policy)

GENERIC opponent types hand-built from the DSL on the A9 (level turner) / A6 (deck-hug) templates with band heights,
pursuit types and g levels that no dev archetype uses. NOT fitted to any replay (rulebook 11). Never used in RX2 design
or dev - gate only.
"""
import os
import sys

import yaml

OUT = "lab/archetypes/a13"
HEAD = ("# League archetype {cls} - GENERIC opponent type, hand-built from the DSL (11-22, lab/FINALS_PLAN.md RX2 held-out\n"
        "# family, lab/r2_tools/mk_a13.py). NOT fitted to any replay. {desc}\n")
GUN = {"sequence": [{"condition": {"name": "in_gun_envelope", "range_ft": 3000, "ata_deg": 30}},
                    {"action": {"pursuit": "pure", "aim_above_ft": 0, "g_burst": 1.0, "g_full_ata_deg": 20,
                                "track_rng_ft": 3000, "track_ata_deg": 30, "name": "gun_track"}}]}
PRESS = {"action": {"pursuit": "pure", "aim_above_ft": 0, "g_burst": 1.0, "g_full_ata_deg": 20, "name": "press_always"}}


def guard(floor, look, rec):
    return {"commit": {"name": "deck_guard", "duration_s": 3.0, "cooldown_s": 0.0, "child": {"sequence": [
        {"condition": {"name": "low_altitude", "floor_ft": floor, "lookahead_s": look}},
        {"action": {"pursuit": "pure", "g_burst": 0.8, "aim_alt_ft": rec, "name": "recover_low"}}]}}}


def level(h, pursuit, g):
    """A9 shape: press fight, then a LEVEL turn at h inside a band h + 300 ft (own guard h - 400 ft / 5 s)."""
    return [guard(h - 400, 5.0, h + 1500), GUN,
            {"sequence": [{"condition": {"name": "low_altitude", "floor_ft": h + 300, "lookahead_s": 2.0}},
                          {"action": {"pursuit": pursuit, "aim_alt_ft": h, "g_burst": g, "g_full_ata_deg": 20,
                                      "name": "turn_low"}}]}, PRESS]


def hug(h, above, g):
    """A6 shape: stay low and fast (lead at h) while the foe is `above` ft over us and out of our gun envelope."""
    return [guard(h - 300, 4.0, h + 2500), GUN,
            {"sequence": [{"condition": {"name": "foe_above", "min_ft": above}},
                          {"inverter": {"condition": {"name": "in_gun_envelope", "range_ft": 4500, "ata_deg": 40}}},
                          {"action": {"pursuit": "lead", "aim_alt_ft": h, "g_burst": g, "name": "hug_low"}}]}, PRESS]


FAMILY = {
    "a13_lvl_1500_pure": ("level turner", level(1500, "pure", 1.0)),
    "a13_lvl_2000_lag": ("level turner", level(2000, "lag", 1.0)),
    "a13_lvl_2000_lead": ("level turner", level(2000, "lead", 0.9)),
    "a13_lvl_2700_pure": ("level turner", level(2700, "pure", 0.9)),
    "a13_hug_1900": ("deck-hug", hug(1900, 1000, 0.6)),
    "a13_hug_2700": ("deck-hug", hug(2700, 1500, 0.7)),
}


def main():
    sys.path.insert(0, os.getcwd())
    from aircombat.engine.factory import load_policy
    os.makedirs(OUT, exist_ok=True)
    paths = []
    for name, (cls, tree) in FAMILY.items():
        p = f"{OUT}/{name}.yaml"
        desc = ("Level low turn (band held below the foe's zoom)." if cls == "level turner" else
                "Stays low and fast below the foe, shoots up at its zoom.")
        doc = {"agent_name": "".join(w.capitalize() for w in name.split("_")), "selector": tree}
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(HEAD.format(cls=cls, desc=desc) + yaml.safe_dump(doc, sort_keys=False, default_flow_style=False))
        load_policy(p)
        paths.append(p)
    with open("lab/archetypes/a13.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write("# RX2 held-out low-fight family (lab/r2_tools/mk_a13.py): gate only\n" + "\n".join(paths) + "\n")
    print(*paths, sep="\n")


if __name__ == "__main__":
    main()
