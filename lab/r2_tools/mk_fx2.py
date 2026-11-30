"""FAX2p: perch-defence (pdef_mode = top child 6) mild-sink recovery fix (lab/FINALS_PLAN.md 11-25 07:16 "FAX2p").
  python lab/r2_tools/mk_fx2.py [NAME ...]  -> my_agents/_sweep/finals/fx2/NAME.yaml (on cmb1_a5rl7, validated)

pdef_mode has two deck guards (deck_guard 1,500 ft / 5 s, fast_deck_guard 3,500 ft / 5 s above 520 kcas), each with a
mild-sink _lo branch (inverter(low_altitude 1,000 / 6 s) -> pure, aim foe +1,500, g 0.8) before the steep branch
(aim foe +4,000). Same split as the perch-attack trio that PAT4 fixes.
  fx2_pa   _lo branches also need inverter(nose_far 90)                       (= FAX fax_fa on child 6 only)
  fx2_pnf  fx2_pa + fast_deck_guard without its _lo branch (always steep)     (= PAT4 pat4_nf)
  fx2_pla  fx2_pa + mild-sink test lookahead 6 -> 10 s                         (= PAT4 pat4_la10)
  fx2_psl  fx2_pa + _lo also needs inverter(above_fighting_speed 520)          (= PAT4 pat4_sl)
  fx2_plasl fx2_pla + fx2_psl                                                  (= PAT4 pat4_lasl)
Only top child 6 changes (asserted).
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml

SRC = "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml"
OUT = "my_agents/_sweep/finals/fx2"
NF = {"inverter": {"condition": {"name": "nose_far", "ata_deg": 90}}}


def guards(t):
    """the two pdef guard commits, by name"""
    sel = t["selector"][6]["sequence"][1]["selector"]
    g = {n["commit"]["name"]: n["commit"] for n in sel[:2]}
    assert sorted(g) == ["deck_guard", "fast_deck_guard"], sorted(g)
    return g


def rec_sel(c):
    sel = c["child"]["sequence"][-1]["selector"]
    assert len(sel) == 2 and sel[0]["sequence"][-1]["action"]["name"].endswith("_lo"), sel
    assert sel[0]["sequence"][0]["inverter"]["condition"] == {"name": "low_altitude", "floor_ft": 1000,
                                                              "lookahead_s": 6.0}, sel[0]
    return sel


def edit(t, fix=None):
    g = guards(t)
    sels = [rec_sel(g["deck_guard"]), rec_sel(g["fast_deck_guard"])]
    for sel in sels:
        sel[0]["sequence"].insert(1, copy.deepcopy(NF))
        if fix in ("la", "lasl"):
            sel[0]["sequence"][0]["inverter"]["condition"]["lookahead_s"] = 10.0
        if fix in ("sl", "lasl"):
            sel[0]["sequence"].insert(1, {"inverter": {"condition": {"name": "above_fighting_speed", "kcas": 520}}})
    if fix == "nf":
        del sels[1][0]


VARIANTS = {"fx2_pa": lambda t: edit(t), "fx2_pnf": lambda t: edit(t, "nf"), "fx2_pla": lambda t: edit(t, "la"),
            "fx2_psl": lambda t: edit(t, "sl"), "fx2_plasl": lambda t: edit(t, "lasl")}


def build(name):
    src = yaml.safe_load(open(SRC, encoding="utf-8"))
    t = copy.deepcopy(src)
    VARIANTS[name](t)
    t["agent_name"] = name
    diff = [k for k, (a, b) in enumerate(zip(src["selector"], t["selector"])) if a != b]
    assert diff == [6] and len(src["selector"]) == len(t["selector"]) and src["doctrine"] == t["doctrine"], diff
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: cmb1_a5rl7 + FAX2p perch-defence recovery fix (lab/r2_tools/mk_fx2.py; top child 6 only)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n in sys.argv[1:] or list(VARIANTS):
        build(n)
