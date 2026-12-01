"""Neutral deck recovery with the foe off the nose (lab/FINALS_PLAN.md 11-22 "RX", real LOVEATTACK deck L 11-22).
  python lab/r2_tools/mk_rx.py [NAME ...]  -> my_agents/_sweep/finals/rx/NAME.yaml (validated with load_policy)

Every neutral recovery (deck_guard / deck_stab) is pure pursuit aimed 1,500-4,000 ft over the foe. With the foe abeam
or behind (ATA > 90) that aim point spends the pull on turning toward the foe, not on climbing (real s1917832445:
roll 121 -> 41, pitch only -58 -> -23 in 3.7 s, hard deck 47.9 s; lab lt1800 crash cells, 11-21). extend turns away
from the foe at max thrust with the vertical origin at OUR altitude, so with the foe off the nose most of the pull goes
up. extend is capped at 60 s per game; when it is spent the action fails and the old pure recovery runs (rulebook 10.4).
"""
import copy
import os
import sys

import yaml

SRC = "my_agents/_sweep/finals/rc3/rc3_b2b9.yaml"  # adopted league pick 11-22
OUT = "my_agents/_sweep/finals/rx"


def neutral(t):
    top = t["selector"][5]["sequence"]
    assert top[0]["commit"]["name"] == "neutral_mode", top[0]["commit"]["name"]
    return top[1]["selector"]


def off_nose(ata, act, at=0, extra=(), latch_s=0.0):
    """at 0: before both recoveries; at 1: after the _lo branch (deck >= 6 s away keeps its gentle recovery).
    extra: further gate nodes (conditions / inverters) between nose_far and the action.
    latch_s > 0: wrap the gated branch in its own commit, so the gate is an ENTRY test (the inner selector of
    deck_guard is re-ticked every tick; without a latch the action stops as soon as a gate flickers)."""
    def f(t):
        n = 0
        for x in neutral(t):
            c = x.get("commit", {})
            if c.get("name") not in ("deck_guard", "deck_stab"):
                continue
            inner = next(s["selector"] for s in c["child"]["sequence"] if "selector" in s)
            assert len(inner) == 2 and "sequence" in inner[0] and "action" in inner[1], inner
            gate = [{"condition": {"name": "nose_far", "ata_deg": ata}}] + copy.deepcopy(list(extra))
            node = {"sequence": gate + [{"action": dict(act)}]}
            if latch_s:
                node = {"commit": {"name": c["name"] + "_up", "duration_s": latch_s, "cooldown_s": 0.0, "child": node}}
            inner.insert(at, node)
            n += 1
        assert n == 2, n
    return f


UP = {"pursuit": "pure", "g_burst": 0.8, "aim_alt_ft": 30000, "name": "recover_up"}
NOT_ABOVE = {"inverter": {"condition": {"name": "foe_above", "min_ft": 0}}}
EADV = {"condition": {"name": "energy_advantage", "min_ft": 0}}
NOT_MERGED = {"inverter": {"condition": {"name": "merged", "range_ft": 1500}}}

VARIANTS = {
    # design probe 11-22: extend rolls through inverted while pulling (roll 107 -> -160, pitch -16 -> -69) -> worse
    "rx_ext30": [off_nose(90, {"pursuit": "extend", "g_burst": 0.8, "aim_above_ft": 3000, "name": "recover_ext"})],
    # aim point near the zenith (aim_alt_ft max 30,000): elevation ~84 deg at 3 kft range whatever the foe azimuth ->
    # the lift vector stays near vertical = a straight pull-up instead of a turn toward the abeam foe
    "rx_up": [off_nose(90, {"pursuit": "pure", "g_burst": 0.8, "aim_alt_ft": 30000, "name": "recover_up"})],
    "rx_upu": [off_nose(90, {"pursuit": "pure", "g_burst": 0.8, "aim_alt_ft": 30000, "name": "recover_up"}, at=1)],
    # RX2 (11-22, after the RX dev verdict): rx_up beat level low turners (the vertical breaks the flat-turn stalemate)
    # but lost right after merges with the foe above / climbing (the zenith pull leaves the nose off a foe coming over
    # the top) and to the deck-hugger. Relative gates only, no tuned numbers: foe not above us (alt_gap <= 0) /
    # + our specific-energy lead.
    "rx_upb": [off_nose(90, UP, extra=[NOT_ABOVE])],
    "rx_upbe": [off_nose(90, UP, extra=[NOT_ABOVE, EADV])],
    # rx_upb cut the pull after ~1 s (foe draws level mid-pull) -> entry latch = deck_guard's own 3 s
    "rx_upbL": [off_nose(90, UP, extra=[NOT_ABOVE], latch_s=3.0)],
    # most losing pulls started right after a merge (range < 1,500 ft = DSL default, foe pulling up over us)
    "rx_upm": [off_nose(90, UP, extra=[NOT_MERGED])],
}


def build(name):
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    for f in VARIANTS[name]:
        f(t)
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as fo:
        fo.write(f"# {name}: rc3_b2b9 + neutral off-nose deck recovery (lab/r2_tools/mk_rx.py)\n"
                 + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n in sys.argv[1:] or list(VARIANTS):
        build(n)
