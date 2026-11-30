"""HG: head-on gun-window law (lab/FINALS_PLAN.md 11-25 "HG").
  python lab/r2_tools/mk_hg.py NAME AIM GB [P1ONLY=1] [MODES=bfly_mode]  -> my_agents/_sweep/finals/hg/NAME.yaml

Real strong aimers and the lab adaptive stand-in (lab/reds/red_adaptive_like_v4.yaml: in_gun_envelope 3500 / 12 ->
pure, g_burst 0, aim +750) hold 0.9-2.9 deg through the head-on gun window; ours drifts 1.4 -> 11 deg (11-18 probe:
regulate falls to g_min 1 g below ~2.5 deg error). One node goes before bf_turnin (after the deck / stall guards) in
each listed mode subtree:
  hg_gun  [elapsed < 20 s if P1ONLY], is_head_on 120, in_gun_envelope 3500 / 12, closing 300 fps
          -> pure, g_burst GB, aim_above_ft AIM (g_full_ata_deg = doctrine default, as the stand-in)
Nothing else changes (asserted: only the listed top-level children differ; doctrine equal).
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from mk_ap import subtree

SRC = "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml"
OUT = "my_agents/_sweep/finals/hg"
ANCHOR = {"bfly_mode": "bf_turnin"}


def node(aim, gb, p1only):
    seq = [{"inverter": {"condition": {"name": "elapsed", "min_s": 20.0}}}] if p1only else []
    seq += [{"condition": {"name": "is_head_on", "hca_deg": 120}},
            {"condition": {"name": "in_gun_envelope", "range_ft": 3500, "ata_deg": 12}},
            {"condition": {"name": "closing", "min_fps": 300}},
            {"action": {"pursuit": "pure", "g_burst": float(gb), "aim_above_ft": int(aim), "name": "hg_gun"}}]
    return {"sequence": seq}


def build(name, aim, gb, p1only=True, modes=("bfly_mode",), src_path=SRC):
    src = yaml.safe_load(open(src_path, encoding="utf-8"))
    t = copy.deepcopy(src)
    for m in modes:
        st = subtree(t, m)
        anchor = ANCHOR.get(m)
        if anchor:
            i = [k for k, n in enumerate(st) if n.get("sequence", [{}])[-1].get("action", {}).get("name") == anchor]
        else:  # first node after the stall guard
            i = [k + 1 for k, n in enumerate(st) if n.get("sequence", [{}])[-1].get("action", {}).get("name") == "stall_guard"]
        assert len(i) == 1, (m, i)
        st[i[0]:i[0]] = [node(aim, gb, p1only)]
    t["agent_name"] = name
    diff = [k for k, (a, b) in enumerate(zip(src["selector"], t["selector"])) if a != b]
    assert len(diff) == len(modes) and len(src["selector"]) == len(t["selector"]) and src["doctrine"] == t["doctrine"], diff
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: {os.path.basename(src_path)[:-5]} + HG hg_gun aim {aim} g_burst {gb} p1only {int(p1only)} in "
                f"{','.join(modes)} (lab/r2_tools/mk_hg.py; top children {diff} only)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    return path


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    a = sys.argv[1:]
    print(build(a[0], int(a[1]), float(a[2]), a[3] != "0" if len(a) > 3 else True,
                tuple(a[4].split(",")) if len(a) > 4 else ("bfly_mode",)))
