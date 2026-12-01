"""a16 = PDT GATE held-out low family (lab/FINALS_PLAN.md 11-24 "PDT"): generic deck-hug / level-turn opponents built
with mk_lofam.py's level() / hug() at other heights and params than a14 / a15. NOT fitted to any replay. Gate only.
  python lab/r2_tools/mk_a16.py -> lab/archetypes/a16/*.yaml + lab/archetypes/a16.txt"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from mk_lofam import hug, level

MEMBERS = {
    "a16_hug_2500_a1000_g8": ("deck-hug", hug(2500, 1000, 0.8)),
    "a16_hug_3000_a1500_g9": ("deck-hug", hug(3000, 1500, 0.9)),
    "a16_hug_2200_a800_g7": ("deck-hug", hug(2200, 800, 0.7)),
    "a16_hug_2800_a1200_g10": ("deck-hug", hug(2800, 1200, 1.0)),
    "a16_lvl_2600_lead10": ("level turner", level(2600, "lead", 1.0, lead=1.0)),
    "a16_lvl_3000_pure": ("level turner", level(3000, "pure", 0.9, margin=500)),
    "a16_lvl_2300_lag": ("level turner", level(2300, "lag", 0.95, band=350)),
    "a16_lvl_2000_lead07": ("level turner", level(2000, "lead", 0.85, lead=0.7)),
}

if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    from aircombat.engine.factory import load_policy
    out = "lab/archetypes/a16"
    assert not os.path.exists(out), "a16 exists - registered, refusing to rebuild"
    os.makedirs(out)
    paths = []
    for name, (cls, tree) in MEMBERS.items():
        p = f"{out}/{name}.yaml"
        doc = {"agent_name": "".join(w.capitalize() for w in name.split("_")), "selector": tree}
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(f"# League archetype {cls} - GENERIC opponent type, hand-built from the DSL (11-24, lab/FINALS_PLAN.md "
                    f"PDT gate family, lab/r2_tools/mk_a16.py). NOT fitted to any replay.\n"
                    + yaml.safe_dump(doc, sort_keys=False, default_flow_style=False))
        load_policy(p)
        paths.append(p)
    with open("lab/archetypes/a16.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write("# PDT GATE held-out low family (lab/r2_tools/mk_a16.py): gate only\n" + "\n".join(paths) + "\n")
    print(*paths, sep="\n")
