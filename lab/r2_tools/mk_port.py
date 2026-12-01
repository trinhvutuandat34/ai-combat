"""Port the R1-era neutral trees ApexV15 / ApexV14 (SDK v3.4 rules) to the current SDK v3.13 rules (lab/FINALS_PLAN.md 11-17).
  python lab/r2_tools/mk_port.py      -> my_agents/_sweep/port/v15n.yaml, v14n.yaml (validated with load_policy)

Rule deltas since v3.4 and what each port does about them:
  1. Overtime abolished (in_overtime always False): the dead ot_gun_track branch is dropped (no behaviour change).
  2. Timed WEZ (< 10 deg only for the first 60 s, < 2 deg = full damage): every action without an explicit
     aim_above_ft gets aim 0 - the doctrine default lifts the aim 750 ft (~13 deg at 3,300 ft) while aspect > 120,
     which is outside the only open tier; V14's +150 ft head-on gun aim (~3 deg, the 0.75 tier) becomes 0.
     (V15 already sets aim on every action.)
  3. Current-engine safety + doctrine from c54_sk35rgh (R4 submission): its deck stack (deck_stab, deck_guard 2,500 ft,
     fast_deck_guard) replaces the old single deck_guard, and its doctrine (energy_backoff_floor 0.8, slant 4,000 /
     4,500) is added - M1 neutral: c54 (this doctrine + deck_stab) beat ApexV23 (defaults) by +0.172 pts/g.
Everything else in each tree is unchanged."""
import os
import sys

import yaml

SRC = "my_agents/SUBMIT_r4_final.yaml"
OUT = "my_agents/_sweep/port"
DECK = ("deck_stab", "deck_guard", "fast_deck_guard")


def node_name(n):
    k = next(iter(n))
    return n[k].get("name") if isinstance(n[k], dict) else None


def c54_parts():
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    top = t["selector"][-1]          # default subtree = last top-level selector child
    kids = top["selector"] if "selector" in top else t["selector"]
    deck = [n for n in kids if "commit" in n and n["commit"]["name"] in DECK]
    assert [n["commit"]["name"] for n in deck] == list(DECK), [n["commit"]["name"] for n in deck]
    return deck, t["doctrine"]


def walk_actions(n):
    if isinstance(n, dict):
        if "action" in n and isinstance(n["action"], dict):
            yield n["action"]
        for v in n.values():
            yield from walk_actions(v)
    elif isinstance(n, list):
        for v in n:
            yield from walk_actions(v)


def is_ot(n):
    return "sequence" in n and any(c == {"condition": "in_overtime"} for c in n["sequence"])


def port(src, name, deck, doctrine, gun_aim_zero=()):
    t = yaml.safe_load(open(src, encoding="utf-8"))
    sel = t["selector"]
    assert "commit" in sel[0] and sel[0]["commit"]["name"] == "deck_guard", "first branch must be the old deck_guard"
    n_ot = sum(map(is_ot, sel))
    sel = deck + [n for n in sel[1:] if not is_ot(n)]
    aimed, zeroed = 0, 0
    for a in walk_actions(sel):
        if "aim_above_ft" not in a and "aim_alt_ft" not in a:
            a["aim_above_ft"] = 0
            aimed += 1
        elif a.get("name") in gun_aim_zero:
            a["aim_above_ft"] = 0
            zeroed += 1
    assert zeroed == len(gun_aim_zero), (zeroed, gun_aim_zero)
    assert "doctrine" not in t
    out = {"agent_name": name, "selector": sel, "doctrine": dict(doctrine)}
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name.lower()}.yaml"
    hdr = (f"# {name}: {src} ported to SDK v3.13 rules by lab/r2_tools/mk_port.py - dropped {n_ot} overtime branch(es), "
           f"c54 deck stack + doctrine, aim 0 added on {aimed} action(s), {zeroed} head-on gun aim(s) set to 0\n")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(hdr + yaml.safe_dump(out, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path, f"OT dropped {n_ot}, aim added {aimed}, gun aim zeroed {zeroed}, branches {len(sel)}")
    return path


LATCH_OUT = "my_agents/_sweep/finals/c56_v15nl.yaml"


def neutral_latch(v15n_path):
    """c56_v15nl (user 11-17 "Build the latch"): c54_sk35rgh with a neutral-only latch that flies V15n's selector.
    Start ATA over 3,000 seeds per scenario (lab/FINALS_PLAN.md 11-17): neutral / neutral_duel 60-120 deg BOTH sides;
    headon / duel 0-30 both; perch 0-30 one side and 150-180 the other; butterfly 135; back_to_back 139.4. Gate on the
    first tick (elapsed < 1 s): own ATA in (45, 130] AND foe ATA in (45, 130] (foe_threat aspect A = foe ATA < 180 - A).
    It sits after c54's b2b and butterfly latches and before c54's default subtree, so every other scenario flies c54
    unchanged; doctrine is global and V15n already carries c54's doctrine."""
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    v = yaml.safe_load(open(v15n_path, encoding="utf-8"))
    assert v["doctrine"] == t["doctrine"]
    sel = t["selector"]
    i = next(k for k, n in enumerate(sel) if "sequence" in n and "commit" in n["sequence"][0]
             and n["sequence"][0]["commit"]["name"] == "bfly_mode")
    C = lambda name, **kw: {"condition": dict(name=name, **kw)}
    NOT = lambda c: {"inverter": c}
    latch = {"commit": {"name": "neutral_mode", "duration_s": 300.0, "cooldown_s": 0.0, "child": {"sequence": [
        NOT(C("elapsed", min_s=1.0)),
        C("nose_far", ata_deg=45), NOT(C("nose_far", ata_deg=130)),
        C("foe_threat", aspect_deg=50), NOT(C("foe_threat", aspect_deg=135)),
        {"action": {"pursuit": "pure", "name": "neutral_flag"}}]}}}
    sel.insert(i + 1, {"sequence": [latch, {"selector": v["selector"]}]})
    t["agent_name"] = "c56_v15nl"
    os.makedirs(os.path.dirname(LATCH_OUT), exist_ok=True)
    hdr = ("# c56_v15nl: c54_sk35rgh (my_agents/SUBMIT_r4_final.yaml) + neutral-only latch flying V15n "
           "(lab/r2_tools/mk_port.py)\n")
    with open(LATCH_OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(hdr + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(LATCH_OUT)
    print(LATCH_OUT, f"latch inserted at top-level index {i + 1} of {len(sel)}")


def main():
    deck, doctrine = c54_parts()
    v15n = port("my_agents/SUBMIT_apex_v15.yaml", "V15n", deck, doctrine)
    port("my_agents/SUBMIT_apex_v14.yaml", "V14n", deck, doctrine,
         gun_aim_zero=("headon_setup_hard", "headon_setup", "gun_track_stable", "gun_track"))
    neutral_latch(v15n)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    main()
