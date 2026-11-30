"""P2: butterfly pass-2 approach from above (lab/FINALS_PLAN.md 11-24 "P2").
  python lab/r2_tools/mk_p2.py [NAME ...]  -> my_agents/_sweep/finals/p2/NAME.yaml (validated with load_policy)

Real 11-23 butterfly scrims vs strong aimers (The_Chase 0-4, WhoAmI 1-3, Wild_Turkey 1-3): pass 1 is an even trade
in 10 / 12 games (we take 52-64 HP, deal 51-59); pass 2 at 25-30 s decides: we take 24-43 and deal ~0. We arrive
1.5-2.5 kft ABOVE the foe (dEs +2,400-3,500 ft) after bfly level_descend (foe_below 800, 9,000-5,000 ft, aim 2,000 ft
BELOW the foe: -50..-79 deg dive); at 5 kft the nose is 20-25 deg off, the stable head-on law brings it to 7-9 deg by
3.5-4 kft and gun_track then drifts to 10-15 deg in the window. Before 60 s only ATA < 10 deg deals damage, so we
deal 0 while the climbing foe holds 4-10 deg. SCAN2 lab butterfly losses (abt / bfadv / bb / rf) show the same pass 2.

Only bfly_mode level_descend changes (mode latch -> other scenarios identical by construction; level_descend cannot
fire in pass 1, bf_turnin / ho_pure come first there):
  p2_ld7    dive band 9,000-5,000 -> 9,000-7,000 ft (the nose gets 2 kft more to settle on the foe)
  p2_a10    dive aim 2,000 -> 1,000 ft below the foe (smaller error left at 5 kft)
  p2_ld7a10 both
  p2_nold   no level_descend at all (= BFLD bf_nold, 11-23; reference only, it failed the generic dev)
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from mk_ap import subtree

SRC = "my_agents/_sweep/finals/os1/os1f_xp19.yaml"
OUT = "my_agents/_sweep/finals/p2"


def _ld(t):
    lst = subtree(t, "bfly_mode")
    i = [k for k, n in enumerate(lst) if isinstance(n, dict) and "sequence" in n
         and n["sequence"][-1].get("action", {}).get("name") == "level_descend"]
    assert len(i) == 1, i
    s = lst[i[0]]["sequence"]
    assert s[1] == {"condition": {"name": "merged", "range_ft": 9000}}, s[1]
    assert s[2] == {"inverter": {"condition": {"name": "merged", "range_ft": 5000}}}, s[2]
    assert s[3]["action"]["aim_above_ft"] == -2000, s[3]
    return lst, i[0], s


def edit(band=None, aim=None, drop=False):
    def f(t):
        lst, i, s = _ld(t)
        if drop:
            del lst[i]
            return
        if band is not None:
            s[2] = {"inverter": {"condition": {"name": "merged", "range_ft": band}}}
        if aim is not None:
            s[3]["action"]["aim_above_ft"] = aim
    return f


REG2 = {"sequence": [{"condition": {"name": "elapsed", "min_s": 20.0}},
                     {"condition": {"name": "is_head_on", "hca_deg": 120}},
                     {"condition": {"name": "merged", "range_ft": 6500}},
                     {"inverter": {"condition": {"name": "merged", "range_ft": 3000}}},
                     {"condition": {"name": "closing", "min_fps": 600}},
                     {"action": {"pursuit": "pure", "g_burst": 1.0, "g_full_ata_deg": 20, "aim_above_ft": 0,
                                 "name": "ho_reg2"}}]}


def reg2(then=None, modes=("bfly_mode",), min_s=20.0):
    """Pass 2+ (elapsed >= 20 s): every head-on approach 6,500-3,000 ft flies the plain pure regulate law (roll onto
    the error) instead of the stable / lead laws - SCAN2 node traces: stable diverges 5 -> 3 kft on crossing passes."""
    def f(t):
        if then:
            then(t)
        for mode in modes:
            lst = subtree(t, mode)
            i = [k for k, n in enumerate(lst) if isinstance(n, dict) and "sequence" in n
                 and n["sequence"][-1].get("action", {}).get("name") == "ho_pure"]
            assert len(i) == 1, (mode, i)
            node = copy.deepcopy(REG2)
            node["sequence"][0]["condition"]["min_s"] = float(min_s)
            lst.insert(i[0], node)
    return f


def lead_twin(lead, modes=("b2b_c0", "b2b_c1", "b2b_c2", "b2b_c3"), min_s=22.0):
    """PL (FINALS_PLAN 11-24 11:48): pass 2+ (elapsed >= min_s) twin of ho_pure, same conditions, pursuit lead."""
    def f(t):
        for mode in modes:
            lst = subtree(t, mode)
            i = [k for k, n in enumerate(lst) if isinstance(n, dict) and "sequence" in n
                 and n["sequence"][-1].get("action", {}).get("name") == "ho_pure"]
            assert len(i) == 1, (mode, i)
            ho = lst[i[0]]["sequence"]
            a = ho[-1]["action"]
            assert a["pursuit"] == "pure" and "mode" not in a, (mode, a)  # b2b ho_pure = plain pure law
            tw = copy.deepcopy(ho)
            tw[-1]["action"].update(pursuit="lead", lead_time_s=float(lead), name="ho_lead2")
            lst.insert(i[0], {"sequence": [{"condition": {"name": "elapsed", "min_s": float(min_s)}}] + tw})
    return f


def reg2_lead(lead):
    """p2_reg with ho_reg2 flying pursuit lead (PL)."""
    def f(t):
        reg2()(t)
        lst = subtree(t, "bfly_mode")
        i = [k for k, n in enumerate(lst) if isinstance(n, dict) and "sequence" in n
             and n["sequence"][-1].get("action", {}).get("name") == "ho_reg2"]
        assert len(i) == 1, i
        lst[i[0]]["sequence"][-1]["action"].update(pursuit="lead", lead_time_s=float(lead))
    return f


def _reg2_idx(lst):
    i = [k for k, n in enumerate(lst) if isinstance(n, dict) and "sequence" in n
         and n["sequence"][-1].get("action", {}).get("name") == "ho_reg2"]
    assert len(i) == 1, i
    return i[0]


def p3_twin(cond, action):
    """P3 (FINALS_PLAN 11-24 19:53): p2_regld7 + a twin of ho_reg2 right before it with one extra condition and its
    own action (pass-2 approach, bfly_mode only)."""
    def f(t):
        reg2(edit(band=7000))(t)
        lst = subtree(t, "bfly_mode")
        i = _reg2_idx(lst)
        tw = copy.deepcopy(lst[i])
        tw["sequence"].insert(len(tw["sequence"]) - 1, cond)
        tw["sequence"][-1] = {"action": action}
        lst.insert(i, tw)
    return f


def p3_lead(lead):
    """P3: p2_regld7 with ho_reg2 flying pursuit lead (= p2_rl5 on the ld7 band)."""
    def f(t):
        reg2(edit(band=7000))(t)
        lst = subtree(t, "bfly_mode")
        lst[_reg2_idx(lst)]["sequence"][-1]["action"].update(pursuit="lead", lead_time_s=float(lead))
    return f


_ABOVE = {"condition": {"name": "foe_above", "min_ft": 500}}


def p4_split(action, below_ft=300, extra=()):
    """P4 (FINALS_PLAN 11-24 20:04): p2_regld7 + a post-pass-1 turn-around node right before bf_turnin: 10-20 s, nose
    > 100 deg off and the foe >= below_ft below -> fly `action` (nose-low follow instead of the pure vertical pull-up
    that press_always / bf_turnin fly when the foe split-S's after the merge). `extra` = more gate conditions (P4b)."""
    def f(t):
        reg2(edit(band=7000))(t)
        lst = subtree(t, "bfly_mode")
        i = [k for k, n in enumerate(lst) if isinstance(n, dict) and "sequence" in n
             and n["sequence"][-1].get("action", {}).get("name") == "bf_turnin"]
        assert len(i) == 1, i
        lst.insert(i[0], {"sequence": [{"condition": {"name": "elapsed", "min_s": 10.0}},
                                       {"inverter": {"condition": {"name": "elapsed", "min_s": 20.0}}},
                                       {"condition": {"name": "nose_far", "ata_deg": 100}},
                                       {"condition": {"name": "foe_below", "min_ft": below_ft}},
                                       *copy.deepcopy(list(extra)),
                                       {"action": action}]})
    return f


_SD = {"pursuit": "pure", "g_burst": 1.0, "g_full_ata_deg": 20, "aim_above_ft": -3000, "name": "split_down"}
_HO150 = {"condition": {"name": "is_head_on", "hca_deg": 150}}

VARIANTS = {
    "p2_ld7": edit(band=7000),
    "p2_a10": edit(aim=-1000),
    "p2_ld7a10": edit(band=7000, aim=-1000),
    "p2_nold": edit(drop=True),
    "p2_reg": reg2(),
    "p2_regld7": reg2(edit(band=7000)),
    # back_to_back: same law in b2b_c0..c3 after the b2b pass 1 (P1 window 15-18 s, P2 28-39 s in SCAN2 replays)
    "p2b_reg": reg2(modes=("b2b_c0", "b2b_c1", "b2b_c2", "b2b_c3"), min_s=24.0),
    # PL (11-24 11:48): pass-2 lead approach
    "p2b_l5": lead_twin(0.5),
    "p2b_l7": lead_twin(0.7),
    "p2_rl5": reg2_lead(0.5),
    # P3 (11-24 19:53): pass-2 approach plateau on p2_regld7 (BFX scan: below the foe we stop at 10-13 deg)
    "p3_ab2": p3_twin(_ABOVE, {"pursuit": "pure", "g_burst": 1.0, "g_full_ata_deg": 20, "aim_above_ft": 200,
                               "name": "ho_reg2a"}),
    "p3_st": p3_twin(_ABOVE, {"pursuit": "pure", "mode": "stable", "g_burst": 1.0, "aim_above_ft": 0,
                              "name": "ho_reg2s"}),
    "p3_rl5": p3_lead(0.5),
    # P4 (11-24 20:04): post-pass-1 turn-around when the foe goes down after the merge (BFX group B traces)
    "p4_sd": p4_split({"pursuit": "pure", "g_burst": 1.0, "g_full_ata_deg": 20, "aim_above_ft": -3000,
                       "name": "split_down"}),
    "p4_ld": p4_split({"pursuit": "lead", "lead_time_s": 2.0, "g_burst": 1.0, "g_full_ata_deg": 20,
                       "aim_above_ft": 0, "name": "split_lead"}),
    # P4b (11-24 20:16): p4_sd only while HCA >= 150 (the pure vertical split; the p4_sd down-flips were level turns)
    "p4h_sd": p4_split(_SD, extra=(_HO150,)),
}


def build(name, src=SRC, out=OUT, tag=None):
    t = yaml.safe_load(open(src, encoding="utf-8"))
    VARIANTS[name](t)
    t["agent_name"] = tag or name
    os.makedirs(out, exist_ok=True)
    path = f"{out}/{tag or name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {tag or name}: {os.path.basename(src)[:-5]} + P2 butterfly pass-2 approach edit {name} "
                f"(lab/r2_tools/mk_p2.py)\n" + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n in sys.argv[1:] or list(VARIANTS):
        build(n)
