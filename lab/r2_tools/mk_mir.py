"""Own-tree variant opponent pools for neutral stalemate tests (lab/FINALS_PLAN.md 11-26 XB).
  python lab/r2_tools/mk_mir.py m25|m26|m27  -> lab/archetypes/<pool>/*.yaml + <pool>.txt (refuses to rebuild)

GENERIC opponent type: our own published-style tree (blo_15) with its neutral mode re-tuned - deck guard floor, lo0
aim, press aim / pursuit, one_circle_slow aim, optional climb opener. Mirror-like trees lock into deck Lufbery
stalemates with us (LP0), the real Wild_Turkey pattern. Values differ between pools (m25 DEV, m26 GATE, m27 FINAL -
build m27 only after the GATE read). NOT fitted to any replay.
"""
import copy
import os
import sys

import yaml

SRC = "my_agents/_checkpoints/blo_15.yaml"
POOLS = {
    "m25": {
        "m25_f17": dict(floor=1700),
        "m25_f20_lo3": dict(floor=2000, lo0_aim=300),
        "m25_f15_op6": dict(open=(6, 2000)),
        "m25_f18_pa3": dict(floor=1800, press_aim=300),
        "m25_f15_lo3": dict(lo0_aim=300),
        "m25_f22_ld5": dict(floor=2200, press_lead=0.5),
        "m25_f16_oc3": dict(floor=1600, ocs_aim=300),
        "m25_f19_op10": dict(floor=1900, open=(10, 4000)),
    },
    "m26": {
        "m26_f165": dict(floor=1650),
        "m26_f21_lo2": dict(floor=2100, lo0_aim=200),
        "m26_f15_op4": dict(open=(4, 3500)),
        "m26_f25_pa2": dict(floor=2500, press_aim=200),
        "m26_f15_lom2": dict(lo0_aim=-200),
        "m26_f185_ld8": dict(floor=1850, press_lead=0.8),
        "m26_f175_oc0": dict(floor=1750, ocs_aim=0),
        "m26_f23_op9": dict(floor=2300, open=(9, 2500)),
    },
    "m27": {
        "m27_f155": dict(floor=1550),
        "m27_f195_lo4": dict(floor=1950, lo0_aim=400),
        "m27_f15_op7": dict(open=(7, 4500)),
        "m27_f27_pa1": dict(floor=2700, press_aim=100),
        "m27_f15_lom4": dict(lo0_aim=-400),
        "m27_f205_ld3": dict(floor=2050, press_lead=0.3),
        "m27_f135_oc5": dict(floor=1350, ocs_aim=500),
        "m27_f24_op11": dict(floor=2400, open=(11, 3000)),
    },
}


def walk(node, fn):
    if isinstance(node, dict):
        fn(node)
        for v in node.values():
            walk(v, fn)
    elif isinstance(node, list):
        for c in node:
            walk(c, fn)


def build(pool, name, spec):
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    base = copy.deepcopy(t)
    top = t["selector"][5]["sequence"]
    assert top[0]["commit"]["name"] == "neutral_mode"
    sel = top[1]["selector"]

    def fn(d):
        c = d.get("condition")
        if isinstance(c, dict) and c.get("name") == "low_altitude" and c.get("floor_ft") == 1500 and "floor" in spec:
            c["floor_ft"] = spec["floor"]
        a = d.get("action")
        if not isinstance(a, dict):
            return
        if a.get("name") == "recover_hard_deck_lo0" and "lo0_aim" in spec:
            a["aim_above_ft"] = spec["lo0_aim"]
        if a.get("name") == "press_always":
            if "press_aim" in spec:
                a["aim_above_ft"] = spec["press_aim"]
            if "press_lead" in spec:
                a["pursuit"], a["lead_time_s"] = "lead", spec["press_lead"]
        if a.get("name") == "one_circle_slow" and "ocs_aim" in spec:
            a["aim_above_ft"] = spec["ocs_aim"]
    walk(sel, fn)
    if "open" in spec:
        tt, aa = spec["open"]
        k = next(i for i, c in enumerate(sel) if c.get("sequence", [{}])[-1].get("action", {}).get("name") == "stall_guard")
        sel.insert(k + 1, {"sequence": [{"inverter": {"condition": {"name": "elapsed", "min_s": float(tt)}}},
                                        {"action": {"pursuit": "pure", "g_burst": 1.0, "g_full_ata_deg": 20,
                                                    "aim_above_ft": aa, "name": "mir_open"}}]})
    assert t != base, name
    for k, (a, b) in enumerate(zip(t["selector"], base["selector"])):
        assert k == 5 or a == b, k
    t["agent_name"] = "".join(w.capitalize() for w in name.split("_"))
    path = f"lab/archetypes/{pool}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as fo:
        fo.write(f"# League archetype own-tree variant - GENERIC opponent type (11-26, lab/FINALS_PLAN.md XB, "
                 f"lab/r2_tools/mk_mir.py {pool}): blo_15 neutral re-tuned {spec}. NOT fitted to any replay.\n"
                 + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    return path


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    pool = sys.argv[1]
    assert not os.path.exists(f"lab/archetypes/{pool}"), f"{pool} exists - registered, refusing to rebuild"
    os.makedirs(f"lab/archetypes/{pool}")
    paths = [build(pool, n, s) for n, s in POOLS[pool].items()]
    with open(f"lab/archetypes/{pool}.txt", "w", encoding="utf-8", newline="\n") as fo:
        fo.write(f"# own-tree variant pool {pool} (lab/r2_tools/mk_mir.py)\n" + "\n".join(paths) + "\n")
    print(*paths, sep="\n")
