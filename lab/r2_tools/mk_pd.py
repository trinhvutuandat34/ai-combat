"""PD: perch-defence vertical yo-yo vs following attackers (lab/FINALS_PLAN.md 11-24 "PD").
  python lab/r2_tools/mk_pd.py [NAME ...]  -> my_agents/_sweep/finals/pd/NAME.yaml (validated with load_policy)

Real 11-24 13:08 scrim vs GH_StR's new attacker: perch defence 0-2 (L 59.9 s / 64.0 s, foe 100 HP). We porpoise
(nose-low break / press_always dive -> deck_guard pull-out at 2-3 kft -> zoom to 213-260 kt -> dive again); the
attacker follows in the vertical and shoots during the pull-out (foe ATA 9-17 deg at 1.5-2 kft; 85-90 % of the damage
in recover_hard_deck, first hits 41.7 s and 60.0 s = 20 deg WEZ opening). Lab proxies: PDA1 adversarial mutants
(os1f_xp19 pdef 97 / 128 W, 31 L mostly 61-80 s with the attacker at 100 HP) and SCAN2 pdef losses (adv_04, adv_12,
vreact_07): same yo-yo at 5-11 kft without the deck (zoom to 180-230 kt, level_descend nose-over, press_always dive at
a foe whose nose is on us). Only pdef_mode changes (mode latches in < 1 s, other scenarios identical by construction).
  pd_a5    deck_guard gentle recovery aim 1,500 -> 500 ft over the foe (= LO lo_a5 in pdef)
  pd_a5s20 pd_a5 + steep-dive recovery aim 4,000 -> 2,000 ft
  pd_pa10  press_always aim 0 -> -1,000 ft (stay under a foe above, less zoom)
  pd_ga35  press_always g_full_ata 20 -> 35 deg (softer pull at small error)
  pd_sg23  stall_guard below 190 -> 230 kcas (leave the zoom earlier)
  pd_ld10  level_descend aim -2,000 -> -1,000 ft (shallower nose-over)
PD2 (after the PD probe traces):
  pd_pa10fa press 1,000 ft under the foe only while he is >= 500 ft above us (new press_low before press_always)
  pd_pa5    press_always aim 0 -> -500 ft (half dose)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from mk_ap import subtree

SRC = "my_agents/_sweep/finals/os1/os1f_xp19.yaml"  # live league build (uploaded 11-23)
OUT = "my_agents/_sweep/finals/pd"


def find(node, name):
    """(action dict, enclosing sequence list or None) of the action called `name` under node"""
    if isinstance(node, list):
        for x in node:
            r = find(x, name)
            if r:
                return r
    elif isinstance(node, dict):
        if node.get("action", {}).get("name") == name if isinstance(node.get("action"), dict) else False:
            return node["action"], None
        if "sequence" in node:
            seq = node["sequence"]
            last = seq[-1] if seq else None
            if isinstance(last, dict) and isinstance(last.get("action"), dict) and last["action"].get("name") == name:
                return last["action"], seq
        for v in node.values():
            r = find(v, name)
            if r:
                return r
    return None


def act(t, name):
    r = find(subtree(t, "pdef_mode"), name)
    assert r, name
    return r


def setp(name, key, old, new):
    def f(t):
        a, _ = act(t, name)
        assert a[key] == old, (name, key, a[key])
        a[key] = new
    return f


def stall(old, new):
    def f(t):
        _, seq = act(t, "stall_guard")
        c = seq[0]["condition"]
        assert c["name"] == "below_fighting_speed" and c["kcas"] == old, c
        c["kcas"] = new
    return f


def both(*fs):
    def f(t):
        for g in fs:
            g(t)
    return f


def press_low(min_ft, aim):
    """PD2: before the press_always leaf, press `aim` ft under a foe that is >= min_ft above us (relative altitude);
    a foe level or below is still pressed at his altitude (press_always unchanged)."""
    def f(t):
        sel = subtree(t, "pdef_mode")
        last = sel[-1]
        a = last.get("action") if isinstance(last, dict) else None
        assert isinstance(a, dict) and a["name"] == "press_always" and a["aim_above_ft"] == 0, last
        low = dict(a, aim_above_ft=aim, name="press_low")
        sel.insert(len(sel) - 1, {"sequence": [{"condition": {"name": "foe_above", "min_ft": min_ft}},
                                               {"action": low}]})
    return f


VARIANTS = {
    "pd_a5": setp("recover_hard_deck_lo", "aim_above_ft", 1500, 500),
    "pd_a5s20": both(setp("recover_hard_deck_lo", "aim_above_ft", 1500, 500),
                     setp("recover_hard_deck", "aim_above_ft", 4000, 2000)),
    "pd_pa10": setp("press_always", "aim_above_ft", 0, -1000),
    "pd_ga35": setp("press_always", "g_full_ata_deg", 20, 35),
    "pd_sg23": stall(190, 230),
    "pd_ld10": setp("level_descend", "aim_above_ft", -2000, -1000),
    # PD2 (FINALS_PLAN 11-24 PD2): pd_pa10's up-flips came with the foe above, its W -> L with the foe level / below
    "pd_pa10fa": press_low(500, -1000),
    "pd_pa5": setp("press_always", "aim_above_ft", 0, -500),
}


def build(name):
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    ref = yaml.safe_load(open(SRC, encoding="utf-8"))
    VARIANTS[name](t)
    t["agent_name"] = name
    # only the pdef_mode subtree may differ
    k = [i for i, (x, y) in enumerate(zip(t["selector"], ref["selector"])) if x != y]
    assert k == [6], k
    assert t.get("doctrine") == ref.get("doctrine")
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: os1f_xp19 + PD perch-defence edit (lab/r2_tools/mk_pd.py)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n in sys.argv[1:] or list(VARIANTS):
        build(n)
