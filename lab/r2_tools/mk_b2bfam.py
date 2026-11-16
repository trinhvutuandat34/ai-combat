"""BACK_TO_BACK opponent families (round 4, lab/R4_PLAN.md): a real-field base tree (mk_realfam.variant: deck guard,
gun, head-on, defense, chase) with a back_to_back opening layer the way a team that read the R4 notice might fly it.
Hand-written DSL styles, random parameters, nothing fitted to replays or to our results (rulebook 11).
Start: noses opposite, foe at our left-rear, ATA 139 deg both, 4,610 ft, four energy cells (seed % 4).
Four opening dimensions, each stratified (equal counts, independently shuffled):

  turn     direct   - base tree turns straight round (its own pursuit)
           lead     - lead-pursuit turn (lead 1.0-2.5 s, full G) until the nose is within 45 deg
           up       - turn with the aim point 2,000-5,000 ft ABOVE the foe (vertical / oblique up)
           down     - turn with the aim point 2,000-5,000 ft BELOW the foe (nose-low slice)
           delay    - extend 2-6 s first (separation for a head-on), then the base tree
           sustain  - pure, g_burst 0 (sustained envelope, energy kept), soft G knee 40-60 deg
  adapt    none     - the same opening in every energy cell
           cell     - in the LOW cells (below 11,000 ft at the turn) a level, half-burst pure turn instead
  merge    trade / precise / deny   (as mk_bffam: shoot / pure stable nose-on / refuse head-on inside 9 kft)
  late     none / phased            (as mk_bffam: gun gate follows the open cone + AB rundown from 150 s)
Time gates use the `elapsed` condition (inverter = "before T").

  python lab/r2_tools/mk_b2bfam.py --seed 20261201 --n 36 --out lab/archetypes/b2b_dev
  python lab/r2_tools/mk_b2bfam.py --seed 20261202 --n 36 --out lab/archetypes/b2b_val    (validation only)
  python lab/r2_tools/mk_b2bfam.py --seed 20261203 --n 36 --out lab/archetypes/b2b_test   (release gate only)
"""
import argparse
import hashlib
import os
import random
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mk_realfam import ATTACK, DEFEND, HEADON, C, NOT, ROOT, seq, styles, variant  # noqa: E402

TURN = ("direct", "lead", "up", "down", "delay", "sustain")
ADAPT = ("none", "cell")
MERGE = ("trade", "precise", "deny")
LATE = ("none", "phased")


def before(t):
    return NOT(C("elapsed", min_s=t))


