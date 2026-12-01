"""Butterfly pass-2 fix (lab/FINALS_PLAN.md 11-22, user "Butterfly pass 2").
  python lab/r2_tools/mk_bf2.py [NAME ...]  -> my_agents/_sweep/finals/bf2/NAME.yaml (validated with load_policy)

Real GH_StR butterfly scrims 11-22 (1-3): even pass 1, then the foe extends 60 s and comes back from a diving
reversal ~9,000 ft below us. Our rd_chase (rundown = max thrust) has us at 690 kt, press_always / ho_pure dive at it
(-42 deg, 650 kt) and bfly_mode's fast-dive guard (low_altitude 3,500 ft / 5 s AND above 520 kt) fires mid-pass: the
recovery aims 4,000 ft over the foe, our nose leaves the foe inside the gun envelope (-15..-25 HP), then a slow zoom
loses pass 3. Only bfly_mode changes (mode latches hold 300 s from < 1 s: identity elsewhere by construction).
  bf2_fdlo    recover_fast_dive aims 1,500 ft (not 4,000) over the foe while the deck is >= 6 s away
              (= c59's neutral recovery split, fast guard only; trigger unchanged)
  bf2_rdcap   rd_chase only below the fast guard's 520 kt bound (no max-thrust chase past it; the doctrine power
              schedule then holds fighting speed)
  bf2_capfd   bf2_rdcap + bf2_fdlo
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from mk_ap import last_name, subtree

SRC = "my_agents/_sweep/finals/rc3/rc3_b2b9.yaml"  # adopted league pick 11-22
OUT = "my_agents/_sweep/finals/bf2"
TIME_GATE = {"condition": {"name": "low_altitude", "floor_ft": 1000, "lookahead_s": 6.0}}


def fdlo(t):
    n = 0
    for x in subtree(t, "bfly_mode"):
        if x.get("commit", {}).get("name") != "fast_deck_guard":
            continue
        seq = x["commit"]["child"]["sequence"]
        orig = seq[-1]["action"]
        assert orig["name"] == "recover_fast_dive" and orig["aim_above_ft"] == 4000, orig
        lo = dict(orig, aim_above_ft=1500, name="recover_fast_dive_lo")
        seq[-1] = {"selector": [{"sequence": [{"inverter": copy.deepcopy(TIME_GATE)}, {"action": lo}]},
                                {"action": orig}]}
        n += 1
    assert n == 1, n


def rdcap(t):
    n = 0
    for x in subtree(t, "bfly_mode"):
        if last_name(x) != "rd_chase":
            continue
        seq = x["sequence"]
        assert "action" in seq[-1] and seq[-1]["action"]["pursuit"] == "rundown", seq[-1]
        seq.insert(len(seq) - 1, {"inverter": {"condition": {"name": "above_fighting_speed", "kcas": 520}}})
        n += 1
    assert n == 1, n


VARIANTS = {
    "bf2_fdlo": [fdlo],
    "bf2_rdcap": [rdcap],
    "bf2_capfd": [rdcap, fdlo],
}


def build(name):
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    for f in VARIANTS[name]:
        f(t)
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: rc3_b2b9 + butterfly pass-2 fix (lab/r2_tools/mk_bf2.py)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n in sys.argv[1:] or list(VARIANTS):
        build(n)
