"""UPW: b2b gun-window gravity-sag bias (lab/FINALS_PLAN.md 11-27 "UPW").
  python lab/r2_tools/mk_upw.py  -> my_agents/_sweep/finals/upw/*.yaml

Real + lab b2b pass 1 (scratchpad s1127/elsign.py, flip/): inside the gun window (gun_track, 3,000 ft -> merge) our nose
drifts BELOW the foe at ~2.2-3 deg/s whatever the entry error = g cos(pitch) / V for a pitched-up jet (the window
tracking law follows the LOS rate, not gravity). UPA (approach bias) failed because it removed the doctrine initial pull
that also nulls azimuth. UPW leaves the approach as is: ONE twin of gun_track right before it in every b2b cell (top
children 0-3): in_gun_envelope 3,000 / 30 + foe_above H + NOT merged R_end -> gun_track's action with aim_above_ft X.
"""
import copy
import os
import sys

import yaml

SRC = "my_agents/_checkpoints/blo_15.yaml"
OUT = "my_agents/_sweep/finals/upw"


def build(t, x, h, r_end):
    t = copy.deepcopy(t)
    for k in range(4):
        sel = t["selector"][k]["sequence"][1]["selector"]
        i = next(j for j, c in enumerate(sel) if c.get("sequence") and
                 c["sequence"][-1].get("action", {}).get("name") == "gun_track")
        gt = sel[i]["sequence"]
        act = dict(copy.deepcopy(gt[-1]["action"]), aim_above_ft=x, name="upw_gun")
        seq = [copy.deepcopy(gt[0])]
        if h is not None:
            seq.append({"condition": {"name": "foe_above", "min_ft": h}})
        if r_end:
            seq.append({"inverter": {"condition": {"name": "merged", "range_ft": r_end}}})
        sel.insert(i, {"sequence": seq + [{"action": act}]})
    return t


CAND = {  # aim_above X ft, foe_above H ft (None = no gate), window end R ft (fixed table, before any bench)
    "upw_x1": (100, 500, 1200), "upw_x2": (200, 500, 1200), "upw_x3": (300, 500, 1500), "upw_x2a": (200, None, 1200),
}

if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    from aircombat.engine.factory import load_policy
    base = yaml.safe_load(open(SRC, encoding="utf-8"))
    os.makedirs(OUT, exist_ok=True)
    for name, spec in CAND.items():
        t = build(base, *spec)
        for k, (a, b) in enumerate(zip(t["selector"], base["selector"])):
            assert (k < 4) == (a != b), k
        t["agent_name"] = name
        p = f"{OUT}/{name}.yaml"
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(f"# {name}: blo_15 + b2b gun-window aim-above twin {spec} (lab/r2_tools/mk_upw.py)\n"
                    + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
        load_policy(p)
        print(p)
