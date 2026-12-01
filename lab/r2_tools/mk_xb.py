"""XB: neutral deck-stalemate breaker (lab/FINALS_PLAN.md 11-26 "XB"; design).
  python lab/r2_tools/mk_xb.py [names]  -> my_agents/_sweep/finals/xb/*.yaml (validated)

Real 11-26 Wild_Turkey neutral: 4 / 8 no_contact (0 pts both) in a level Lufbery at 1.1-1.8 kft, we in
recover_hard_deck_lo0 (pure aim 0 at a level foe) for up to 219 s; lab LP0: blo_15 vs its own tree locks the same way
at the deck. XB = blo_15 with ONE change inside neutral_mode's deck_guard: the lo0 branch (foe not > 100 ft below, not
within 6 s of the deck) flies ACTION after elapsed >= T s, else the old lo0. Steep branch, deck_stab, every other
mode unchanged (asserted: only top child 5 differs).
"""
import copy
import os
import sys

import yaml

SRC = "my_agents/_checkpoints/blo_15.yaml"
OUT = "my_agents/_sweep/finals/xb"
P = {"pursuit": "pure", "g_burst": 1.0, "g_full_ata_deg": 20}
CANDS = {  # name: (T s, action)
    "xb_a15": (150, dict(P, aim_above_ft=1500)),
    "xb_a30": (150, dict(P, aim_above_ft=3000)),
    "xb_ld10": (150, dict(P, pursuit="lead", lead_time_s=1.0, aim_above_ft=0)),
    "xb_a15t90": (90, dict(P, aim_above_ft=1500)),
    "xb_s0": (150, dict(P, g_burst=0.0, aim_above_ft=0)),
    "xb_lvl12": (150, dict(P, aim_alt_ft=1200)),
    "xb_lag15": (150, dict(P, pursuit="lag", lag_dist_ft=1500, aim_above_ft=0)),
}


def find_lo0(node):
    """-> the list that holds the lo0 action dict (parent sequence) or None."""
    if isinstance(node, dict):
        for v in node.values():
            r = find_lo0(v)
            if r is not None:
                return r
    elif isinstance(node, list):
        for i, c in enumerate(node):
            if isinstance(c, dict) and c.get("action", {}).get("name") == "recover_hard_deck_lo0":
                return node, i
            r = find_lo0(c)
            if r is not None:
                return r
    return None


def build(name, spec):
    t_s, act = spec
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    base = copy.deepcopy(t)
    top = t["selector"][5]["sequence"]
    assert top[0]["commit"]["name"] == "neutral_mode"
    lst, i = find_lo0(top[1])
    old = lst[i]
    lst[i] = {"selector": [{"sequence": [{"condition": {"name": "elapsed", "min_s": float(t_s)}},
                                         {"action": dict(act, name="xb_break")}]}, old]}
    for k, (a, b) in enumerate(zip(t["selector"], base["selector"])):
        assert k == 5 or a == b, k
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as fo:
        fo.write(f"# {name}: blo_15 + neutral deck-stalemate breaker {spec} (lab/r2_tools/mk_xb.py)\n"
                 + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    return path


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n, s in CANDS.items():
        if not sys.argv[1:] or n in sys.argv[1:]:
            print(build(n, s))
