"""LO low-fight opponent families (lab/FINALS_PLAN.md 11-24 "LO"):
  python lab/r2_tools/mk_lofam.py  -> lab/archetypes/a14/*.yaml + a14.txt (DEV), lab/archetypes/a15/*.yaml + a15.txt (GATE)

GENERIC opponent types hand-built from the DSL on the A9 / A13 level-turner and A6 deck-hug templates, with band
heights, pursuit types, lead times, g levels and own-guard margins that no earlier archetype uses. NOT fitted to any
replay (rulebook 11; user decision: archetype opponents only). a14 = LO development pool; a15 = LO gate pool, never
used in LO design or dev.
"""
import os
import sys

import yaml

HEAD = ("# League archetype {cls} - GENERIC opponent type, hand-built from the DSL (11-24, lab/FINALS_PLAN.md LO {use}\n"
        "# family, lab/r2_tools/mk_lofam.py). NOT fitted to any replay. {desc}\n")
GUN = {"sequence": [{"condition": {"name": "in_gun_envelope", "range_ft": 3000, "ata_deg": 30}},
                    {"action": {"pursuit": "pure", "aim_above_ft": 0, "g_burst": 1.0, "g_full_ata_deg": 20,
                                "track_rng_ft": 3000, "track_ata_deg": 30, "name": "gun_track"}}]}
PRESS = {"action": {"pursuit": "pure", "aim_above_ft": 0, "g_burst": 1.0, "g_full_ata_deg": 20, "name": "press_always"}}


def guard(floor, look, rec):
    return {"commit": {"name": "deck_guard", "duration_s": 3.0, "cooldown_s": 0.0, "child": {"sequence": [
        {"condition": {"name": "low_altitude", "floor_ft": floor, "lookahead_s": look}},
        {"action": {"pursuit": "pure", "g_burst": 0.8, "aim_alt_ft": rec, "name": "recover_low"}}]}}}


def level(h, pursuit, g, lead=None, margin=400, band=300):
    """Press fight, then a LEVEL turn at h inside a band h + band ft (own guard h - margin ft / 5 s)."""
    act = {"pursuit": pursuit, "aim_alt_ft": h, "g_burst": g, "g_full_ata_deg": 20, "name": "turn_low"}
    if lead is not None:
        act["lead_time_s"] = lead
    return [guard(h - margin, 5.0, h + 1500), GUN,
            {"sequence": [{"condition": {"name": "low_altitude", "floor_ft": h + band, "lookahead_s": 2.0}},
                          {"action": act}]}, PRESS]


def hug(h, above, g):
    """Stay low and fast (lead at h) while the foe is `above` ft over us and out of our gun envelope."""
    return [guard(h - 300, 4.0, h + 2500), GUN,
            {"sequence": [{"condition": {"name": "foe_above", "min_ft": above}},
                          {"inverter": {"condition": {"name": "in_gun_envelope", "range_ft": 4500, "ata_deg": 40}}},
                          {"action": {"pursuit": "lead", "aim_alt_ft": h, "g_burst": g, "name": "hug_low"}}]}, PRESS]


FAMILIES = {
    "a14": ("DEV", {
        "a14_lvl_1600_lead10": ("level turner", level(1600, "lead", 1.0, lead=1.0, margin=350)),
        "a14_lvl_1800_pure_g9": ("level turner", level(1800, "pure", 0.9, margin=450)),
        "a14_lvl_1900_lead05": ("level turner", level(1900, "lead", 1.0, lead=0.5)),
        "a14_lvl_2100_lag": ("level turner", level(2100, "lag", 0.9, margin=500)),
        "a14_lvl_2200_lead15": ("level turner", level(2200, "lead", 0.9, lead=1.5, band=400)),
        "a14_lvl_1700_lead_g8": ("level turner", level(1700, "lead", 0.8, lead=1.0)),
        "a14_lvl_2400_pure": ("level turner", level(2400, "pure", 1.0, band=200)),
        "a14_hug_2100": ("deck-hug", hug(2100, 1200, 0.7)),
    }),
    "a15": ("GATE", {
        "a15_lvl_1550_lead12": ("level turner", level(1550, "lead", 0.95, lead=1.2, margin=300)),
        "a15_lvl_1850_lead08": ("level turner", level(1850, "lead", 0.95, lead=0.8, margin=400, band=250)),
        "a15_lvl_2050_pure": ("level turner", level(2050, "pure", 0.85, margin=450)),
        "a15_lvl_2250_lag": ("level turner", level(2250, "lag", 1.0, margin=400, band=350)),
        "a15_lvl_1750_lead": ("level turner", level(1750, "lead", 0.9, margin=300)),
        "a15_hug_1700": ("deck-hug", hug(1700, 900, 0.8)),
    }),
}


def main():
    sys.path.insert(0, os.getcwd())
    from aircombat.engine.factory import load_policy
    for fam, (use, members) in FAMILIES.items():
        out = f"lab/archetypes/{fam}"
        os.makedirs(out, exist_ok=True)
        paths = []
        for name, (cls, tree) in members.items():
            p = f"{out}/{name}.yaml"
            desc = ("Level low turn (band held below the foe's guard)." if cls == "level turner" else
                    "Stays low and fast below the foe, shoots up at its zoom.")
            doc = {"agent_name": "".join(w.capitalize() for w in name.split("_")), "selector": tree}
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(HEAD.format(cls=cls, use=use, desc=desc)
                        + yaml.safe_dump(doc, sort_keys=False, default_flow_style=False))
            load_policy(p)
            paths.append(p)
        with open(f"lab/archetypes/{fam}.txt", "w", encoding="utf-8", newline="\n") as f:
            f.write(f"# LO {use} low-fight family (lab/r2_tools/mk_lofam.py)" + (": gate only" if use == "GATE" else "")
                    + "\n" + "\n".join(paths) + "\n")
        print(fam, *paths, sep="\n  ")


if __name__ == "__main__":
    main()
