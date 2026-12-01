"""DGF: neutral deck-guard firing window (lab/FINALS_PLAN.md 11-27 "DGF"; design).
  python lab/r2_tools/mk_dgf.py [names]  -> my_agents/_sweep/finals/dgf/*.yaml (validated)

Real 11-26 The_Chase neutral (2 of 3 files): low head-on pass at 65 s, foe 270-330 ft below us at 1.5-1.9 kft;
deck_guard (5 s to 1,500 ft) fires mid-pass and its foe-below branch recover_hard_deck_lo (pure, aim 500 ft above the
foe, g 0.8) lifts our nose: our ATA 19-28 vs foe 8-13 -> we take 76-94 HP in 2.6 s (1 L, 1 W at 24 HP).
DGF = blo_15 with ONE change: inside neutral_mode deck_guard, the recover_hard_deck_lo action becomes
selector[sequence[GATE conditions, gun_track-like action dg_fire], old action]. The steep branch (within 6 s of
1,000 ft), lo0, deck_stab, fast_deck_guard and every other mode are unchanged (asserted: only top child 5 differs).
"""
import copy
import os
import sys

import yaml

SRC = "my_agents/_checkpoints/blo_15.yaml"
OUT = "my_agents/_sweep/finals/dgf"
FIRE = {"pursuit": "pure", "g_burst": 1.0, "g_full_ata_deg": 20, "aim_above_ft": 0, "track_rng_ft": 3000,
        "track_ata_deg": 30, "name": "dg_fire"}
ENV = lambda r, a: {"condition": {"name": "in_gun_envelope", "range_ft": r, "ata_deg": a}}
HO = {"condition": {"name": "is_head_on", "hca_deg": 120}}
CANDS = {  # name: gate conditions
    "dgf_r30": [ENV(3000, 30)],
    "dgf_r40": [ENV(4000, 30)],
    "dgf_r40a20": [ENV(4000, 20)],
    "dgf_ho40": [HO, ENV(4000, 30)],
}


def find(node, nm):
    """-> (parent list, index) of the first action dict named nm."""
    if isinstance(node, dict):
        for v in node.values():
            r = find(v, nm)
            if r is not None:
                return r
    elif isinstance(node, list):
        for i, c in enumerate(node):
            if isinstance(c, dict) and c.get("action", {}).get("name") == nm:
                return node, i
            r = find(c, nm)
            if r is not None:
                return r
    return None


def build(name, gate):
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    base = copy.deepcopy(t)
    top = t["selector"][5]["sequence"]
    assert top[0]["commit"]["name"] == "neutral_mode"
    dg = next(c for c in top[1]["selector"] if c.get("commit", {}).get("name") == "deck_guard")
    lst, i = find(dg, "recover_hard_deck_lo")
    old = lst[i]
    assert old["action"]["aim_above_ft"] == 500, old
    lst[i] = {"selector": [{"sequence": copy.deepcopy(gate) + [{"action": dict(FIRE)}]}, old]}
    for k, (a, b) in enumerate(zip(t["selector"], base["selector"])):
        assert k == 5 or a == b, k
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as fo:
        fo.write(f"# {name}: blo_15 + neutral deck-guard firing window {gate} (lab/r2_tools/mk_dgf.py)\n"
                 + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    return path


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n, g in CANDS.items():
        if not sys.argv[1:] or n in sys.argv[1:]:
            print(build(n, g))
