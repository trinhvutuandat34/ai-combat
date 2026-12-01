"""a17 = PAT GATE held-out low family (lab/FINALS_PLAN.md 11-24 22:55 "PAT"): generic deck-hug / level-turn opponents built
with mk_lofam.py's level() / hug() at other heights and params than a14 / a15 / a16. NOT fitted to any replay. Gate only.
  python lab/r2_tools/mk_a17.py -> lab/archetypes/a17/*.yaml + lab/archetypes/a17.txt"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from mk_lofam import hug, level

MEMBERS = {
    "a17_hug_3400_a1300_g85": ("deck-hug", hug(3400, 1300, 0.85)),
    "a17_hug_1900_a700_g9": ("deck-hug", hug(1900, 700, 0.9)),
    "a17_hug_2600_a1700_g75": ("deck-hug", hug(2600, 1700, 0.75)),
    "a17_hug_3200_a1000_g95": ("deck-hug", hug(3200, 1000, 0.95)),
    "a17_lvl_3300_lead08": ("level turner", level(3300, "lead", 0.9, lead=0.8, band=300)),
    "a17_lvl_2700_pure_g8": ("level turner", level(2700, "pure", 0.8, margin=350)),
    "a17_lvl_3500_lag": ("level turner", level(3500, "lag", 0.85, margin=450, band=250)),
    "a17_lvl_2450_lead13": ("level turner", level(2450, "lead", 1.0, lead=1.3, margin=500)),
}

if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    from aircombat.engine.factory import load_policy
    out = "lab/archetypes/a17"
    assert not os.path.exists(out), "a17 exists - registered, refusing to rebuild"
    os.makedirs(out)
    paths = []
    for name, (cls, tree) in MEMBERS.items():
        p = f"{out}/{name}.yaml"
        doc = {"agent_name": "".join(w.capitalize() for w in name.split("_")), "selector": tree}
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(f"# League archetype {cls} - GENERIC opponent type, hand-built from the DSL (11-24, lab/FINALS_PLAN.md "
                    f"PAT gate family, lab/r2_tools/mk_a17.py). NOT fitted to any replay.\n"
                    + yaml.safe_dump(doc, sort_keys=False, default_flow_style=False))
        load_policy(p)
        paths.append(p)
    with open("lab/archetypes/a17.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write("# PAT GATE held-out low family (lab/r2_tools/mk_a17.py): gate only\n" + "\n".join(paths) + "\n")
    print(*paths, sep="\n")
