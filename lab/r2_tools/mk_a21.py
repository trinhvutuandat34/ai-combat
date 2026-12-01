"""a21 = NX2 FINAL held-out low family (lab/FINALS_PLAN.md 11-26 NX2): generic level-turn / deck-hug opponents built with
mk_lofam.py level() / hug() at heights and params unused by a13-a20. NOT fitted to any replay. FINAL only.
  python lab/r2_tools/mk_a21.py -> lab/archetypes/a21/*.yaml + lab/archetypes/a21.txt"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from mk_lofam import hug, level

MEMBERS = {
    "a21_lvl_1500_pure_g9": ("level turner", level(1500, "pure", 0.9, margin=350, band=350)),
    "a21_lvl_1750_lead10_g85": ("level turner", level(1750, "lead", 0.85, lead=1.0, margin=450)),
    "a21_lvl_2050_lag_g95": ("level turner", level(2050, "lag", 0.95, margin=350, band=250)),
    "a21_lvl_2250_pure": ("level turner", level(2250, "pure", 1.0, margin=300, band=400)),
    "a21_lvl_2650_lead12": ("level turner", level(2650, "lead", 0.9, lead=1.2, margin=400)),
    "a21_lvl_1650_lead05_g8": ("level turner", level(1650, "lead", 0.8, lead=0.5, margin=300)),
    "a21_hug_1750_a1300_g9": ("deck-hug", hug(1750, 1300, 0.9)),
    "a21_hug_2450_a1100_g8": ("deck-hug", hug(2450, 1100, 0.8)),
}

if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    from aircombat.engine.factory import load_policy
    out = "lab/archetypes/a21"
    assert not os.path.exists(out), "a21 exists - registered, refusing to rebuild"
    os.makedirs(out)
    paths = []
    for name, (cls, tree) in MEMBERS.items():
        p = f"{out}/{name}.yaml"
        doc = {"agent_name": "".join(w.capitalize() for w in name.split("_")), "selector": tree}
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(f"# League archetype {cls} - GENERIC opponent type, hand-built from the DSL (11-26, lab/FINALS_PLAN.md "
                    f"NX2 FINAL family, lab/r2_tools/mk_a21.py). NOT fitted to any replay.\n"
                    + yaml.safe_dump(doc, sort_keys=False, default_flow_style=False))
        load_policy(p)
        paths.append(p)
    with open("lab/archetypes/a21.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write("# NX2 FINAL held-out low family (lab/r2_tools/mk_a21.py): final only\n" + "\n".join(paths) + "\n")
    print(len(paths))
