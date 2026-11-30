"""NX: neutral late low-stalemate X (lab/FINALS_PLAN.md 11-25 NX), own study.
  python lab/r2_tools/mk_nx.py [NAME ...]  -> my_agents/_sweep/finals/nx/NAME.yaml (validated with load_policy)
Residual lab X of lo_a5 (= cmb1_a5rl7 neutral) are level turns at 1.4-2.0 kft where the neutral deck guard
(low_altitude 1,500 ft / 5 s; mild-sink _lo branch: pure, aim +500 ft over the foe, g_burst 0.8, commit 3 s) holds
us ~56 % of the time after 180 s; our ATA never gets inside the 30 deg cone. Only neutral_mode (top child 5) changes;
the steep branch (within 6 s of the 1,000 ft deck: aim +4,000) is never weakened.
  nx_a0    _lo recovery aim 500 -> 0 (deck_stab_lo + hard_deck_lo)
  nx_a0g   nx_a0 + _lo g_burst 0.8 -> 1.0
  nx_l60   new late_lo node before the guards: elapsed >= 60 AND low_altitude(1,500 / 5 s) AND NOT low_altitude(1,000
           / 6 s) AND NOT low_altitude(1,250 now) -> pure, aim 0, g_burst 1.0, g_full_ata 20 (no commit)
  nx_l180  nx_l60 with elapsed >= 180 (30 deg cone only)
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from mk_ap import subtree

SRC = "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml"
OUT = "my_agents/_sweep/finals/nx"
LO = ("recover_deck_stab_lo", "recover_hard_deck_lo")


def _los(t):
    found = []

    def walk(n):
        if isinstance(n, dict):
            a = n.get("action")
            if isinstance(a, dict) and a.get("name") in LO:
                found.append(a)
            for v in n.values():
                walk(v)
        elif isinstance(n, list):
            for v in n:
                walk(v)
    walk(subtree(t, "neutral_mode"))
    assert sorted(a["name"] for a in found) == sorted(LO), found
    return found


def lo_edit(aim=None, g=None):
    def f(t):
        for a in _los(t):
            assert a["aim_above_ft"] == 500 and a["g_burst"] == 0.8, a
            if aim is not None:
                a["aim_above_ft"] = aim
            if g is not None:
                a["g_burst"] = g
    return f


def late(t_s):
    def f(t):
        lst = subtree(t, "neutral_mode")
        k = next(i for i, n in enumerate(lst) if isinstance(n, dict) and n.get("commit", {}).get("name") == "deck_stab")
        lst.insert(k, {"sequence": [
            {"condition": {"name": "elapsed", "min_s": float(t_s)}},
            {"condition": {"name": "low_altitude", "floor_ft": 1500, "lookahead_s": 5.0}},
            {"inverter": {"condition": {"name": "low_altitude", "floor_ft": 1000, "lookahead_s": 6.0}}},
            {"inverter": {"condition": {"name": "low_altitude", "floor_ft": 1250, "lookahead_s": 0.0}}},
            {"action": {"pursuit": "pure", "g_burst": 1.0, "g_full_ata_deg": 20, "aim_above_ft": 0, "name": "late_lo"}}]})
    return f


def split(below):
    """NX2 (after the NX DEV crash read): only deck_guard's hard_deck_lo changes, and only when the foe is NOT more
    than `below` ft under us -> pure aim 0, g 1.0; foe further below -> the old aim +500 / g 0.8 (aim 0 there dives
    at the foe: the 2 NX DEV deck crashes). deck_stab_lo (foe >= 1,000 ft below) is never changed."""
    def f(t):
        for seq, k in _seq_holders(t):  # recover_hard_deck_lo = last item of its sequence (after the steep test)
            old = seq[k]["action"]
            assert old["aim_above_ft"] == 500 and old["g_burst"] == 0.8, old
            new = dict(old, aim_above_ft=0, g_burst=1.0, name="recover_hard_deck_lo0")
            seq[k:k + 1] = [{"selector": [
                {"sequence": [{"inverter": {"condition": {"name": "foe_below", "min_ft": int(below)}}}, {"action": new}]},
                {"action": old}]}]
    return f


def _seq_holders(t):
    out = []

    def walk(n):
        if isinstance(n, dict):
            for v in n.values():
                walk(v)
        elif isinstance(n, list):
            for i, v in enumerate(n):
                if isinstance(v, dict) and isinstance(v.get("action"), dict) and v["action"].get("name") == "recover_hard_deck_lo":
                    out.append((n, i))
                walk(v)
    walk(subtree(t, "neutral_mode"))
    assert len(out) == 1, len(out)
    return out


VARIANTS = {"nx_a0": [lo_edit(aim=0)], "nx_a0g": [lo_edit(aim=0, g=1.0)], "nx_l60": [late(60)], "nx_l180": [late(180)],
            "nx2_b300": [split(300)], "nx2_b100": [split(100)]}

if __name__ == "__main__":
    from aircombat.engine.factory import load_policy
    os.makedirs(OUT, exist_ok=True)
    base = yaml.safe_load(open(SRC, encoding="utf-8"))
    for name in sys.argv[1:] or VARIANTS:
        t = copy.deepcopy(base)
        for e in VARIANTS[name]:
            e(t)
        t["agent_name"] = name
        diff = [i for i, (a, b) in enumerate(zip(base["selector"], t["selector"])) if a != b]
        assert diff == [5] and t.get("doctrine") == base.get("doctrine"), diff
        p = f"{OUT}/{name}.yaml"
        yaml.safe_dump(t, open(p, "w", encoding="utf-8"), sort_keys=False, allow_unicode=True)
        load_policy(p)
        print(p, "ok")
