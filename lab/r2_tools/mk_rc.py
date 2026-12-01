"""RC1 recovery-geometry fixes on c59_lowguard (lab/FINALS_PLAN.md 11-21 01:30, user "Recovery fix first").
  python lab/r2_tools/mk_rc.py [NAME ...]  -> my_agents/_sweep/finals/rc/NAME.yaml (validated with load_policy)

c59's neutral guard (mk_dk lf15s) = (1) every recover_* commit aims 1,500 ft (not 4,000) above the foe while the deck
is >= 6 s away at the current sink rate, re-ticked every tick; (2) deck_stab / deck_guard fire at
low_altitude(1,500 ft, 5 s) instead of (2,500 ft, 2.5 s). Every other subtree still has the c57 guard: below 2,500 ft
the guard fires continuously and climbs 4,000 ft over a low foe with the foe behind (real battery tactician perch
offense s3033519802: -80 HP from below at 33.6 s).
  rc_root  port (1) + (2) to the root tree (perch attack, head-on, any start no mode claims)
  rc_all   rc_root + the same in pdef_mode, bfly_mode, b2b_c0..c3 (pdef / bfly / b2b have deck_guard + fast guard,
           pdef has no deck_stab)
Neutral lt1800 hole (c59 2-6: 3 hard deck, 3 shot; trace s3414913792): with the foe behind (ATA 103-136) and below,
press_always loops (+36 pitch, 285 -> 231 kt), dives back at the low foe, and the < 6 s recovery turns instead of
pulling (foe abeam) -> deck.
  n_lvl20  before press_always: foe >= 300 ft below AND us below 2,500 ft -> pure, aim_alt 2,000 (level turn 500 ft over
           our own 1,500 ft guard floor; = mk_dk lvl30's 500 / 1,000 ft offsets moved down with c59's floor)
  n_lvl35  same, band 3,500 ft (also caps the dive back from a zoom)
  n13      deck_stab / deck_guard trigger (1,500 ft, 5 s) -> (1,300 ft, 6 s): later in level flight, earlier for any
           sink > 200 fps
Round 2 (FINALS_PLAN 11-21 03:00, after the probe; none qualified as registered):
  c61_rc   port (1) + (2) to pdef_mode + b2b_c0..c3 only (probe: pdef +0.625 flips +10/-0, b2b +0.208 +4/-0) + n13.
           Root keeps c57's guard (rc_root lost 3 perch-attack games to dive-runners: the 1,500 ft fast-dive aim holds
           us low and slow); bfly unchanged (46 / 48 identical). Mode latches run 300 s, so in pdef / b2b games this is
           rc_all and in every other start it is c59 (+ n13 in neutral).
  c62_rc   c61_rc without n13 (gate 11-21: (a) pdef + (b) b2b PASS, (c) neutral low band FAIL). Neutral = c59."""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
import mk_dk
from mk_ap import C, subtree

SRC = "my_agents/_sweep/finals/c59_lowguard.yaml"  # adopted league pick 11-20
OUT = "my_agents/_sweep/finals/rc"
MODES = ("pdef_mode", "bfly_mode", "b2b_c0", "b2b_c1", "b2b_c2", "b2b_c3")
TIME_GATE = C("low_altitude", floor_ft=1000, lookahead_s=6.0)


def nodes(t, where):
    return t["selector"] if where == "root" else subtree(t, where)


def guard(n):
    """the recover_* commit's child sequence, or None."""
    seq = n.get("commit", {}).get("child", {}).get("sequence") if isinstance(n, dict) else None
    if seq and seq[-1].get("action", {}).get("name") in mk_dk.REC:
        return seq
    return None


def port(where):
    """c59's neutral guard edits on one subtree (root = only the root's own children; mode subtrees are skipped)."""
    def f(t):
        lst = nodes(t, where)
        split = floor = 0
        for n in lst:
            seq = guard(n)
            if seq is None:
                continue
            orig = seq[-1]["action"]
            lo = dict(orig, aim_above_ft=1500, name=orig["name"] + "_lo")
            seq[-1] = {"selector": [{"sequence": [{"inverter": copy.deepcopy(TIME_GATE)}, {"action": lo}]},
                                    {"action": orig}]}
            split += 1
            if n["commit"]["name"] in ("deck_stab", "deck_guard"):
                cd = seq[0]["condition"]
                assert cd["name"] == "low_altitude" and cd["floor_ft"] == 2500 and cd["lookahead_s"] == 2.5, cd
                cd.update(floor_ft=1500, lookahead_s=5.0)
                floor += 1
        want = 3 if where != "pdef_mode" else 2
        assert split == want and floor == want - 1, (where, split, floor)
    return f


def neutral_floor(floor, look):
    def f(t):
        n = 0
        for x in subtree(t, "neutral_mode"):  # c59's neutral guards end in the time-gate selector, not an action
            if x.get("commit", {}).get("name") not in ("deck_stab", "deck_guard"):
                continue
            cd = x["commit"]["child"]["sequence"][0]["condition"]
            assert cd["name"] == "low_altitude" and cd["floor_ft"] == 1500 and cd["lookahead_s"] == 5.0, cd
            cd.update(floor_ft=floor, lookahead_s=look)
            n += 1
        assert n == 2, n
    return f


VARIANTS = {
    "rc_root": port("root"),
    "rc_all": mk_dk.both(port("root"), *[port(m) for m in MODES]),
    "n_lvl20": mk_dk.ins_last("neutral_mode", mk_dk.level_press(alt=2000, below=300, band=2500)),
    "n_lvl35": mk_dk.ins_last("neutral_mode", mk_dk.level_press(alt=2000, below=300, band=3500)),
    "n13": neutral_floor(1300, 6.0),
    "c61_rc": mk_dk.both(*[port(m) for m in ("pdef_mode", "b2b_c0", "b2b_c1", "b2b_c2", "b2b_c3")],
                         neutral_floor(1300, 6.0)),
    "c62_rc": mk_dk.both(*[port(m) for m in ("pdef_mode", "b2b_c0", "b2b_c1", "b2b_c2", "b2b_c3")]),
}


def build(name):
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    VARIANTS[name](t)
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: c59_lowguard + RC1 recovery fix (lab/r2_tools/mk_rc.py)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n in sys.argv[1:] or list(VARIANTS):
        build(n)
