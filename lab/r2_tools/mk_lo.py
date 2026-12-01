"""LO: neutral low-fight recovery cost (lab/FINALS_PLAN.md 11-24 "LO", user "Neutral low fight").
  python lab/r2_tools/mk_lo.py [NAME ...]  -> my_agents/_sweep/finals/lo/NAME.yaml (validated with load_policy)

Real 11-23 scrims (The_Chase 23:03 1-3 / 19:07 1-0-3X, LOVEATTACK 20:40 L + 23:02 X): every neutral loss / stalemate is
a low level turn at 1.4-2.2 kft, ~280 kt, Nz ~5. turnrate.py split 60-230 s: in press_always our yaw rate equals or
beats the foe's (19.3-20.1 vs 19.0-19.5 deg/s, our ATA drifts -0.2..-1.0 deg/s); in recover_* (29-49 % of the time)
it drops to 17.3-18.6 vs 19.2-19.8 and our ATA drifts +1.1..+3.3 deg/s. The neutral deck guard (low_altitude 1,500 ft
/ 5 s, commit 3 s; re-ticked child, a failing child HOLDS the last command until the 3 s end) fires on mild sink
in the level fight and its 1,500 ft-over-the-foe aim tilts the lift vector out of the turn plane for >= 3 s.
Lab a8 / a9 level turners show the same split (recover 7-37 %, yaw -2..-2.5 deg/s).

Only neutral_mode deck_stab / deck_guard change (mode latches hold 300 s from < 1 s -> other scenarios identical by
construction). The steep-dive branch (within 6 s of the 1,000 ft deck: aim 4,000 ft over the foe) is never weakened:
  lo_a10   _lo recovery aim 1,500 -> 1,000 ft over the foe
  lo_a5    _lo recovery aim 1,500 -> 500 ft
  lo_c1    split commit: steep branch keeps its own 3 s commit; the _lo recovery gets a 1 s commit (shorter hold)
  lo_c1a10 lo_c1 + aim 1,000
  lo_t3    split commit: _lo trigger lookahead 5 -> 3 s (steep branch keeps 1,500 ft / 5 s AND 1,000 ft / 6 s)
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from mk_ap import subtree
from mk_r4 import C

SRC = "my_agents/_sweep/finals/os1/os1f_xp19.yaml"  # adopted + uploaded league build 11-23
OUT = "my_agents/_sweep/finals/lo"
GUARDS = ("deck_stab", "deck_guard")
TRIG = {"name": "low_altitude", "floor_ft": 1500, "lookahead_s": 5.0}
STEEP = {"inverter": {"condition": {"name": "low_altitude", "floor_ft": 1000, "lookahead_s": 6.0}}}


def _guards(t):
    lst = subtree(t, "neutral_mode")
    out = [i for i, n in enumerate(lst) if isinstance(n, dict) and "commit" in n and n["commit"]["name"] in GUARDS]
    assert [lst[i]["commit"]["name"] for i in out] == list(GUARDS), out
    return lst, out


def _parts(commit):
    s = commit["child"]["sequence"]
    assert s[0] == {"condition": TRIG}, s[0]
    sel = s[-1]["selector"]
    assert len(sel) == 2 and sel[0]["sequence"][0] == STEEP, sel
    return s[:-1], sel[0]["sequence"][1]["action"], sel[1]["action"]


def edit(aim=None, lo_dur=None, lo_look=None):
    def f(t):
        lst, idx = _guards(t)
        for i in reversed(idx):
            c = lst[i]["commit"]
            conds, lo, hi = _parts(c)
            assert lo["name"].endswith("_lo") and lo["aim_above_ft"] == 1500 and hi["aim_above_ft"] == 4000
            if aim is not None:
                lo["aim_above_ft"] = aim
            if lo_dur is None and lo_look is None:
                continue
            steep = {"commit": {"name": c["name"], "duration_s": c["duration_s"], "cooldown_s": c["cooldown_s"],
                                "child": {"sequence": copy.deepcopy(conds) + [STEEP["inverter"], {"action": hi}]}}}
            lconds = copy.deepcopy(conds)
            if lo_look is not None:
                lconds[0] = {"condition": dict(TRIG, lookahead_s=float(lo_look))}
            gentle = {"commit": {"name": c["name"] + "_lo", "duration_s": float(lo_dur or c["duration_s"]),
                                 "cooldown_s": c["cooldown_s"], "child": {"sequence": lconds + [{"action": lo}]}}}
            lst[i:i + 1] = [steep, gentle]
    return f


VARIANTS = {
    "lo_a10": edit(aim=1000),
    "lo_a5": edit(aim=500),
    "lo_c1": edit(lo_dur=1.0),
    "lo_c1a10": edit(aim=1000, lo_dur=1.0),
    "lo_t3": edit(lo_look=3.0),
}


def build(name):
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    VARIANTS[name](t)
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: os1f_xp19 + LO neutral low-fight recovery edit (lab/r2_tools/mk_lo.py)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n in sys.argv[1:] or list(VARIANTS):
        build(n)
