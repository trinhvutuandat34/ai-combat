"""PDT: perch-defence deck trap (lab/FINALS_PLAN.md 11-24 "PDT", user "start it" after the 11-24 GH_StR scrim read).
  python lab/r2_tools/mk_pdt.py [NAME ...]  -> my_agents/_sweep/finals/pdt/NAME.yaml (validated with load_policy)

Real 11-24 13:07 GH_StR perch scrims (pdef s4103905860 L 59.9, s3138421709 L 64.0): the attacker parks LOW (2-3.5 kft)
below us. Our pdef press_always (pure, aim at the foe) and def_break_lag (lag, aim 2,000 ft BELOW the foe) dive us at
-40..-65 deg from 4 kft toward the deck; deck_guard (low_altitude 1,500 ft / 5 s, commit 3 s) then pulls up (aim 4,000 /
1,500 ft over the foe), def_break_lag climbs us slow (225-260 kt), press_always dives again. Both kills land inside
recover_hard_deck (90.3 / 85.0 HP) at the foe's ATA 7-16 deg, range 1.5-2 kft. Lab families with the same generic style:
LO a14 / a15 deck-hug + level turners (mk_lofam.py, NOT replay-fitted).

Only pdef_mode (top-level child 6) changes; mode latches hold 300 s from < 1 s -> other scenarios identical by
construction. Built on cmb1_a5rl7 (= os1f_xp19 in pdef). The steep deck branch (aim 4,000) is never weakened:
  pdt_a5   pdef deck_guard _lo recovery aim 1,500 -> 500 ft over the foe (= lo_a5 in pdef)
  pdt_sh   before press_always: foe >= 500 ft below AND low_altitude(2,500 ft, 8 s) -> pure, aim 1,000 ft over the foe
           (press_shallow: level / shallow pursuit instead of the dive at a low foe)
  pdt_shb  pdt_sh + before def_break_lag: same gate + is_defensive 120 + nose_far 120 -> the break with aim 0 instead of
           -2,000 (def_break_lvl)
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from mk_ap import subtree

SRC = "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml"
OUT = "my_agents/_sweep/finals/pdt"
TRIG = {"name": "low_altitude", "floor_ft": 1500, "lookahead_s": 5.0}
STEEP = {"inverter": {"condition": {"name": "low_altitude", "floor_ft": 1000, "lookahead_s": 6.0}}}
LOWGATE = [{"condition": {"name": "foe_below", "min_ft": 500}},
           {"condition": {"name": "low_altitude", "floor_ft": 2500, "lookahead_s": 8.0}}]


def _idx(lst, name):
    i = [k for k, n in enumerate(lst) if isinstance(n, dict) and "sequence" in n
         and n["sequence"][-1].get("action", {}).get("name") == name]
    assert len(i) == 1, (name, i)
    return i[0]


def a5(t):
    lst = subtree(t, "pdef_mode")
    c = lst[0]["commit"]
    assert c["name"] == "deck_guard", c["name"]
    s = c["child"]["sequence"]
    assert s[0] == {"condition": TRIG}, s[0]
    sel = s[-1]["selector"]
    assert len(sel) == 2 and sel[0]["sequence"][0] == STEEP, sel
    lo, hi = sel[0]["sequence"][1]["action"], sel[1]["action"]
    assert lo["name"] == "recover_hard_deck_lo" and lo["aim_above_ft"] == 1500 and hi["aim_above_ft"] == 4000
    lo["aim_above_ft"] = 500


def sh(t):
    lst = subtree(t, "pdef_mode")
    assert lst[-1] == {"action": {"pursuit": "pure", "g_burst": 1.0, "g_full_ata_deg": 20, "aim_above_ft": 0,
                                  "name": "press_always"}}, lst[-1]
    lst.insert(len(lst) - 1, {"sequence": copy.deepcopy(LOWGATE) + [
        {"action": {"pursuit": "pure", "g_burst": 1.0, "g_full_ata_deg": 20, "aim_above_ft": 1000,
                    "name": "press_shallow"}}]})


def shb(t):
    sh(t)
    lst = subtree(t, "pdef_mode")
    i = _idx(lst, "def_break_lag")
    s = copy.deepcopy(lst[i]["sequence"])
    assert s[-1]["action"]["aim_above_ft"] == -2000, s[-1]
    s[-1]["action"].update(aim_above_ft=0, name="def_break_lvl")
    lst.insert(i, {"sequence": s[:-1] + copy.deepcopy(LOWGATE) + [s[-1]]})


VARIANTS = {"pdt_a5": a5, "pdt_sh": sh, "pdt_shb": shb}


def build(name):
    src = yaml.safe_load(open(SRC, encoding="utf-8"))
    t = copy.deepcopy(src)
    VARIANTS[name](t)
    t["agent_name"] = name
    # only top-level child 6 (pdef_mode) may differ from the source
    diff = [k for k, (a, b) in enumerate(zip(src["selector"], t["selector"])) if a != b]
    assert diff == [6] and len(src["selector"]) == len(t["selector"]) and src["doctrine"] == t["doctrine"], diff
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: cmb1_a5rl7 + PDT perch-defence deck-trap edit (lab/r2_tools/mk_pdt.py; top-level child 6 only)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n in sys.argv[1:] or list(VARIANTS):
        build(n)
