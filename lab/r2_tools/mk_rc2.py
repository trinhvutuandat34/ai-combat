"""RC2 slow nose-high re-merge fixes on c62_rc (lab/FINALS_PLAN.md 11-21 06:40, user "start RC2 fix").
  python lab/r2_tools/mk_rc2.py [NAME ...]  -> my_agents/_sweep/finals/rc2/NAME.yaml (validated with load_policy)

Real battery red_rl headon s2802846966 / s4118521139 (root tree; c59 = c62 there): pass 1 won (46:43, 68:63); the
post-merge pull (one_circle_slow = pure aim 700 ft ABOVE the foe, g_burst 1, then press_always) reaches +62..+65 pitch
and 229-238 kt vs red_rl 266-280; at the re-merge our nose is on first (ATA 2-3 vs 10-18 at 4.2-5.2 kft), then
approach_lead5 (lead 0.5 s) drags it to 13-18 deg vs the foe's 2-3 within 1-2 s -> -53 / -34 HP, 0 dealt.
bfly_mode and b2b_c0..c3 already carry R3's fixes (one_circle_slow aim 0, ho_pure); root, neutral_mode and pdef_mode
still have aim 700 and lead the re-merge. Variants touch only those three (butterfly / b2b = identity controls):
  oc0    one_circle_slow aim_above_ft 700 -> 0 (R3 r3_oc0: follow the zoom, do not out-climb it)
  am     after the first merge (range < 1,500 ft; commit latch held 300 s) the head-on approach flies pure (lead 0,
         same gates / g) instead of approach_lead5; an event gate, no speed threshold (R3 bf_am_ap0 idea)
  oc0am  oc0 + am
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
import mk_dk
from mk_ap import last_name, subtree
from mk_r4 import C, seq

SRC = "my_agents/_sweep/finals/rc/c62_rc.yaml"  # adopted league pick 11-21
OUT = "my_agents/_sweep/finals/rc2"
WHERE = ("root", "neutral_mode", "pdef_mode")
MODES = ("b2b_c0", "b2b_c1", "b2b_c2", "b2b_c3", "bfly_mode", "neutral_mode", "pdef_mode")


def is_mode(n):
    s = n.get("sequence") if isinstance(n, dict) else None
    return bool(s) and "commit" in s[0] and s[0]["commit"]["name"] in MODES


def span(t, where):
    """(list, first index) of the subtree's own nodes; the root's start after the mode latches."""
    if where != "root":
        return subtree(t, where), 0
    lst = t["selector"]
    i = next(k for k, n in enumerate(lst) if not is_mode(n))
    assert all(not is_mode(n) for n in lst[i:]), "mode latch after a root node"
    return lst, i


def action_of(n, name):
    """the single action dict named `name` inside node n."""
    found = []
    def walk(x):
        if isinstance(x, dict):
            a = x.get("action")
            if isinstance(a, dict) and a.get("name") == name:
                found.append(a)
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(n)
    assert len(found) == 1, (name, len(found))
    return found[0]


def one(lst, i0, name):
    k = [n for n in lst[i0:] if last_name(n) == name]
    assert len(k) == 1, (name, len(k))
    return k[0]


def oc0(where):
    def f(t):
        lst, i0 = span(t, where)
        a = action_of(one(lst, i0, "one_circle_slow"), "one_circle_slow")
        assert a["aim_above_ft"] == 700, (where, a)
        a["aim_above_ft"] = 0
    return f


def am(where):
    def f(t):
        lst, i0 = span(t, where)
        late = copy.deepcopy(lst[i0:])
        a = action_of(one(late, 0, "approach_lead5"), "approach_lead5")
        assert a["pursuit"] == "lead" and a["lead_time_s"] == 0.5, (where, a)
        a.clear()
        a.update(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=0, name="approach_pure_am")
        tag = {"root": "root", "neutral_mode": "neu", "pdef_mode": "pdef"}[where]
        latch = {"commit": {"name": f"latch_am_{tag}", "duration_s": 300.0, "cooldown_s": 0.0,
                            "child": seq(C("merged", range_ft=1500), action=dict(pursuit="pure", name=f"flag_am_{tag}"))}}
        lst.insert(i0, {"sequence": [latch, {"selector": late}]})
    return f


VARIANTS = {
    "rc2_oc0": mk_dk.both(*[oc0(w) for w in WHERE]),
    "rc2_am": mk_dk.both(*[am(w) for w in WHERE]),
    "rc2_oc0am": mk_dk.both(*[oc0(w) for w in WHERE], *[am(w) for w in WHERE]),
}


def build(name):
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    VARIANTS[name](t)
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: c62_rc + RC2 re-merge fix (lab/r2_tools/mk_rc2.py)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n in sys.argv[1:] or list(VARIANTS):
        build(n)
