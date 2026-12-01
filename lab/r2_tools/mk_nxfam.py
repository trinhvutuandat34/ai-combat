"""NX low-fight families (lab/FINALS_PLAN.md 11-25 NX): a18 = DEV, a19 = GATE, a20 = FINAL (never in design / dev).
GENERIC level-turn / deck-hug opponents built with mk_lofam.py level() / hug() at heights and params that no earlier
family (a13-a17) uses. NOT fitted to any replay. Refuses to rebuild an existing family.
  python lab/r2_tools/mk_nxfam.py -> lab/archetypes/a18|a19|a20/*.yaml + .txt"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from mk_lofam import hug, level

FAMILIES = {
    "a18": ("DEV", {
        "a18_lvl_1450_lead09": ("level turner", level(1450, "lead", 0.95, lead=0.9, margin=300)),
        "a18_lvl_1650_pure_g95": ("level turner", level(1650, "pure", 0.95, margin=350, band=250)),
        "a18_lvl_1950_lag_g9": ("level turner", level(1950, "lag", 0.9, margin=350)),
        "a18_lvl_2150_lead06": ("level turner", level(2150, "lead", 1.0, lead=0.6, margin=450, band=350)),
        "a18_lvl_2850_pure": ("level turner", level(2850, "pure", 0.9, margin=400)),
        "a18_lvl_1800_lead14": ("level turner", level(1800, "lead", 0.85, lead=1.4, margin=400)),
        "a18_hug_1600_a1100_g8": ("deck-hug", hug(1600, 1100, 0.8)),
        "a18_hug_2350_a900_g9": ("deck-hug", hug(2350, 900, 0.9)),
    }),
    "a19": ("GATE", {
        "a19_lvl_1500_lead07": ("level turner", level(1500, "lead", 1.0, lead=0.7, margin=300, band=250)),
        "a19_lvl_1700_lag": ("level turner", level(1700, "lag", 0.95, margin=400)),
        "a19_lvl_2000_pure_g85": ("level turner", level(2000, "pure", 0.85, margin=300, band=400)),
        "a19_lvl_2300_lead11": ("level turner", level(2300, "lead", 0.9, lead=1.1, margin=450)),
        "a19_lvl_2550_lag_g8": ("level turner", level(2550, "lag", 0.8, margin=350)),
        "a19_lvl_3100_lead05": ("level turner", level(3100, "lead", 0.95, lead=0.5, margin=400, band=300)),
        "a19_hug_1800_a1400_g85": ("deck-hug", hug(1800, 1400, 0.85)),
        "a19_hug_2700_a800_g75": ("deck-hug", hug(2700, 800, 0.75)),
    }),
    "a20": ("FINAL", {
        "a20_lvl_1600_lead13": ("level turner", level(1600, "lead", 0.9, lead=1.3, margin=350, band=300)),
        "a20_lvl_1900_pure": ("level turner", level(1900, "pure", 1.0, margin=500, band=250)),
        "a20_lvl_2100_lag_g85": ("level turner", level(2100, "lag", 0.85, margin=300)),
        "a20_lvl_2400_lead08": ("level turner", level(2400, "lead", 1.0, lead=0.8, margin=350, band=350)),
        "a20_lvl_2750_pure_g9": ("level turner", level(2750, "pure", 0.9, margin=450)),
        "a20_lvl_1550_lag": ("level turner", level(1550, "lag", 1.0, margin=300, band=300)),
        "a20_hug_2000_a1000_g85": ("deck-hug", hug(2000, 1000, 0.85)),
        "a20_hug_2900_a1200_g8": ("deck-hug", hug(2900, 1200, 0.8)),
    }),
}

if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    from aircombat.engine.factory import load_policy
    for fam, (use, members) in FAMILIES.items():
        out = f"lab/archetypes/{fam}"
        assert not os.path.exists(out), f"{fam} exists - registered, refusing to rebuild"
        os.makedirs(out)
        paths = []
        for name, (cls, tree) in members.items():
            p = f"{out}/{name}.yaml"
            doc = {"agent_name": "".join(w.capitalize() for w in name.split("_")), "selector": tree}
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(f"# League archetype {cls} - GENERIC opponent type, hand-built from the DSL (11-25, lab/FINALS_PLAN.md "
                        f"NX {use} family, lab/r2_tools/mk_nxfam.py). NOT fitted to any replay.\n"
                        + yaml.safe_dump(doc, sort_keys=False, default_flow_style=False))
            load_policy(p)
            paths.append(p)
        with open(f"lab/archetypes/{fam}.txt", "w", encoding="utf-8", newline="\n") as f:
            f.write(f"# NX {use} low-fight family (lab/r2_tools/mk_nxfam.py)\n" + "\n".join(paths) + "\n")
        print(fam, len(paths))
