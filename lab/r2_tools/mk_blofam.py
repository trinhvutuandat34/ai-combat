"""BLO butterfly low-fight opponent families (lab/FINALS_PLAN.md 11-26 "BLO"):
  python lab/r2_tools/mk_blofam.py  -> lab/archetypes/a22/*.yaml + a22.txt (DEV), lab/archetypes/a23/*.yaml + a23.txt
  (GATE, never used in BLO design or dev); python mk_blofam.py a24 -> FINAL family (only after the GATE read)

GENERIC opponent type hand-built from the DSL ("descender"): fights the butterfly merge with press + gun, then after
T s drags the fight down to a band at h ft and turns level there (aim_alt h) with its own guard at h - margin. Heights,
delays, pursuit types, lead times, g levels and margins are new (no earlier archetype uses them). NOT fitted to any
replay (rulebook 11; user decision: archetype opponents only).
"""
import os
import sys

import yaml

HEAD = ("# League archetype {cls} - GENERIC opponent type, hand-built from the DSL (11-26, lab/FINALS_PLAN.md BLO {use}\n"
        "# family, lab/r2_tools/mk_blofam.py). NOT fitted to any replay. {desc}\n")
GUN = {"sequence": [{"condition": {"name": "in_gun_envelope", "range_ft": 3000, "ata_deg": 30}},
                    {"action": {"pursuit": "pure", "aim_above_ft": 0, "g_burst": 1.0, "g_full_ata_deg": 20,
                                "track_rng_ft": 3000, "track_ata_deg": 30, "name": "gun_track"}}]}
PRESS = {"action": {"pursuit": "pure", "aim_above_ft": 0, "g_burst": 1.0, "g_full_ata_deg": 20, "name": "press_always"}}


def guard(floor, look, rec):
    return {"commit": {"name": "deck_guard", "duration_s": 3.0, "cooldown_s": 0.0, "child": {"sequence": [
        {"condition": {"name": "low_altitude", "floor_ft": floor, "lookahead_s": look}},
        {"action": {"pursuit": "pure", "g_burst": 0.8, "aim_alt_ft": rec, "name": "recover_low"}}]}}}


def descend(t, h, pursuit, g, lead=None, margin=400):
    """Press + gun until t s, then turn toward the foe while holding a band at h (own guard h - margin / 5 s)."""
    act = {"pursuit": pursuit, "aim_alt_ft": h, "g_burst": g, "g_full_ata_deg": 20, "name": "turn_low"}
    if lead is not None:
        act["lead_time_s"] = lead
    return [guard(h - margin, 5.0, h + 1500), GUN,
            {"sequence": [{"condition": {"name": "elapsed", "min_s": float(t)}}, {"action": act}]}, PRESS]


def dhug(t, h, above, g):
    """After t s: stay low and fast (lead at h) while the foe is `above` ft over us and out of our gun envelope."""
    return [guard(h - 300, 4.0, h + 2500), GUN,
            {"sequence": [{"condition": {"name": "elapsed", "min_s": float(t)}},
                          {"condition": {"name": "foe_above", "min_ft": above}},
                          {"inverter": {"condition": {"name": "in_gun_envelope", "range_ft": 4500, "ata_deg": 40}}},
                          {"action": {"pursuit": "lead", "aim_alt_ft": h, "g_burst": g, "name": "hug_low"}}]}, PRESS]


