"""a25 / a26 / a27 = XB2 low families (lab/FINALS_PLAN.md 11-26 XB2): generic level-turn / deck-hug opponents built
with mk_lofam.py level() / hug() at heights and params unused by a13-a21. NOT fitted to any replay.
  python lab/r2_tools/mk_lopool.py a25|a26|a27|a28|a29  -> lab/archetypes/<pool>/*.yaml + <pool>.txt (a27 only after GATE)"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from mk_lofam import hug, level

POOLS = {
    "a25": {
        "a25_lvl_1350_pure_g9": ("level turner", lambda: level(1350, "pure", 0.9, margin=300, band=300)),
        "a25_lvl_1600_lag_g9": ("level turner", lambda: level(1600, "lag", 0.9, margin=350, band=300)),
        "a25_lvl_1850_lead07": ("level turner", lambda: level(1850, "lead", 1.0, lead=0.7, margin=400)),
        "a25_lvl_2150_pure_g85": ("level turner", lambda: level(2150, "pure", 0.85, margin=300, band=350)),
        "a25_lvl_2500_lead09_g9": ("level turner", lambda: level(2500, "lead", 0.9, lead=0.9, margin=450)),
        "a25_lvl_1450_lead11": ("level turner", lambda: level(1450, "lead", 1.0, lead=1.1, margin=300)),
        "a25_hug_1650_a1200_g85": ("deck-hug", lambda: hug(1650, 1200, 0.85)),
        "a25_hug_2250_a1000_g9": ("deck-hug", lambda: hug(2250, 1000, 0.9)),
    },
    "a26": {
        "a26_lvl_1400_lag_g85": ("level turner", lambda: level(1400, "lag", 0.85, margin=300, band=300)),
        "a26_lvl_1700_pure": ("level turner", lambda: level(1700, "pure", 1.0, margin=350, band=250)),
        "a26_lvl_1950_lead06_g9": ("level turner", lambda: level(1950, "lead", 0.9, lead=0.6, margin=400)),
        "a26_lvl_2350_lag": ("level turner", lambda: level(2350, "lag", 1.0, margin=350, band=300)),
        "a26_lvl_2800_lead12_g85": ("level turner", lambda: level(2800, "lead", 0.85, lead=1.2, margin=450)),
        "a26_lvl_1550_pure_g95": ("level turner", lambda: level(1550, "pure", 0.95, margin=300, band=350)),
        "a26_hug_1850_a900_g8": ("deck-hug", lambda: hug(1850, 900, 0.8)),
        "a26_hug_2550_a1300_g95": ("deck-hug", lambda: hug(2550, 1300, 0.95)),
    },
    "a27": {
        "a27_lvl_1300_lead08_g9": ("level turner", lambda: level(1300, "lead", 0.9, lead=0.8, margin=280)),
        "a27_lvl_1650_lag_g95": ("level turner", lambda: level(1650, "lag", 0.95, margin=330, band=300)),
        "a27_lvl_2000_pure_g9": ("level turner", lambda: level(2000, "pure", 0.9, margin=380, band=300)),
        "a27_lvl_2200_lead13": ("level turner", lambda: level(2200, "lead", 1.0, lead=1.3, margin=420)),
        "a27_lvl_2600_pure_g85": ("level turner", lambda: level(2600, "pure", 0.85, margin=400, band=350)),
        "a27_lvl_1750_lag_g8": ("level turner", lambda: level(1750, "lag", 0.8, margin=320, band=280)),
        "a27_hug_1550_a1100_g9": ("deck-hug", lambda: hug(1550, 1100, 0.9)),
        "a27_hug_2350_a1400_g85": ("deck-hug", lambda: hug(2350, 1400, 0.85)),
    },
    # a28 / a29 added 11-28 02:3x for PX2 CONFIRM (lab/FINALS_PLAN.md PX2; fixed before any PX2 game)
    "a28": {
        "a28_lvl_2450_lag_g9": ("level turner", lambda: level(2450, "lag", 0.9, margin=400, band=300)),
        "a28_lvl_2700_pure_g85": ("level turner", lambda: level(2700, "pure", 0.85, margin=450, band=350)),
        "a28_lvl_2900_lead09": ("level turner", lambda: level(2900, "lead", 1.0, lead=0.9, margin=450)),
        "a28_lvl_3100_lag_g9": ("level turner", lambda: level(3100, "lag", 0.9, margin=500, band=300)),
        "a28_lvl_1500_lead12": ("level turner", lambda: level(1500, "lead", 1.0, lead=1.2, margin=300)),
        "a28_lvl_2050_lag_g85": ("level turner", lambda: level(2050, "lag", 0.85, margin=380, band=300)),
        "a28_hug_2100_a1250_g9": ("deck-hug", lambda: hug(2100, 1250, 0.9)),
        "a28_hug_2800_a1500_g85": ("deck-hug", lambda: hug(2800, 1500, 0.85)),
    },
    "a29": {
        "a29_lvl_2550_pure_g95": ("level turner", lambda: level(2550, "pure", 0.95, margin=420, band=300)),
        "a29_lvl_2750_lead07_g9": ("level turner", lambda: level(2750, "lead", 0.9, lead=0.7, margin=430)),
        "a29_lvl_3000_pure_g9": ("level turner", lambda: level(3000, "pure", 0.9, margin=480, band=350)),
        "a29_lvl_1800_lead10": ("level turner", lambda: level(1800, "lead", 1.0, lead=1.0, margin=350)),
        "a29_lvl_2300_lag_g8": ("level turner", lambda: level(2300, "lag", 0.8, margin=400, band=300)),
        "a29_lvl_1400_pure_g9": ("level turner", lambda: level(1400, "pure", 0.9, margin=300, band=300)),
        "a29_hug_1950_a1350_g85": ("deck-hug", lambda: hug(1950, 1350, 0.85)),
        "a29_hug_2650_a1100_g9": ("deck-hug", lambda: hug(2650, 1100, 0.9)),
    },
}

if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    from aircombat.engine.factory import load_policy
    pool = sys.argv[1]
    out = f"lab/archetypes/{pool}"
    assert not os.path.exists(out), f"{pool} exists - registered, refusing to rebuild"
    os.makedirs(out)
    paths = []
    for name, (cls, mk) in POOLS[pool].items():
        p = f"{out}/{name}.yaml"
        doc = {"agent_name": "".join(w.capitalize() for w in name.split("_")), "selector": mk()}
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(f"# League archetype {cls} - GENERIC opponent type, hand-built from the DSL (11-26, lab/FINALS_PLAN.md "
                    f"XB2 family {pool}, lab/r2_tools/mk_lopool.py). NOT fitted to any replay.\n"
                    + yaml.safe_dump(doc, sort_keys=False, default_flow_style=False))
        load_policy(p)
        paths.append(p)
    with open(f"lab/archetypes/{pool}.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# XB2 low family {pool} (lab/r2_tools/mk_lopool.py)\n" + "\n".join(paths) + "\n")
    print(len(paths))
