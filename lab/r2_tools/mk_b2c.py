"""B2C: back_to_back pass-2 approach / window edits (lab/FINALS_PLAN.md 11-25 "B2C").
  python lab/r2_tools/mk_b2c.py NAME EDIT[,EDIT] [CELLS=0,1,2,3]  -> my_agents/_sweep/finals/b2c/NAME.yaml (validated)
EDITs (on the b2b_cN subtrees = top children N only):
  la7  ho_pure (is_head_on 150, 6,500-3,000 ft, pure) -> starts at 7,500 ft and flies lead 0.5 s (g_burst 1, g_full 20)
  gs   new node before gun_track: elapsed >= 20, is_head_on 150, in_gun_envelope 3,950 / 30, closing 300
       -> pure, mode stable, g_burst 1, aim 0 (the realfam gun law that holds 0-5 deg vs our 6-7 in c0 pass 2)
  td1  b2b_turn_down aim_above_ft -2,500 -> -1,000 (shallower post-pass dive; c0 pass 2 arrives 1.3 kft low)
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from mk_ap import subtree

SRC = "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml"
OUT = "my_agents/_sweep/finals/b2c"


def find(st, name):
    k = [i for i, n in enumerate(st) if n.get("sequence", [{}])[-1].get("action", {}).get("name") == name]
    assert len(k) == 1, (name, k)
    return k[0]


def edit(st, e):
    if e == "la7":
        seq = st[find(st, "ho_pure")]["sequence"]
        m = [c for c in seq if c.get("condition", {}).get("name") == "merged"]
        assert len(m) == 1 and m[0]["condition"]["range_ft"] == 6500
        m[0]["condition"]["range_ft"] = 7500
        a = seq[-1]["action"]
        assert a["pursuit"] == "pure" and "mode" not in a
        a.update(pursuit="lead", lead_time_s=0.5)
    elif e == "gs":
        st.insert(find(st, "gun_track"), {"sequence": [
            {"condition": {"name": "elapsed", "min_s": 20.0}},
            {"condition": {"name": "is_head_on", "hca_deg": 150}},
            {"condition": {"name": "in_gun_envelope", "range_ft": 3950, "ata_deg": 30}},
            {"condition": {"name": "closing", "min_fps": 300}},
            {"action": {"pursuit": "pure", "mode": "stable", "g_burst": 1.0, "aim_above_ft": 0, "name": "gun_stable2"}}]})
    elif e == "td1":
        a = st[find(st, "b2b_turn_down")]["sequence"][-1]["action"]
        assert a["aim_above_ft"] == -2500
        a["aim_above_ft"] = -1000
    else:
        raise SystemExit("unknown edit " + e)


def build(name, edits, cells=(0, 1, 2, 3)):
    src = yaml.safe_load(open(SRC, encoding="utf-8"))
    t = copy.deepcopy(src)
    for c in cells:
        st = subtree(t, f"b2b_c{c}")
        for e in edits:
            edit(st, e)
    t["agent_name"] = name
    diff = [k for k, (a, b) in enumerate(zip(src["selector"], t["selector"])) if a != b]
    assert diff == sorted(cells) and src["doctrine"] == t["doctrine"], diff
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: cmb1_a5rl7 + B2C {'+'.join(edits)} in b2b cells {list(cells)} (lab/r2_tools/mk_b2c.py)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    return path


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    a = sys.argv[1:]
    print(build(a[0], a[1].split(","), tuple(int(x) for x in a[2].split(",")) if len(a) > 2 else (0, 1, 2, 3)))
