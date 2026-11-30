"""Butterfly low-fight deck guard (lab/FINALS_PLAN.md 11-26 "BLO").
  python lab/r2_tools/mk_blo.py [names]  -> my_agents/_sweep/finals/blo/*.yaml (validated)

Real GH_StR butterfly 11-25 22:49 / 23:43 (live cmb1 bf = nx2_b100 bf): 4 of 6 games end in a low turn fight at
2-5 kft after 140 s; we lose 4 (191-279 s). Our yaw = theirs (19-20 deg/s), they are 25-50 kt faster, their ATA ~30 deg
better, and we spend 16-18 % of the fight in recover_hard_deck. bfly_mode still has the pre-DK guard
(low_altitude 2,500 ft / 2.5 s -> 3 s commit aiming 4,000 ft over the foe), the R2 exploit fixed in neutral by DK
(1,500 ft / 5 s, split) and LO (lo_a5, _lo aim 500). Change: bfly_mode's three guards (deck_stab, deck_guard,
fast_deck_guard) only. Base nx2_b100; only top child 4 (bfly_mode) changes (asserted).
  blo_n  : neutral_mode's three guards copied exactly (incl. NX2 _lo0 + lo_a5 _lo 500)
  blo_a5 : same without the NX2 _lo0 branch (_lo aim 500 always)
  blo_15 : same structure with _lo aim 1,500 and no _lo0 (DK-era neutral guard, more conservative)
"""
import copy
import os
import sys

import yaml

SRC = "my_agents/_sweep/finals/nx/nx2_b100.yaml"
OUT = "my_agents/_sweep/finals/blo"
GUARDS = ("deck_stab", "deck_guard", "fast_deck_guard")
CANDS = ("blo_n", "blo_a5", "blo_15")


def mode_sel(t, k, name):
    top = t["selector"][k]["sequence"]
    assert top[0]["commit"]["name"] == name, top[0]["commit"]["name"]
    return top[1]["selector"]


def walk(n, f):
    if isinstance(n, dict):
        f(n)
        for v in n.values():
            walk(v, f)
    elif isinstance(n, list):
        for v in n:
            walk(v, f)


def drop_lo0(g):
    """Replace the NX2 selector (lo0 | _lo) by its _lo action."""
    def f(n):
        for key in ("sequence", "selector"):
            lst = n.get(key)
            if not isinstance(lst, list):
                continue
            for i, c in enumerate(lst):
                s = c.get("selector") if isinstance(c, dict) else None
                if s and any(x.get("sequence", [{}])[-1].get("action", {}).get("name") == "recover_hard_deck_lo0"
                             for x in s if isinstance(x, dict)):
                    lo = [x for x in s if x.get("action", {}).get("name") == "recover_hard_deck_lo"]
                    assert len(lo) == 1
                    lst[i] = lo[0]
    walk(g, f)


def build(name):
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    base = copy.deepcopy(t)
    bf, ne = mode_sel(t, 4, "bfly_mode"), mode_sel(t, 5, "neutral_mode")
    for s in (bf, ne):
        assert [c["commit"]["name"] for c in s[:3]] == list(GUARDS), [c.get("commit", {}).get("name") for c in s[:3]]
    new = copy.deepcopy(ne[:3])
    if name in ("blo_a5", "blo_15"):
        drop_lo0(new)
    if name == "blo_15":
        def f(n):
            if n.get("name") in ("recover_deck_stab_lo", "recover_hard_deck_lo"):
                n["aim_above_ft"] = 1500
        walk(new, f)
    names = []
    walk(new, lambda n: names.append((n["name"], n.get("aim_above_ft"))) if "pursuit" in n else None)
    bf[:3] = new
    for k, (a, b) in enumerate(zip(t["selector"], base["selector"])):
        assert k == 4 or a == b, k
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as fo:
        fo.write(f"# {name}: nx2_b100 + bfly_mode deck guards {names} (lab/r2_tools/mk_blo.py)\n"
                 + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path, names)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n in CANDS:
        if not sys.argv[1:] or n in sys.argv[1:]:
            build(n)