def opening(rng, base, turn, adapt, merge, late):
    r = lambda a, b: int(round(rng.uniform(a, b) / 50.0) * 50)
    sel = base["selector"]
    p = dict(turn=turn, adapt=adapt, merge=merge, late=late)
    head = sel[:2]                                   # deck + stall guards stay first
    gi = next(i for i, n in enumerate(sel) if "in_gun_envelope" in yaml.safe_dump(n))
    gun_node = sel[gi]
    rest = [n for i, n in enumerate(sel) if i >= 2 and i != gi]
    pre_gun, gun, post_gun = [], [gun_node], []
    if merge == "precise":
        pre_gun.append(seq(before(60), C("is_head_on", hca_deg=120), C("merged", range_ft=9000),
                           action=dict(pursuit="pure", mode="stable", g_burst=1.0, aim_above_ft=0, name="bb_precise")))
    elif merge == "deny":
        p["deny_off"] = r(1000, 2500) * rng.choice([-1, 1])
        pre_gun.append(seq(before(60), C("is_head_on", hca_deg=120), C("merged", range_ft=9000),
                           action=dict(pursuit="lag", lag_dist_ft=2000, g_burst=0.5, aim_above_ft=p["deny_off"],
                                       name="bb_deny")))
    if late == "phased":
        act = gun_node["sequence"][-1]["action"]
        rng_ft = gun_node["sequence"][0]["condition"]["range_ft"]
        gun = [seq(C("elapsed", min_s=180), C("in_gun_envelope", range_ft=rng_ft, ata_deg=30), action=dict(act)),
               seq(C("elapsed", min_s=60), C("in_gun_envelope", range_ft=rng_ft, ata_deg=20), action=dict(act)),
               seq(C("in_gun_envelope", range_ft=rng_ft, ata_deg=10), action=dict(act))]
        p["late_cap"] = r(480, 600)
        post_gun.append(seq(C("elapsed", min_s=150), NOT(C("above_fighting_speed", kcas=p["late_cap"])),
                            action=dict(pursuit="rundown", g_burst=1.0, g_full_ata_deg=25, aim_above_ft=0,
                                        name="bb_late_press")))
    turn_gate = (before(30), C("nose_far", ata_deg=45))
    if adapt == "cell":
        post_gun.append(seq(*turn_gate, C("low_altitude", floor_ft=11000),
                            action=dict(pursuit="pure", g_burst=0.5, g_full_ata_deg=30, aim_above_ft=0,
                                        name="bb_low_level")))
    if turn == "lead":
        p["t_lead"] = round(rng.uniform(1.0, 2.5), 1)
        post_gun.append(seq(*turn_gate, action=dict(pursuit="lead", lead_time_s=p["t_lead"], g_burst=1.0,
                                                    g_full_ata_deg=20, aim_above_ft=0, name="bb_turn_lead")))
    elif turn in ("up", "down"):
        p["t_aim"] = r(2000, 5000) * (1 if turn == "up" else -1)
        post_gun.append(seq(*turn_gate, action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20,
                                                    aim_above_ft=p["t_aim"], name=f"bb_turn_{turn}")))
    elif turn == "sustain":
        p["t_knee"] = r(40, 60)
        post_gun.append(seq(*turn_gate, action=dict(pursuit="pure", g_burst=0.0, g_full_ata_deg=p["t_knee"],
                                                    aim_above_ft=0, name="bb_turn_sustain")))
    elif turn == "delay":
        p["t_delay"] = round(rng.uniform(2.0, 6.0), 1)
        pre_gun.insert(0, seq(before(p["t_delay"]), action=dict(pursuit="extend", aim_above_ft=0, name="bb_delay")))
    base["selector"] = head + pre_gun + gun + post_gun + rest
    return base, p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--n", type=int, default=36)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from aircombat.engine.factory import load_policy
    rng = random.Random(a.seed)
    os.makedirs(a.out, exist_ok=True)
    tag = os.path.basename(a.out.rstrip("/"))
    lines, man = [f"# back_to_back families (lab/r2_tools/mk_b2bfam.py --seed {a.seed}); group = TURN_ADAPT_MERGE_LATE"], []
    plan = list(zip(styles(rng, a.n, [k for k, _ in ATTACK]), styles(rng, a.n, DEFEND), styles(rng, a.n, HEADON),
                    styles(rng, a.n, TURN), styles(rng, a.n, ADAPT), styles(rng, a.n, MERGE), styles(rng, a.n, LATE)))
    for i, (att, dfn, ho, tu, ad, mg, lt) in enumerate(plan):
        stem = f"bb_{i + 1:02d}"
        base, bp = variant(rng, f"B2bFam_{tag}_{i + 1:02d}", att, dfn, ho)
        t, op = opening(rng, base, tu, ad, mg, lt)
        path = os.path.join(a.out, stem + ".yaml")
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"# GENERATED by lab/r2_tools/mk_b2bfam.py --seed {a.seed} - style family member, not fitted\n")
            f.write("# params: " + ", ".join(f"{k}={v}" for k, v in {**op, **bp}.items()) + "\n")
            yaml.safe_dump(t, f, sort_keys=False)
        load_policy(path)
        rel = os.path.relpath(path, ROOT).replace(chr(92), "/")
        lines.append(f"{rel}  # BB_{tu.upper()}_{ad.upper()}_{mg.upper()}_{lt.upper()}")
        man.append(f"{hashlib.sha1(open(path, 'rb').read()).hexdigest()}  {stem}.yaml")
    open(a.out.rstrip("/") + ".txt", "w", encoding="utf-8").write("\n".join(lines) + "\n")
    open(os.path.join(a.out, "MANIFEST.txt"), "w", encoding="utf-8").write("\n".join(man) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
