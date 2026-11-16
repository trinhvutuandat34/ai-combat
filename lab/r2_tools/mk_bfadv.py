"""ADVERSARIAL butterfly opponents (lab/R3_BF_PLAN.md loop): trees built to exploit OUR measured weaknesses, not fitted to
any replay. V20 baseline (lab/results/bf_dev.jsonl): the 3-node pure trackers a4_press_a / a4_press_b / a1_noseon_b beat
ApexV20 10/12 each - pass 1 is an even nose-on race (~70 HP each) and on pass 2 V20's approach lead (0.5 s) and its
climbing one-circle turn lose the last few HP to a foe that keeps pure aim on our current position. This family
varies that recipe (pure / stable gun, head-on gate, turn-in offset, post-merge turn, deck floor) so a candidate must
beat the whole neighbourhood of the exploit, not three fixed trees.

  python lab/r2_tools/mk_bfadv.py --seed 20261121 --n 24 --out lab/archetypes/adv_dev
  python lab/r2_tools/mk_bfadv.py --seed 20261122 --n 24 --out lab/archetypes/adv_val    (validation only)
  python lab/r2_tools/mk_bfadv.py --seed 20261123 --n 24 --out lab/archetypes/adv_test   (release gate only)
"""
import argparse
import hashlib
import os
import random
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mk_realfam import C, NOT, ROOT, seq, styles  # noqa: E402

GUN = ("track", "stable")
TURNIN = ("direct", "low", "high", "ab")
POST = ("none", "slice", "lead", "climb")


def member(rng, name, gun, ti, post):
    r = lambda a, b: int(round(rng.uniform(a, b) / 50.0) * 50)
    p = dict(gun=gun, turnin=ti, post=post, floor=r(2500, 4500), look=round(rng.uniform(2.0, 5.0), 1),
             gf=rng.randint(20, 35), ho_hca=rng.choice([120, 135, 150]), ho_rng=r(5000, 9000),
             stall=r(150, 200))
    sel = [seq(C("low_altitude", floor_ft=p["floor"], lookahead_s=p["look"]),
               action=dict(pursuit="pure", g_burst=0.8, aim_above_ft=4000, name="deck")),
           seq(C("below_fighting_speed", kcas=p["stall"]),
               action=dict(pursuit="lag", lag_dist_ft=1500, aim_above_ft=-1500, g_burst=0.0, name="stall"))]
    if gun == "stable":
        g = dict(pursuit="pure", mode="stable", g_burst=1.0, aim_above_ft=0, name="gun_stable")
    else:
        g = dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=0, track_rng_ft=3000, track_ata_deg=30,
                 name="gun_track")
    sel.append(seq(C("in_gun_envelope", range_ft=3000, ata_deg=30), action=g))
    if ti != "direct":
        p["ti_rng"] = r(4000, 8000)
        if ti == "ab":
            act = dict(pursuit="rundown", lead_time_s=0.0, g_burst=1.0, g_full_ata_deg=20, aim_above_ft=0)
        else:
            p["ti_aim"] = r(500, 2500) * (-1 if ti == "low" else 1)
            act = dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=p["ti_aim"])
        sel.append(seq(NOT(C("elapsed", min_s=20)), NOT(C("merged", range_ft=p["ti_rng"])), action=dict(act, name="turnin")))
    sel.append(seq(C("is_head_on", hca_deg=p["ho_hca"]), C("merged", range_ft=p["ho_rng"]),
                   action=dict(pursuit="pure", mode="stable", g_burst=1.0, aim_above_ft=0, name="rush")
                   if rng.random() < 0.5 else
                   dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=p["gf"], aim_above_ft=0, name="rush")))
    if post != "none":
        if post == "slice":
            p["post_aim"] = r(-2000, -500)
            act = dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=p["post_aim"])
        elif post == "climb":
            p["post_aim"] = r(500, 1500)
            act = dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=p["post_aim"])
        else:
            p["post_lead"] = round(rng.uniform(0.5, 1.5), 1)
            act = dict(pursuit="lead", lead_time_s=p["post_lead"], g_burst=1.0, g_full_ata_deg=20, aim_above_ft=0)
        sel.append(seq(C("nose_far", ata_deg=60), C("merged", range_ft=6000), action=dict(act, name="turnaround")))
    sel.append({"action": dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=p["gf"], aim_above_ft=0, name="press")})
    return {"agent_name": name, "selector": sel}, p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--n", type=int, default=24)
    ap.add_argument("--out", required=True)
    ap.add_argument("--slow", action="store_true",
                    help="SLOW-TURNER variant (2026-10-25 scrims: real opponents drop to 200-290 kt after pass 1 and "
                         "out-point us on pass 2): doctrine fighting band capped at 325-350 KCAS, corner 330-360")
    ap.add_argument("--split", action="store_true",
                    help="SPLIT-S variant (2026-10-25 scrims: after the merge the foe split-S's down at 7.5 G while we "
                         "loop up): right after a pass, a committed nose-low pull (aim 3,000-5,000 ft below us, 4-8 s)")
    a = ap.parse_args()
    from aircombat.engine.factory import load_policy
    rng = random.Random(a.seed)
    os.makedirs(a.out, exist_ok=True)
    tag = os.path.basename(a.out.rstrip("/"))
    lines, man = [f"# adversarial pure trackers (lab/r2_tools/mk_bfadv.py --seed {a.seed}); group = ADV_GUN_TURNIN_POST"], []
    plan = list(zip(styles(rng, a.n, GUN), styles(rng, a.n, TURNIN), styles(rng, a.n, POST)))
    for i, (g, ti, po) in enumerate(plan):
        stem = f"adv_{i + 1:02d}"
        t, p = member(rng, f"Adv_{tag}_{i + 1:02d}", g, ti, po)
        if a.split:
            p["split_aim"] = -int(round(rng.uniform(3000, 5000) / 50) * 50)
            p["split_s"] = round(rng.uniform(4.0, 8.0), 1)
            node = {"commit": {"name": "split_s", "duration_s": p["split_s"], "cooldown_s": 20.0,
                               "child": seq(C("nose_far", ata_deg=90), C("merged", range_ft=3000),
                                            action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20,
                                                        aim_above_ft=p["split_aim"], name="split_s"))}}
            t["selector"].insert(2, node)
        if a.slow:
            p["fk_hi"] = int(round(rng.uniform(325, 350) / 5) * 5)
            p["corner_lo"] = int(round(rng.uniform(330, 360) / 5) * 5)
            t["doctrine"] = {"fighting_kts_lo": 325, "fighting_kts_hi": p["fk_hi"], "corner_kcas_lo": p["corner_lo"]}
        path = os.path.join(a.out, stem + ".yaml")
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"# GENERATED by lab/r2_tools/mk_bfadv.py --seed {a.seed} - adversarial family member, not fitted\n")
            f.write("# params: " + ", ".join(f"{k}={v}" for k, v in p.items()) + "\n")
            yaml.safe_dump(t, f, sort_keys=False)
        load_policy(path)
        rel = os.path.relpath(path, ROOT).replace(chr(92), "/")
        lines.append(f"{rel}  # {'SPLIT' if a.split else 'SLOW' if a.slow else 'ADV'}_{g.upper()}_{ti.upper()}_{po.upper()}")
        man.append(f"{hashlib.sha1(open(path, 'rb').read()).hexdigest()}  {stem}.yaml")
    open(a.out.rstrip("/") + ".txt", "w", encoding="utf-8").write("\n".join(lines) + "\n")
    open(os.path.join(a.out, "MANIFEST.txt"), "w", encoding="utf-8").write("\n".join(man) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
