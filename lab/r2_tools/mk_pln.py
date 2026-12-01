"""PLN: neutral press law search, own tree (lab/FINALS_PLAN.md 11-26 "PLN"; design / discovery).
  python lab/r2_tools/mk_pln.py [names]  -> my_agents/_sweep/finals/pln/*.yaml (validated)

Real 11-26 LOVEATTACK neutral 0-4: equal turn rates, but its nose stays 10-25 deg closer to us each cycle of the rolling
fight. Our neutral press_always is pure pursuit (aim 0, g 1, g_full 20) and has never been searched. PLN = blo_15 with
ONLY neutral_mode's press_always (and optionally one_circle_slow) switched to lead pursuit. Top child 5 only (asserted).
"""
import copy
import os
import sys

import yaml

SRC = "my_agents/_checkpoints/blo_15.yaml"
OUT = "my_agents/_sweep/finals/pln"
CANDS = {  # name: (press lead s, one_circle_slow lead s or None)
    "pln_ld3": (0.3, None), "pln_ld6": (0.6, None), "pln_ld10": (1.0, None), "pln_ld6oc": (0.6, 0.6),
}


def build(name, spec):
    lp, lo = spec
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    base = copy.deepcopy(t)
    top = t["selector"][5]["sequence"]
    assert top[0]["commit"]["name"] == "neutral_mode"
    hit = []

    def walk(n):
        if isinstance(n, dict):
            a = n.get("action")
            if isinstance(a, dict) and a.get("name") == "press_always":
                a["pursuit"], a["lead_time_s"] = "lead", lp; hit.append("p")
            if isinstance(a, dict) and a.get("name") == "one_circle_slow" and lo is not None:
                a["pursuit"], a["lead_time_s"] = "lead", lo; hit.append("o")
            for v in n.values():
                walk(v)
        elif isinstance(n, list):
            for c in n:
                walk(c)
    walk(top[1])
    assert hit.count("p") == 1, hit
    for i, (a, b) in enumerate(zip(t["selector"], base["selector"])):
        assert i == 5 or a == b, i
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as fo:
        fo.write(f"# {name}: blo_15 + neutral press lead {spec} (lab/r2_tools/mk_pln.py)\n"
                 + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    return path


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n, s in CANDS.items():
        if not sys.argv[1:] or n in sys.argv[1:]:
            print(build(n, s))
