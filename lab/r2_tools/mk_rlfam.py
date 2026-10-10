"""RL-grade opponent FAMILY: randomised trees in the style red_rl shows from the outside (generic, not tick-fitted).

red_rl (training centre since 2026-10-06) = an RL policy trained against the 60 round-1 submissions; it is not
available locally. What its real replays show (acmi14/15/16, our own study only, rulebook 11):
  attack   - AB pursuit that does not run away with speed: 447 -> ~500 KCAS, afterburner toggling (a speed cap),
             nose held 2-13 deg on the target from the perch start, follows a split-S nose-down and keeps ATA 4-10
             deg inside 3,000 ft;
  defense  - afterburner climbing turn (pitch +40..+60 deg) when attacked from the perch;
  head-on  - nose-on approach holding ~1 deg (regulator-free 'stable' tracking).
Each variant draws its parameters at random around those traits so no single policy is the target:

  python lab/r2_tools/mk_rlfam.py --seed 20261009 --n 12 --out lab/archetypes/rlfam_dev
  python lab/r2_tools/mk_rlfam.py --seed 20261010 --n 12 --out lab/archetypes/rlfam_val   (validation only)

--tight (2026-10-10): real red_rl tracked ApexV20's break at ATA 4-7 deg from 5,000 ft in (acmi17 perch_defense
s296029404) where every family member drifted to 10-15 deg (its gun node starts at 3,000 ft; between 3 and 5 kft
only the AB chase points the nose). The tight family opens the gun node at 3,500-5,000 ft, draws g_full_ata 20-25 deg
(the SDK minimum is 20), aim offset +-200 ft and a 480-540 KCAS cap; everything else as above. Non-tight draws are
unchanged (same seed -> same files).
  python lab/r2_tools/mk_rlfam.py --tight --seed 20261011 --n 12 --out lab/archetypes/rltt_dev
  python lab/r2_tools/mk_rlfam.py --tight --seed 20261012 --n 12 --out lab/archetypes/rltt_val   (validation only)
"""
import argparse
import hashlib
import os
import random
import sys

import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)


def C(name, **kw):
    return {"condition": dict(name=name, **kw)} if kw else {"condition": name}


def NOT(c):
    return {"inverter": c}


def seq(*items, action):
    return {"sequence": [*items, {"action": action}]}


def variant(rng, name, tight=False):
    r = lambda a, b: round(rng.uniform(a, b))
    p = dict(floor=r(3000, 4500), look=round(rng.uniform(2.0, 5.0), 1), cap=r(480, 540) if tight else r(470, 530),
             aim=r(-200, 200) if tight else r(-500, 500), gf=r(20, 25) if tight else r(20, 35), gun=rng.choice(["stable", "stable", "track"]), dfn=rng.choice(["zoom", "zoom", "break", "extend"]),
             dfn_rng=r(4000, 7000), zoom=r(3000, 5000), ho=rng.choice(["stable", "stable", "lead"]),
             lead=round(rng.uniform(0.3, 0.8), 1), stall=r(150, 200), ovs=rng.random() < 0.5)
    if tight:      # drawn last and only recorded for tight variants: non-tight files stay byte-identical
        p["gun_rng"] = r(3500, 5000)
    sel = [seq(C("low_altitude", floor_ft=p["floor"], lookahead_s=p["look"]),
               action=dict(pursuit="pure", g_burst=0.8, aim_above_ft=4000, name="deck")),
           seq(C("below_fighting_speed", kcas=p["stall"]),
               action=dict(pursuit="lag", lag_dist_ft=1500, aim_above_ft=-1500, g_burst=0.0, name="stall"))]
    if p["gun"] == "stable":
        gun = dict(pursuit="pure", mode="stable", g_burst=1.0, aim_above_ft=0, name="gun_stable")
    else:
        gun = dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=0, track_rng_ft=3000, track_ata_deg=30,
                   name="gun_track")
    sel.append(seq(C("in_gun_envelope", range_ft=p.get("gun_rng", 3000), ata_deg=30), action=gun))
    dgate = [C("is_defensive", aspect_deg=120), C("nose_far", ata_deg=120), C("merged", range_ft=p["dfn_rng"])]
    if p["dfn"] == "zoom":
        da = dict(pursuit="rundown", g_burst=1.0, aim_above_ft=p["zoom"], name="def_zoom")
    elif p["dfn"] == "break":
        da = dict(pursuit="lag", lag_dist_ft=2000, g_burst=1.0, g_full_ata_deg=20, aim_above_ft=r(-500, 1000),
                  name="def_break")
    else:
        da = dict(pursuit="extend", aim_above_ft=r(0, 1500), name="def_extend")
    sel.append(seq(*dgate, action=da))
    if p["ovs"]:
        sel.append(seq(C("behind_foe", aspect_deg=60), C("overshoot_risk", closure_fps=150, range_ft=2000),
                       action=dict(pursuit="lag", mode="control_zone", cz_range_ft=2000, lag_dist_ft=1500,
                                   aim_above_ft=0, name="ovs")))
    # AB pursuit below the speed cap, regulated pure above it (= afterburner toggling around the cap)
    chase = [C("behind_foe", aspect_deg=90), NOT(C("merged", range_ft=3000))]
    sel.append(seq(*chase, NOT(C("above_fighting_speed", kcas=p["cap"])),
                   action=dict(pursuit="rundown", g_burst=1.0, g_full_ata_deg=p["gf"], aim_above_ft=p["aim"],
                               name="ab_chase")))
    if p["ho"] == "stable":
        ho = dict(pursuit="pure", mode="stable", g_burst=1.0, aim_above_ft=0, name="ho_stable")
    else:
        ho = dict(pursuit="lead", lead_time_s=p["lead"], g_burst=1.0, g_full_ata_deg=20, aim_above_ft=0, name="ho_lead")
    sel.append(seq(C("is_head_on", hca_deg=120), action=ho))
    sel.append({"action": dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=p["gf"], aim_above_ft=p["aim"], name="press")})
    return {"agent_name": name, "selector": sel}, p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--n", type=int, default=12)
    ap.add_argument("--out", required=True)
    ap.add_argument("--tight", action="store_true", help="tight-tracking family (see module doc)")
    a = ap.parse_args()
    from aircombat.engine.factory import load_policy
    rng = random.Random(a.seed)
    os.makedirs(a.out, exist_ok=True)
    lines, man = [], []
    for i in range(a.n):
        stem = f"rlf_{i + 1:02d}"
        t, p = variant(rng, "RLFam" + os.path.basename(a.out) + f"_{i + 1:02d}", a.tight)
        path = os.path.join(a.out, stem + ".yaml")
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"# GENERATED by lab/r2_tools/mk_rlfam.py --seed {a.seed} - RL-grade style family member, not fitted\n")
            f.write("# params: " + ", ".join(f"{k}={v}" for k, v in p.items()) + "\n")
            yaml.safe_dump(t, f, sort_keys=False)
        load_policy(path)
        rel = os.path.relpath(path, ROOT).replace(chr(92), "/")
        lines.append(f"{rel}  # RLFAM {p['dfn']} gun={p['gun']} cap={p['cap']}")
        man.append(f"{hashlib.sha1(open(path, 'rb').read()).hexdigest()}  {stem}.yaml")
    open(a.out.rstrip("/") + ".txt", "w", encoding="utf-8").write("\n".join(lines) + "\n")
    open(os.path.join(a.out, "MANIFEST.txt"), "w", encoding="utf-8").write("\n".join(man) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
