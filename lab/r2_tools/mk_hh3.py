"""HH3 hold-high mirror-mutant family + HHC candidates (lab/FINALS_PLAN.md 11-27 "HH").
  python lab/r2_tools/mk_hh3.py fam [hh3|hh4|hh5] -> lab/archetypes/<fam>/*.yaml + <fam>.txt (opponents)
  python lab/r2_tools/mk_hh3.py cand  -> my_agents/_sweep/finals/hhc/*.yaml (our candidates)

Real slow-cell b2b (seed % 4 = 1 / 3): our opener after the 2 s extend is press_always = a split-S (inverted, pitch to
-88 deg, -3.5 kft); real foes make a knife-edge level turn, stay 1.3-2.4 kft above, dive late and track us at pass 1
(el error 1-2 deg vs our 5-6 from below). hh1 / hh2 (hand-built) could not aim in the dive (no stable tracking).
HH3 = blo_15 with ONE node in the slow-cell subtrees (top children 1 and 3), after the deck guards and the 2 s extend:
inverter(elapsed T) -> pure pursuit aim A ft above the foe, g_burst G ("hold_high"). Everything else = our own tree
(mirror-mutant opponents, like the mx pools). HHC (our candidates) = the same node, other params.
"""
import copy
import os
import sys

import yaml

SRC = "my_agents/_checkpoints/blo_15.yaml"


def build(t, a_hold, t_hold, g_hold, cells=(1, 3)):
    t = copy.deepcopy(t)
    for k in cells:
        sel = t["selector"][k]["sequence"][1]["selector"]
        i = next(j for j, c in enumerate(sel) if c.get("cooldown", {}).get("name") == "b2b_delay_cd") + 1
        sel.insert(i, {"sequence": [{"inverter": {"condition": {"name": "elapsed", "min_s": float(t_hold)}}},
                                    {"action": {"pursuit": "pure", "g_burst": g_hold, "g_full_ata_deg": 20,
                                                "aim_above_ft": a_hold, "name": "hold_high"}}]})
    return t


FAM = {  # a_hold, t_hold, g_hold (fixed table)
    "hh3_a10_t8_g10": (1000, 8, 1.0), "hh3_a15_t9_g08": (1500, 9, 0.8), "hh3_a05_t7_g10": (500, 7, 1.0),
    "hh3_a20_t10_g07": (2000, 10, 0.7), "hh3_a10_t6_g09": (1000, 6, 0.9), "hh3_a15_t8_g10": (1500, 8, 1.0),
    "hh3_a00_t9_g08": (0, 9, 0.8), "hh3_a25_t7_g09": (2500, 7, 0.9),
}
# held-out tables (fixed before any DEV / GATE game; never used in the design probe)
FAMS = {"hh3": FAM,
        "hh4": {"hh4_a07_t8_g08": (700, 8, 0.8), "hh4_a12_t7_g06": (1200, 7, 0.6), "hh4_a03_t10_g09": (300, 10, 0.9),
                "hh4_a18_t9_g05": (1800, 9, 0.5), "hh4_a05_t6_g07": (500, 6, 0.7), "hh4_a22_t8_g08": (2200, 8, 0.8),
                "hh4_a00_t7_g06": (0, 7, 0.6), "hh4_a10_t11_g10": (1000, 11, 1.0)},
        "hh5": {"hh5_a08_t9_g07": (800, 9, 0.7), "hh5_a14_t8_g09": (1400, 8, 0.9), "hh5_a04_t8_g04": (400, 8, 0.4),
                "hh5_a20_t7_g06": (2000, 7, 0.6), "hh5_a06_t10_g05": (600, 10, 0.5), "hh5_a30_t9_g08": (3000, 9, 0.8),
                "hh5_a02_t6_g09": (200, 6, 0.9), "hh5_a12_t10_g07": (1200, 10, 0.7)},
        "hh6": {"hh6_a09_t7_g07": (900, 7, 0.7), "hh6_a16_t9_g06": (1600, 9, 0.6), "hh6_a01_t8_g08": (100, 8, 0.8),
                "hh6_a24_t8_g05": (2400, 8, 0.5), "hh6_a04_t11_g06": (400, 11, 0.6), "hh6_a13_t6_g10": (1300, 6, 1.0),
                "hh6_a06_t9_g09": (600, 9, 0.9), "hh6_a19_t10_g08": (1900, 10, 0.8)}}
CAND = {"hhc_a0_g05": (0, 9, 0.5), "hhc_a3_g05": (300, 8, 0.5), "hhc_a5_g06": (500, 9, 0.6), "hhc_a10_g04": (1000, 8, 0.4),
        # probe round 2 (11-27 15:45, around hhc_a0_g05; a5 / a10 dropped unplayed after a3 lost -0.73 in c3)
        "hhc_a0_g03": (0, 9, 0.3), "hhc_a0_g07": (0, 9, 0.7), "hhc_a0_g05t6": (0, 6, 0.5), "hhc_a0_g05t12": (0, 12, 0.5),
        "hhc_a0_g05c1": (0, 9, 0.5, (1,))}

if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    from aircombat.engine.factory import load_policy
    base = yaml.safe_load(open(SRC, encoding="utf-8"))
    mode = sys.argv[1]
    fam = sys.argv[2] if len(sys.argv) > 2 else "hh3"
    out = f"lab/archetypes/{fam}" if mode == "fam" else "my_agents/_sweep/finals/hhc"
    if mode == "fam":
        assert not os.path.exists(out), f"{fam} exists - refusing to rebuild"
        FAM = FAMS[fam]
    os.makedirs(out, exist_ok=True)
    paths = []
    for name, spec in (FAM if mode == "fam" else CAND).items():
        t = build(base, *spec)
        for k, (a, b) in enumerate(zip(t["selector"], base["selector"])):
            assert (k in (spec[3] if len(spec) > 3 else (1, 3))) == (a != b), k
        t["agent_name"] = "".join(w.capitalize() for w in name.split("_")) if mode == "fam" else name
        p = f"{out}/{name}.yaml"
        head = (f"# League archetype hold-high mirror mutant (blo_15 + slow-cell hold_high {spec}; lab/r2_tools/mk_hh3.py,"
                " 11-27 HH). Style class, NOT fitted to any replay path.\n" if mode == "fam"
                else f"# {name}: blo_15 + slow-cell b2b hold_high {spec} (lab/r2_tools/mk_hh3.py)\n")
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(head + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
        load_policy(p)
        paths.append(p)
    if mode == "fam":
        with open(f"lab/archetypes/{fam}.txt", "w", encoding="utf-8", newline="\n") as f:
            f.write(f"# {fam} hold-high mirror-mutant family (lab/r2_tools/mk_hh3.py)\n" + "\n".join(paths) + "\n")
    print("\n".join(paths))
