"""FAX: the PAT2 recovery fix in every mode that has the mild-sink _lo split (lab/FINALS_PLAN.md 11-25 "FAX").
  python lab/r2_tools/mk_fax.py [NAME ...]  -> my_agents/_sweep/finals/fax/NAME.yaml (on cmb1_a5rl7, validated)

The deck guards of back_to_back (children 0-3), neutral_mode (5) and pdef_mode (6) recover with a mild-sink _lo branch
(pure pursuit, aim 500-1,500 ft above the foe, g_burst 0.8) whenever the deck is not imminent. Traced failures (PAT, 11-24):
it pure-pursues a foe BEHIND us at 2.8 kft (nose-down into the deck) and it fights a low scissors at 0.8 g; real 11-24
WhoAmI neutral loss: it flew a head-on pass at ATA 24 deg (aim +500 at 2.4 kft range) while the foe tracked at 7 deg.
  fax_fa   every _lo branch also needs inverter(nose_far 90) (foe within 90 deg of the nose; else the steep +4,000 branch)
  fax_fag  fax_fa + _lo actions g_burst 1.0                                                     (= pat_fag per mode)
  fax_fgg  fax_fag + before each _lo action a gun sub-branch: in_gun_envelope 3,000 / 30 AND foe_above 300 ->
           pure aim 0, g 1.0, track 3,000 / 30 (point at a foe above us in the gun envelope; pulling up is deck-safe)
bfly_mode (4) has no _lo split and the default tree (>= 7) is PAT's: both unchanged (asserted).
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml

SRC = "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml"
OUT = "my_agents/_sweep/finals/fax"
MODES = (0, 1, 2, 3, 5, 6)
NF = {"inverter": {"condition": {"name": "nose_far", "ata_deg": 90}}}


def lo_seqs(o, out):
    """every sequence whose first item is the inverter(low_altitude 1000 / 6) and whose last item is a *_lo action"""
    if isinstance(o, dict):
        s = o.get("sequence")
        if (isinstance(s, list) and s and s[-1].get("action", {}).get("name", "").endswith("_lo")
                and s[0].get("inverter", {}).get("condition", {}).get("name") == "low_altitude"):
            out.append(o)
        for v in o.values():
            lo_seqs(v, out)
    elif isinstance(o, list):
        for v in o:
            lo_seqs(v, out)
    return out


def edit(t, g=None, gun=False):
    n = 0
    for i in MODES:
        for o in lo_seqs(t["selector"][i], []):
            s = o["sequence"]
            s.insert(1, copy.deepcopy(NF))
            a = s[-1]["action"]
            if g is not None:
                a["g_burst"] = g
            if gun:
                # the selector that holds this _lo sequence gets the gun twin in front of it
                o["_gun"] = {"sequence": copy.deepcopy(s[:-1]) + [
                    {"condition": {"name": "in_gun_envelope", "range_ft": 3000, "ata_deg": 30}},
                    {"condition": {"name": "foe_above", "min_ft": 300}},
                    {"action": {"pursuit": "pure", "g_burst": 1.0, "g_full_ata_deg": 20, "aim_above_ft": 0,
                                "track_rng_ft": 3000, "track_ata_deg": 30, "name": a["name"] + "_gun"}}]}
            n += 1
    if gun:
        def lift(o):
            if isinstance(o, dict):
                for v in o.values():
                    lift(v)
                sel = o.get("selector")
                if isinstance(sel, list):
                    k = 0
                    while k < len(sel):
                        if isinstance(sel[k], dict) and "_gun" in sel[k]:
                            sel.insert(k, sel[k].pop("_gun"))
                            k += 1
                        k += 1
            elif isinstance(o, list):
                for v in o:
                    lift(v)
        lift(t)
    assert n == 17, n  # 4 x 3 (b2b) + 3 (neutral) + 2 (pdef)


VARIANTS = {"fax_fa": lambda t: edit(t), "fax_fag": lambda t: edit(t, 1.0), "fax_fgg": lambda t: edit(t, 1.0, True)}


def build(name):
    src = yaml.safe_load(open(SRC, encoding="utf-8"))
    t = copy.deepcopy(src)
    VARIANTS[name](t)
    assert "_gun:" not in yaml.safe_dump(t)  # no leftover marker key (names like ot_gun_track are fine)
    t["agent_name"] = name
    diff = [k for k, (a, b) in enumerate(zip(src["selector"], t["selector"])) if a != b]
    assert diff == list(MODES) and len(src["selector"]) == len(t["selector"]) and src["doctrine"] == t["doctrine"], diff
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: cmb1_a5rl7 + FAX recovery fix (lab/r2_tools/mk_fax.py; top children 0-3, 5, 6 only)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


def asm(spec):
    """fax_asm = cmb1_a5rl7 with each passing scenario's mode subtree taken from its lead: n -> 5, p -> 6, b -> 0-3"""
    src = yaml.safe_load(open(SRC, encoding="utf-8"))
    t = copy.deepcopy(src)
    kids = dict(n=(5,), p=(6,), b=(0, 1, 2, 3))
    for x, lead in spec.items():
        if lead == "none":
            continue
        L = yaml.safe_load(open(f"{OUT}/{lead}.yaml", encoding="utf-8"))
        for i in kids[x]:
            t["selector"][i] = copy.deepcopy(L["selector"][i])
    t["agent_name"] = "fax_asm"
    want = sorted(i for x, lead in spec.items() if lead != "none" for i in kids[x])
    diff = [k for k, (a, b) in enumerate(zip(src["selector"], t["selector"])) if a != b]
    assert diff == want and src["doctrine"] == t["doctrine"], (diff, want)
    path = f"{OUT}/fax_asm.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# fax_asm: cmb1_a5rl7 + FAX per-scenario leads {spec} (lab/r2_tools/mk_fax.py --asm)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path, diff)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    if sys.argv[1:2] == ["--asm"]:
        asm(dict(a.split("=") for a in sys.argv[2:]))
    else:
        for n in sys.argv[1:] or list(VARIANTS):
            build(n)
