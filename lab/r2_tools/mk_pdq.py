"""PDT3: perch-defence structural screen vs low pressers (lab/FINALS_PLAN.md 11-24 23:33 "PDT3").
  python lab/r2_tools/mk_pdq.py [qNN ...]  -> my_agents/_sweep/finals/pdt/pdq_NN.yaml (validated with load_policy)
Every variant = cmb1_a5rl7 with pdef_mode (top child 6) edited; see the plan entry for the list.
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from mk_ap import subtree
from mk_pdt import a5

SRC = "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml"
OUT = "my_agents/_sweep/finals/pdt"


def pd(t):
    return subtree(t, "pdef_mode")


def node(t, name):
    """index + action dict of the plain sequence node whose last action is `name` (or a commit wrapping it)"""
    lst = pd(t)
    hits = []
    for i, n in enumerate(lst):
        s = n["commit"]["child"]["sequence"] if "commit" in n else n.get("sequence")
        if s and isinstance(s[-1], dict) and s[-1].get("action", {}).get("name") == name:
            hits.append((i, s))
        elif "action" in n and n["action"].get("name") == name:
            hits.append((i, [n]))
    assert len(hits) == 1, (name, len(hits))
    i, s = hits[0]
    return i, s, s[-1]["action"]


def setv(name, **kv):
    def f(t):
        a = node(t, name)[2]
        for k, v in kv.items():
            assert k in a, (name, k, a)
            a[k] = v
    return f


def floor_twin(name, h, extra=()):
    """before `name`: a copy gated by low_altitude(h, 8 s) [+ extra conditions], aim_alt_ft h instead of aim_above"""
    def f(t):
        i, s, a = node(t, name)
        b = copy.deepcopy(a)
        b.pop("aim_above_ft", None)
        b.update(aim_alt_ft=h, name=f"{name}_fl")
        conds = [c for c in s[:-1]] + [{"condition": {"name": "low_altitude", "floor_ft": h, "lookahead_s": 8.0}}]
        conds += [copy.deepcopy(c) for c in extra]
        pd(t).insert(i, {"sequence": copy.deepcopy(conds) + [{"action": b}]})
    return f


def deck_trig(t):
    c = pd(t)[0]["commit"]
    assert c["name"] == "deck_guard"
    s = c["child"]["sequence"][0]["condition"]
    assert s == {"name": "low_altitude", "floor_ft": 1500, "lookahead_s": 5.0}, s
    s["floor_ft"] = 2500


def rev4(t):
    c = [n for n in pd(t) if "commit" in n and n["commit"]["name"] == "reverse_in"]
    assert len(c) == 1 and c[0]["commit"]["duration_s"] == 8.0
    c[0]["commit"]["duration_s"] = 4.0


def all_of(*fs):
    def f(t):
        for g in fs:
            g(t)
    return f


FB = ({"condition": {"name": "foe_below", "min_ft": 500}},)
VARIANTS = {
    "q01": setv("def_break_lag", aim_above_ft=-500),
    "q02": setv("def_break_lag", aim_above_ft=0),
    "q03": floor_twin("def_break_lag", 5000),
    "q04": setv("press_always", aim_above_ft=1000),
    "q05": floor_twin("press_always", 5000, FB),
    "q06": all_of(floor_twin("def_break_lag", 5000), floor_twin("press_always", 5000, FB)),
    "q07": all_of(floor_twin("def_break_lag", 3500), floor_twin("press_always", 3500, FB)),
    "q08": deck_trig,
    "q09": a5,
    "q10": all_of(floor_twin("def_break_lag", 5000), floor_twin("press_always", 5000, FB), a5),
    "q11": setv("level_descend", aim_above_ft=0),
    "q12": setv("def_break_lag", g_full_ata_deg=35),
    "q13": rev4,
    "q14": setv("one_circle_slow", aim_above_ft=0),
    "q15": setv("def_break_lag", g_burst=0.7),
    "q16": all_of(setv("press_always", g_burst=0.8), setv("def_break_lag", g_burst=0.8)),
}


def build(q):
    src = yaml.safe_load(open(SRC, encoding="utf-8"))
    t = copy.deepcopy(src)
    VARIANTS[q](t)
    name = f"pdq_{q[1:]}"
    t["agent_name"] = name
    diff = [k for k, (a, b) in enumerate(zip(src["selector"], t["selector"])) if a != b]
    assert diff == [6] and len(src["selector"]) == len(t["selector"]) and src["doctrine"] == t["doctrine"], diff
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: cmb1_a5rl7 + PDT3 pdef variant {q} (lab/r2_tools/mk_pdq.py; top child 6 only)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for q in sys.argv[1:] or list(VARIANTS):
        build(q)