FAMILIES = {
    "a22": ("DEV", {
        "a22_dsc_t40_h3000_pure": ("descender", descend(40, 3000, "pure", 1.0)),
        "a22_dsc_t60_h2500_lead08": ("descender", descend(60, 2500, "lead", 1.0, lead=0.8, margin=350)),
        "a22_dsc_t90_h3500_lag": ("descender", descend(90, 3500, "lag", 0.9, margin=500)),
        "a22_dsc_t25_h2200_lead12_g9": ("descender", descend(25, 2200, "lead", 0.9, lead=1.2)),
        "a22_dsc_t50_h4000_pure_g85": ("descender", descend(50, 4000, "pure", 0.85, margin=600)),
        "a22_dsc_t70_h2800_lead05": ("descender", descend(70, 2800, "lead", 1.0, lead=0.5, margin=450)),
        "a22_dsc_t35_h3200_lag_g95": ("descender", descend(35, 3200, "lag", 0.95, margin=400)),
        "a22_dhug_t45_h2400": ("descending deck-hug", dhug(45, 2400, 1000, 0.8)),
    }),
    "a23": ("GATE", {
        "a23_dsc_t30_h2600_lead10": ("descender", descend(30, 2600, "lead", 0.95, lead=1.0, margin=400)),
        "a23_dsc_t55_h3400_pure_g9": ("descender", descend(55, 3400, "pure", 0.9, margin=500)),
        "a23_dsc_t80_h2300_lag": ("descender", descend(80, 2300, "lag", 1.0, margin=350)),
        "a23_dsc_t45_h4200_lead15": ("descender", descend(45, 4200, "lead", 0.9, lead=1.5, margin=550)),
        "a23_dsc_t65_h2900_pure": ("descender", descend(65, 2900, "pure", 1.0, margin=300)),
        "a23_dsc_t100_h3100_lead07_g95": ("descender", descend(100, 3100, "lead", 0.95, lead=0.7, margin=450)),
        "a23_dhug_t60_h2000": ("descending deck-hug", dhug(60, 2000, 800, 0.85)),
        "a23_dsc_t20_h3700_lag_g85": ("descender", descend(20, 3700, "lag", 0.85, margin=500)),
    }),
    # FINAL family (registered 11-26 10:32): generated only after the BLO GATE read (python mk_blofam.py a24)
    "a24": ("FINAL", {
        "a24_dsc_t15_h2700_pure_g95": ("descender", descend(15, 2700, "pure", 0.95, margin=400)),
        "a24_dsc_t75_h3300_lead09": ("descender", descend(75, 3300, "lead", 1.0, lead=0.9, margin=450)),
        "a24_dsc_t40_h2400_lag_g9": ("descender", descend(40, 2400, "lag", 0.9, margin=350)),
        "a24_dsc_t110_h3800_pure": ("descender", descend(110, 3800, "pure", 1.0, margin=550)),
        "a24_dsc_t50_h2100_lead13": ("descender", descend(50, 2100, "lead", 0.95, lead=1.3, margin=300)),
        "a24_dsc_t85_h4400_lag_g95": ("descender", descend(85, 4400, "lag", 0.95, margin=600)),
        "a24_dhug_t30_h2600": ("descending deck-hug", dhug(30, 2600, 1100, 0.75)),
        "a24_dsc_t60_h3600_lead06_g85": ("descender", descend(60, 3600, "lead", 0.85, lead=0.6, margin=500)),
    }),
}


def main():
    sys.path.insert(0, os.getcwd())
    from aircombat.engine.factory import load_policy
    want = sys.argv[1:] or ["a22", "a23"]
    for fam, (use, members) in FAMILIES.items():
        if fam not in want:
            continue
        out = f"lab/archetypes/{fam}"
        assert not os.path.exists(f"lab/archetypes/{fam}.txt"), f"{fam} exists - refusing to regenerate"
        os.makedirs(out, exist_ok=True)
        paths = []
        for name, (cls, tree) in members.items():
            p = f"{out}/{name}.yaml"
            desc = ("Merges, then drags the fight down and turns level in a low band." if cls == "descender" else
                    "Merges, then stays low and fast below the foe, shoots up at its zoom.")
            doc = {"agent_name": "".join(w.capitalize() for w in name.split("_")), "selector": tree}
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(HEAD.format(cls=cls, use=use, desc=desc)
                        + yaml.safe_dump(doc, sort_keys=False, default_flow_style=False))
            load_policy(p)
            paths.append(p)
        with open(f"lab/archetypes/{fam}.txt", "w", encoding="utf-8", newline="\n") as f:
            f.write(f"# BLO {use} butterfly low-fight family (lab/r2_tools/mk_blofam.py)"
                    + {"GATE": ": gate only", "FINAL": ": final only"}.get(use, "") + "\n" + "\n".join(paths) + "\n")
        print(fam, *paths, sep="\n  ")


if __name__ == "__main__":
    main()
