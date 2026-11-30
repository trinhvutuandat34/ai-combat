"""PDT2: perch-defence timed cone extension (lab/FINALS_PLAN.md 11-24 23:22 "PDT2").
  python lab/r2_tools/mk_pdx.py [NAME ...]  -> my_agents/_sweep/finals/pdt/NAME.yaml (validated with load_policy)

Low pressers hold our six at ATA 15-48 deg, 1.6-2.9 kft, for 60 s; the 20 deg cone opens at 60 s and kills us in ~4 s.
Damage needs range <= 3,000 ft; `extend` is max thrust (60 s per game) while the presser's pursuit is power-capped.
One node goes into pdef_mode before reverse_in (after the deck / stall guards, so deck safety still wins):
  pdx_w12      commit 12 s: elapsed in [50, 58) AND is_defensive 120 AND range < 4,000 ft -> extend (aim_above 0)
  pdx_w25      same with commit 25 s
  pdx_long     commit 6 s, window [50, 120), range < 5,000 ft
  pdx_long_a5  pdx_long + pdt_a5 (pdef _lo recovery aim 500)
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


def tce(t0, t1, rng, dur):
    def f(t):
        lst = subtree(t, "pdef_mode")
        i = [k for k, n in enumerate(lst) if "commit" in n and n["commit"]["name"] == "reverse_in"]
        assert len(i) == 1, i
        lst.insert(i[0], {"commit": {"name": "tce_ext", "duration_s": float(dur), "cooldown_s": 0.0, "child": {"sequence": [
            {"condition": {"name": "elapsed", "min_s": float(t0)}},
            {"inverter": {"condition": {"name": "elapsed", "min_s": float(t1)}}},
            {"condition": {"name": "is_defensive", "aspect_deg": 120}},
            {"condition": {"name": "merged", "range_ft": rng}},
            {"action": {"pursuit": "extend", "aim_above_ft": 0, "name": "tce_ext"}}]}}})
    return f


def both(*fs):
    def f(t):
        for g in fs:
            g(t)
    return f


VARIANTS = {"pdx_w12": tce(50, 58, 4000, 12), "pdx_w25": tce(50, 58, 4000, 25), "pdx_long": tce(50, 120, 5000, 6),
            "pdx_long_a5": both(tce(50, 120, 5000, 6), a5)}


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
        f.write(f"# {name}: cmb1_a5rl7 + PDT2 perch-defence timed cone extension (lab/r2_tools/mk_pdx.py; top child 6 only)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n in sys.argv[1:] or list(VARIANTS):
        build(n)
