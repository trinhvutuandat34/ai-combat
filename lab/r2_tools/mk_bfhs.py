"""Butterfly head-on: stable mode only while aligned (lab/FINALS_PLAN.md 11-23 "BFHS", HARD1 butterfly pass 2).
  python lab/r2_tools/mk_bfhs.py [X ...]  -> my_agents/_sweep/finals/bfhs/bf_hsX.yaml (validated), X = ATA deg

bfly_mode's two stable head-on nodes (ho_pure HCA 150 at 3-6.5 kft, headon_stable_low foe 800 ft below at 3-5 kft)
fire at any ATA. Stable mode cannot null a large error (no doctrine pull, R4 cycle 52); trace rc3_b2b9 vs mx_12
butterfly 1068954382 blue: pass 2 from a zoom, ho_pure stable at ATA 25 -> 18 -> 17 -> 16 deg while the foe goes
10 -> 1 deg, dead 32.3 s. Change: each stable node gets NOT nose_far X (stable only at ATA <= X); a twin right after
it, same conditions, flies plain pure (g_burst 1.0, g_full_ata_deg 20, aim 0 = b2b ho_pure) when ATA > X.
Only bfly_mode changes (= b2b's ho_skip idea: stable only when aligned).
"""
import copy
import os
import sys

import yaml

SRC = "my_agents/_sweep/finals/rc3/rc3_b2b9.yaml"  # best checkpoint (league pick 11-22)
OUT = "my_agents/_sweep/finals/bfhs"
STABLE = ("ho_pure", "headon_stable_low")


def build(x):
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    top = t["selector"][4]["sequence"]
    assert top[0]["commit"]["name"] == "bfly_mode", top[0]["commit"]["name"]
    sel, out, n = top[1]["selector"], [], 0
    for node in sel:
        act = node.get("sequence", [{}])[-1].get("action", {}) if "sequence" in node else {}
        if act.get("name") not in STABLE:
            out.append(node)
            continue
        assert act.get("mode") == "stable", act
        n += 1
        st = copy.deepcopy(node)
        st["sequence"].insert(-1, {"inverter": {"condition": {"name": "nose_far", "ata_deg": x}}})
        pull = copy.deepcopy(node)
        pull["sequence"][-1]["action"] = {"pursuit": "pure", "g_burst": 1.0, "g_full_ata_deg": 20, "aim_above_ft": 0,
                                          "name": act["name"] + "_pull"}
        out += [st, pull]
    assert n == 2, n
    top[1]["selector"] = out
    name = f"bf_hs{x:g}"
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as fo:
        fo.write(f"# {name}: rc3_b2b9, bfly_mode stable head-on only at ATA <= {x:g} deg, else pure pull"
                 " (lab/r2_tools/mk_bfhs.py)\n" + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for a in sys.argv[1:] or ["10"]:
        build(float(a))
