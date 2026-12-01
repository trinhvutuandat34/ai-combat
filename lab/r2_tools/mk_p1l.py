"""Butterfly pass-1 lateral fix (lab/FINALS_PLAN.md 11-26 "P1L").
  python lab/r2_tools/mk_p1l.py  -> my_agents/_sweep/finals/p1l/*.yaml (validated)

Real GH_StR pass 1 (11-25 22:49 s3483118924, body-frame decomposition): ho_pure (mode stable) rolls wings level and
nulls the vertical error, but the lateral error grows -1 -> -9 deg from 4.6 to 3.0 kft; gun_track banks only inside
3 kft. Change: one node in bfly_mode right before ho_reg2 (after gun_track), pass 1 only (elapsed < 20 s), same
head-on gates as ho_pure (HCA >= 150, closing >= 600 fps), range 3 kft .. R, and ONLY when ATA > X (stable is
failing): free-roll pursuit (no stable mode) with the gun-track window. Below X stable keeps flying (cmb1 behaviour).
Base nx2_b100 (= cmb1_a5rl7 + NX2 neutral); only top child 4 (bfly_mode) changes (asserted).
"""
import copy
import os
import sys

import yaml

SRC = "my_agents/_sweep/finals/nx/nx2_b100.yaml"
OUT = "my_agents/_sweep/finals/p1l"
# name: (X deg, R ft, pursuit, lead_time_s, g_full_ata_deg)
CANDS = {
    "p1l_x4r45g20": (4, 4500, "pure", None, 20),
    "p1l_x4r45g35": (4, 4500, "pure", None, 35),
    "p1l_x4r45g50": (4, 4500, "pure", None, 50),
    "p1l_x6r45g35": (6, 4500, "pure", None, 35),
    "p1l_x3r45g35": (3, 4500, "pure", None, 35),
    "p1l_x4r55g35": (4, 5500, "pure", None, 35),
    "p1l_x4r45l05": (4, 4500, "lead", 0.5, 35),
    "p1l_x4r35g35": (4, 3500, "pure", None, 35),
    # P1L-R (11-26 09:13): start the trigger at 4.0 / 4.25 kft (stable still converges at 4.5 kft vs WT 18:07)
    "p1l_x3r40g35": (3, 4000, "pure", None, 35),
    "p1l_x4r40g35": (4, 4000, "pure", None, 35),
    "p1l_x5r40g35": (5, 4000, "pure", None, 35),
    "p1l_x4r42g35": (4, 4250, "pure", None, 35),
    "p1l_x5r42g35": (5, 4250, "pure", None, 35),
}


def node(x, r, pursuit, lead, gf):
    act = {"pursuit": pursuit, "g_burst": 1.0, "g_full_ata_deg": gf, "aim_above_ft": 0, "track_rng_ft": 3000,
           "track_ata_deg": 30, "name": "p1_lat"}
    if lead is not None:
        act["lead_time_s"] = lead
    return {"sequence": [
        {"inverter": {"condition": {"name": "elapsed", "min_s": 20.0}}},
        {"condition": {"name": "is_head_on", "hca_deg": 150}},
        {"condition": {"name": "merged", "range_ft": r}},
        {"inverter": {"condition": {"name": "merged", "range_ft": 3000}}},
        {"condition": {"name": "closing", "min_fps": 600}},
        {"condition": {"name": "nose_far", "ata_deg": x}},
        {"action": act}]}


def build(name, spec):
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    base = copy.deepcopy(t)
    top = t["selector"][4]["sequence"]
    assert top[0]["commit"]["name"] == "bfly_mode", top[0]["commit"]["name"]
    sel = top[1]["selector"]
    names = [n["sequence"][-1].get("action", {}).get("name") if "sequence" in n else None for n in sel]
    i = names.index("ho_reg2")
    assert names[i - 1] == "gun_track", names[i - 1]
    sel.insert(i, node(*spec))
    for k, (a, b) in enumerate(zip(t["selector"], base["selector"])):
        assert k == 4 or a == b, k
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as fo:
        fo.write(f"# {name}: nx2_b100 + bf pass-1 lateral fix {spec} (lab/r2_tools/mk_p1l.py)\n"
                 + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n, s in CANDS.items():
        if not sys.argv[1:] or n in sys.argv[1:]:
            build(n, s)
