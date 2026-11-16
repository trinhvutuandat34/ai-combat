"""BUTTERFLY opponent families (round 3, lab/R3_BF_PLAN.md P1): a real-field base tree (mk_realfam.variant: deck
guard, gun, head-on, defense, chase) with a butterfly opening layer the way a team that read the R3 notice might fly
it. Hand-written DSL styles, random parameters, nothing fitted to replays or to our results (rulebook 11).
Three opening dimensions, each stratified (equal counts, independently shuffled):

  turn-in  direct   - base tree turns straight in (pure pursuit)
           lead     - lead-pursuit turn-in (lead 1.0-2.5 s, full G) until the nose is within 45 deg
           delay    - extend outward for 2-6 s (speed first), then the base tree
           oblique  - turn in with the aim point 2,000-4,000 ft above or below the foe (vertical turn-in)
  merge    trade    - base head-on / gun nodes (shoot whatever the cone allows)
           precise  - before 60 s: pure stable nose-on, aim 0, in every head-on pass (< 2 deg tier)
           deny     - before 60 s: refuse head-on trades inside 9 kft (lag pass offset 1,000-2,500 ft vertically)
  late     none     - base gun node (ATA 30 gate)
           phased   - gun gate follows the open cone (10 deg until 60 s, 20 until 180 s, then 30) and an AB
                      rundown chase from 150 s (contact insurance)
Time gates use the v3.10.0 `elapsed` condition (inverter = "before T").

  python lab/r2_tools/mk_bffam.py --seed 20261111 --n 36 --out lab/archetypes/bf_dev
  python lab/r2_tools/mk_bffam.py --seed 20261112 --n 36 --out lab/archetypes/bf_val    (validation only)
  python lab/r2_tools/mk_bffam.py --seed 20261113 --n 36 --out lab/archetypes/bf_test   (release gate only)
"""
import argparse
import hashlib
import os
import random
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mk_realfam import ATTACK, DEFEND, HEADON, C, NOT, ROOT, seq, styles, variant  # noqa: E402

TURNIN = ("direct", "lead", "delay", "oblique")
MERGE = ("trade", "precise", "deny")
LATE = ("none", "phased")


def before(t):
    return NOT(C("elapsed", min_s=t))


def opening(rng, base, turnin, merge, late):
    r = lambda a, b: int(round(rng.uniform(a, b) / 50.0) * 50)
    sel = base["selector"]
    p = dict(turnin=turnin, merge=merge, late=late)
    head = sel[:2]                                   # deck + stall guards stay first
    gi = next(i for i, n in enumerate(sel) if "in_gun_envelope" in yaml.safe_dump(n))
    gun_node = sel[gi]
    rest = [n for i, n in enumerate(sel) if i >= 2 and i != gi]
    pre_gun, gun, post_gun = [], [gun_node], []
    if merge == "precise":
        pre_gun.append(seq(before(60), C("is_head_on", hca_deg=120), C("merged", range_ft=9000),
                           action=dict(pursuit="pure", mode="stable", g_burst=1.0, aim_above_ft=0, name="bf_precise")))
    elif merge == "deny":
        p["deny_off"] = r(1000, 2500) * rng.choice([-1, 1])
        pre_gun.append(seq(before(60), C("is_head_on", hca_deg=120), C("merged", range_ft=9000),
                           action=dict(pursuit="lag", lag_dist_ft=2000, g_burst=0.5, aim_above_ft=p["deny_off"],
                                       name="bf_deny")))
    if late == "phased":
        act = gun_node["sequence"][-1]["action"]
        rng_ft = gun_node["sequence"][0]["condition"]["range_ft"]
        gun = [seq(C("elapsed", min_s=180), C("in_gun_envelope", range_ft=rng_ft, ata_deg=30), action=dict(act)),
               seq(C("elapsed", min_s=60), C("in_gun_envelope", range_ft=rng_ft, ata_deg=20), action=dict(act)),
               seq(C("in_gun_envelope", range_ft=rng_ft, ata_deg=10), action=dict(act))]
        p["late_cap"] = r(480, 600)
        post_gun.append(seq(C("elapsed", min_s=150), NOT(C("above_fighting_speed", kcas=p["late_cap"])),
                            action=dict(pursuit="rundown", g_burst=1.0, g_full_ata_deg=25, aim_above_ft=0,
                                        name="bf_late_press")))
    if turnin == "lead":
        p["ti_lead"] = round(rng.uniform(1.0, 2.5), 1)
        post_gun.append(seq(before(30), C("nose_far", ata_deg=45),
                            action=dict(pursuit="lead", lead_time_s=p["ti_lead"], g_burst=1.0, g_full_ata_deg=20,
                                        aim_above_ft=0, name="bf_ti_lead")))
    elif turnin == "delay":
        p["ti_delay"] = round(rng.uniform(2.0, 6.0), 1)
        pre_gun.insert(0, seq(before(p["ti_delay"]), action=dict(pursuit="extend", aim_above_ft=0, name="bf_ti_delay")))
    elif turnin == "oblique":
        p["ti_aim"] = r(2000, 4000) * rng.choice([-1, 1])
        post_gun.append(seq(before(30), C("nose_far", ata_deg=45),
                            action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=p["ti_aim"],
                                        name="bf_ti_oblique")))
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
    lines, man = [f"# butterfly families (lab/r2_tools/mk_bffam.py --seed {a.seed}); group = TURNIN_MERGE_LATE"], []
    plan = list(zip(styles(rng, a.n, [k for k, _ in ATTACK]), styles(rng, a.n, DEFEND), styles(rng, a.n, HEADON),
                    styles(rng, a.n, TURNIN), styles(rng, a.n, MERGE), styles(rng, a.n, LATE)))
    for i, (att, dfn, ho, ti, mg, lt) in enumerate(plan):
        stem = f"bf_{i + 1:02d}"
        base, bp = variant(rng, f"BflyFam_{tag}_{i + 1:02d}", att, dfn, ho)
        t, op = opening(rng, base, ti, mg, lt)
        path = os.path.join(a.out, stem + ".yaml")
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"# GENERATED by lab/r2_tools/mk_bffam.py --seed {a.seed} - style family member, not fitted\n")
            f.write("# params: " + ", ".join(f"{k}={v}" for k, v in {**op, **bp}.items()) + "\n")
            yaml.safe_dump(t, f, sort_keys=False)
        load_policy(path)
        rel = os.path.relpath(path, ROOT).replace(chr(92), "/")
        lines.append(f"{rel}  # BF_{ti.upper()}_{mg.upper()}_{lt.upper()}")
        man.append(f"{hashlib.sha1(open(path, 'rb').read()).hexdigest()}  {stem}.yaml")
    open(a.out.rstrip("/") + ".txt", "w", encoding="utf-8").write("\n".join(lines) + "\n")
    open(os.path.join(a.out, "MANIFEST.txt"), "w", encoding="utf-8").write("\n".join(man) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
