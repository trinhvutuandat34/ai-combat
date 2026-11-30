"""RC3 deck-guard fix (lab/FINALS_PLAN.md 11-21 14:20, user "start the deck-guard fix").
  python lab/r2_tools/mk_rc3.py [NAME ...]  -> my_agents/_sweep/finals/rc3/NAME.yaml (validated with load_policy)

RC2 gate perch-defence deck crashes (rc2_oc0 42, c62 3) and c62's 9 lab deck losses, traced (scratchpad dkcells.py):
the guard fires with the jet inverted (roll 110-170 deg) in a press_always pull-down whose nose drops ~24 deg/s;
roll-out + pull-out then costs 1.9-2.6 kft from ~3.0-3.6 kft. low_altitude(1,500 ft, 5 s) is linear in the CURRENT
sink, so in a steepening dive it fires late (time to deck ~6.4 s at 370 fps). The DSL has no pitch / roll condition.
The variants OR a second term that only fires earlier when sinking fast near the deck: time to deck < T s
(low_altitude 1,000 ft, T s lookahead) AND below 4,500 ft now. Level and shallow flight: unchanged (the low-guard
gain of c61/c62 is the low fight). Recovery actions unchanged (11-20: aim_alt 30,000 got shot, g_burst 1.0 same pitch
rate). Only the low-guard modes change: pdef_mode deck_guard, b2b_c0..c3 deck_stab + deck_guard; root, neutral_mode
and bfly_mode are untouched (identity by construction: mode latches hold 300 s from < 1 s).
  rc3_dg9     T 9 s on c62_rc
  rc3_dg11    T 11 s on c62_rc
  rc3_oc0dg9  T 9 s on rc2_oc0 (info: does the earlier trigger make RC2's perch-defence aim 0 deck-safe)
  rc3_b2b9    T 9 s on c62_rc, b2b_c0..c3 only (pdef_mode untouched; post-hoc b2b split of rc3_dg9, own gate)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from mk_ap import subtree
from mk_r4 import C

C62 = "my_agents/_sweep/finals/rc/c62_rc.yaml"  # adopted league pick 11-21
OC0 = "my_agents/_sweep/finals/rc2/rc2_oc0.yaml"
OUT = "my_agents/_sweep/finals/rc3"
WHERE = ("pdef_mode", "b2b_c0", "b2b_c1", "b2b_c2", "b2b_c3")
GUARDS = ("deck_stab", "deck_guard")
A = {"name": "low_altitude", "floor_ft": 1500, "lookahead_s": 5.0}


def early(T, cap=4500, where=WHERE):
    def f(t):
        n = 0
        for w in where:
            for node in subtree(t, w):
                c = node.get("commit") if isinstance(node, dict) else None
                if not c or c["name"] not in GUARDS:
                    continue
                s = c["child"]["sequence"]
                assert s[0] == {"condition": A}, (w, c["name"], s[0])
                s[0] = {"selector": [{"condition": dict(A)},
                                     {"sequence": [C("low_altitude", floor_ft=1000, lookahead_s=float(T)),
                                                   C("low_altitude", floor_ft=cap)]}]}
                n += 1
        assert n == sum(1 if w == "pdef_mode" else 2 for w in where), n  # pdef deck_guard + 4 x (deck_stab, deck_guard)
    return f


VARIANTS = {
    "rc3_dg9": (C62, early(9)),
    "rc3_dg11": (C62, early(11)),
    "rc3_oc0dg9": (OC0, early(9)),
    "rc3_b2b9": (C62, early(9, where=WHERE[1:])),  # 11-21 user "Gate the back-to-back-only 9 s deck trigger"
}


def build(name):
    src, edit = VARIANTS[name]
    t = yaml.safe_load(open(src, encoding="utf-8"))
    edit(t)
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: {os.path.basename(src)[:-5]} + RC3 early deck guard (lab/r2_tools/mk_rc3.py)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n in sys.argv[1:] or list(VARIANTS):
        build(n)
