"""PAT: perch-ATTACK deck trap (lab/FINALS_PLAN.md 11-24 22:55 "PAT", user "Yes, after PDT").
  python lab/r2_tools/mk_pat.py [NAME ...]           -> my_agents/_sweep/finals/pat/NAME.yaml (on cmb1_a5rl7)
  python lab/r2_tools/mk_pat.py --on BASE.yaml NAME  -> my_agents/_sweep/finals/pat/<BASE stem>_<NAME>.yaml (combo)

The DEFAULT tree = top-level children 7-23 (used only when no mode latches = perch attack). Its deck guards are the old
single-branch ones (low_altitude 2,500 ft / 2.5 s, recovery aim +4,000 ft). Real 11-24 GH_StR perch attack loss: their
split-S drags us low, the guard fires every ~18 s and climbs us slow; they kill us after the 180 s cone opens.
  pat_lo    children 7-9 <- the neutral_mode guard trio of cmb1_a5rl7 (1,500 ft / 5 s, mild-sink _lo aim 500/500/1,500)
  pat_lo15  pat_lo with deck_stab_lo / hard_deck_lo aim 1,500
  pat_losh  pat_lo + press_shallow before press_always (= the PDT sh gate)
PAT2 (pat_lo closed at the PAT probe, dn 3 > 1):
  pat_fa    pat_lo + the _lo branch also needs inverter(nose_far 90) (foe within 90 deg of the nose)
  pat_fag   pat_fa + _lo actions g_burst 1.0 (full turn power while the deck is not imminent)
  pat_fash  pat_fa + press_shallow
Only top-level children >= 7 change; the steep branch (aim 4,000) is kept.
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from mk_ap import subtree

SRC = "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml"
OUT = "my_agents/_sweep/finals/pat"
LOWGATE = [{"condition": {"name": "foe_below", "min_ft": 500}},
           {"condition": {"name": "low_altitude", "floor_ft": 2500, "lookahead_s": 8.0}}]
PRESS = {"action": {"pursuit": "pure", "g_burst": 1.0, "g_full_ata_deg": 20, "aim_above_ft": 0, "name": "press_always"}}


def lo(t, aim=None):
    sel, neu = t["selector"], subtree(t, "neutral_mode")
    trio = copy.deepcopy(neu[:3])
    assert [n["commit"]["name"] for n in trio] == ["deck_stab", "deck_guard", "fast_deck_guard"]
    assert [sel[i]["commit"]["name"] for i in (7, 8, 9)] == ["deck_stab", "deck_guard", "fast_deck_guard"]
    if aim is not None:
        for n in trio[:2]:
            a = n["commit"]["child"]["sequence"][-1]["selector"][0]["sequence"][1]["action"]
            assert a["name"].endswith("_lo") and a["aim_above_ft"] == 500, a
            a["aim_above_ft"] = aim
    sel[7:10] = trio


def shallow(t):
    sel = t["selector"]
    assert sel[-1] == PRESS, sel[-1]
    sel.insert(len(sel) - 1, {"sequence": copy.deepcopy(LOWGATE) + [
        {"action": {"pursuit": "pure", "g_burst": 1.0, "g_full_ata_deg": 20, "aim_above_ft": 1000,
                    "name": "press_shallow"}}]})


def losh(t):
    lo(t)
    shallow(t)


NF = {"inverter": {"condition": {"name": "nose_far", "ata_deg": 90}}}


def fa(t, g=None):
    """PAT2: pat_lo, but the mild-sink _lo branch only while the foe is within 90 deg of our nose (else the steep
    +4,000 branch). Real cause of the pat_lo deck_13 crash: _lo pure pursuit of a foe BEHIND us at 2.8 kft."""
    lo(t)
    for n in t["selector"][7:10]:
        s = n["commit"]["child"]["sequence"][-1]["selector"][0]["sequence"]
        assert s[0]["inverter"]["condition"]["name"] == "low_altitude" and s[-1]["action"]["name"].endswith("_lo"), s
        s.insert(1, copy.deepcopy(NF))
        if g is not None:
            s[-1]["action"]["g_burst"] = g


def steep(t, g=None, kcas=None):
    """PAT3: the steep recovery branches of children 7-9 (aim +4,000) pull at g_burst g; fast_deck_guard's speed gate
    (above_fighting_speed 520) -> kcas. Traced PAT2 crashes: -80 deg / 514 kcas, plain guard fires at 5 kft, 0.8 g pull
    too slow; the fast guard (3,500 ft / 5 s) never fires below 520 kcas."""
    sel = t["selector"]
    for n in sel[7:10]:
        a = n["commit"]["child"]["sequence"][-1]["selector"][-1]["action"]
        assert a["aim_above_ft"] == 4000 and not a["name"].endswith("_lo"), a
        if g is not None:
            a["g_burst"] = g
    if kcas is not None:
        c = sel[9]["commit"]
        assert c["name"] == "fast_deck_guard"
        sp = c["child"]["sequence"][1]["condition"]
        assert sp == {"name": "above_fighting_speed", "kcas": 520}, sp
        sp["kcas"] = kcas


def trio_sel(t):
    """the recovery selectors of children 7-9: [_lo sequence, steep action]"""
    out = []
    for n in t["selector"][7:10]:
        sel = n["commit"]["child"]["sequence"][-1]["selector"]
        assert len(sel) == 2 and sel[0]["sequence"][-1]["action"]["name"].endswith("_lo"), sel
        out.append(sel)
    return out


def nofastlo(t):
    """PAT4: fast_deck_guard (child 9, > 520 kcas) always takes the steep branch (traced: its _lo branch chased a
    vertical diver for 1 s at 610 kcas / 7.9 kft, aim = foe +1,500 ft = below us)"""
    sel = trio_sel(t)[2]
    del sel[0]


def la(t, s_):
    """PAT4: the mild-sink test inverter(low_altitude 1,000 / 6 s) of children 7-9 -> lookahead s_ (fast steep dives fail
    it sooner; level sink is unchanged)"""
    for sel in trio_sel(t):
        c = sel[0]["sequence"][0]["inverter"]["condition"]
        assert c == {"name": "low_altitude", "floor_ft": 1000, "lookahead_s": 6.0}, c
        c["lookahead_s"] = s_


def slowlo(t, kcas=520):
    """PAT4: the _lo branch of children 7-9 also needs inverter(above_fighting_speed kcas)"""
    for sel in trio_sel(t):
        sel[0]["sequence"].insert(1, {"inverter": {"condition": {"name": "above_fighting_speed", "kcas": kcas}}})


def nostable(t):
    """PAT4: deck_stab steep action without mode stable"""
    n = t["selector"][7]["commit"]
    assert n["name"] == "deck_stab"
    a = n["child"]["sequence"][-1]["selector"][-1]["action"]
    assert a["name"] == "recover_deck_stab" and a.pop("mode") == "stable", a


VARIANTS = {"pat_lo": lo, "pat_lo15": lambda t: lo(t, 1500), "pat_losh": losh,
            # PAT2 (lab/FINALS_PLAN.md 11-24 23:53 "PAT2")
            "pat_fa": fa, "pat_fag": lambda t: fa(t, 1.0), "pat_fash": lambda t: (fa(t), shallow(t)),
            # PAT3 (lab/FINALS_PLAN.md 11-25 05:50 "PAT3") = pat_fag + steep-branch fix
            "pat3_g": lambda t: (fa(t, 1.0), steep(t, g=1.0)), "pat3_s": lambda t: (fa(t, 1.0), steep(t, kcas=450)),
            "pat3_gs": lambda t: (fa(t, 1.0), steep(t, g=1.0, kcas=450)),
            # PAT4 micro (lab/FINALS_PLAN.md 11-25 07:40 "PAT4") = pat_fag + mild-sink gate fix (design-data tests)
            "pat4_nf": lambda t: (fa(t, 1.0), nofastlo(t)), "pat4_la10": lambda t: (fa(t, 1.0), la(t, 10.0)),
            "pat4_sl": lambda t: (fa(t, 1.0), slowlo(t)), "pat4_nfns": lambda t: (fa(t, 1.0), nofastlo(t), nostable(t)),
            "pat4_lasl": lambda t: (fa(t, 1.0), la(t, 10.0), slowlo(t))}


def build(name, src_path=SRC, out_name=None):
    src = yaml.safe_load(open(src_path, encoding="utf-8"))
    t = copy.deepcopy(src)
    VARIANTS[name](t)
    out_name = out_name or name
    t["agent_name"] = out_name
    # children 0-6 (all mode subtrees) must be untouched; only the default tree (>= 7) may differ
    assert src["selector"][:7] == t["selector"][:7] and src["doctrine"] == t["doctrine"]
    assert t["selector"][7:] != src["selector"][7:]
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{out_name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {out_name}: {os.path.basename(src_path)[:-5]} + PAT perch-attack deck-trap edit {name} "
                f"(lab/r2_tools/mk_pat.py; top-level children >= 7 only)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)
    return path


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    a = sys.argv[1:]
    if a[:1] == ["--on"]:
        base, name = a[1], a[2]
        build(name, base, f"{os.path.basename(base)[:-5]}_{name.split('_', 1)[1]}")
    else:
        for n in a or list(VARIANTS):
            build(n)
