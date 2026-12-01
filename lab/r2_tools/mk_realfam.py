"""REAL-FIELD opponent families: randomised trees whose STYLE ranges come from aggregate observations of the real
round-2 field (lab/results/real_r2_feat.jsonl, 118 attacks + 118 defenses by 59 teams; lab/r2_tools/r2feat.py).

Rulebook 11: replays may be used for our own preparation, but never as training / distillation data for a model,
and an opponent's design is protected (11.2: infer intent from the manoeuvres). So nothing here is fitted to a
replay or to a team: each family is a hand-written DSL tree for a style seen from the outside, and every parameter is
drawn at random from a range that brackets the observed aggregate (min..max over all teams), so no member is a copy
of anybody. Observed styles (stage-1, 2 seeds; medians):

  attack  press   64 %  no afterburner, 442-466 KCAS (engine cap of non-AB pursuits), follows our extension and
                        takes the head-on pass after our reversal holding ATA < 2-4 deg at 3 kft
          ab_cap  15 %  AB from the start then toggling at a 490-540 KCAS cap, Nz 3-6 following the defender's
                        break, dives 4-11 kft in 30 s; reaches 3 kft in ~10-26 s
          ab_full 21 %  AB to 550-650 KCAS, nose-low (pitch -10..-22), overshoots more often
  defend  break   63 %  hard turn (Nz ~5, 135-170 deg in 10 s), often nose-up first (pitch +20..+30)
          zoom    20 %  AB climbing turn / zoom (pitch 50-90)
          extend   9 %  AB straight run, slightly nose-low (pitch -2..-7), 600+ KCAS at 30 s - longest survivors
          dive     9 %  AB descending run (pitch -7..-15, -5 kft in 30 s), one 300 s escape
  every member also gets a head-on style (stable nose-on / short lead / default aim offset), a gun node, a deck
  guard (2,500-5,000 ft) and optional overshoot control, so the same trees serve neutral_duel too.

  python lab/r2_tools/mk_realfam.py --seed 20261013 --n 36 --out lab/archetypes/rf_dev
  python lab/r2_tools/mk_realfam.py --seed 20261014 --n 36 --out lab/archetypes/rf_val    (validation only)
  python lab/r2_tools/mk_realfam.py --seed 20261015 --n 36 --out lab/archetypes/rf_test   (release gate only)
Styles are STRATIFIED (each attack, defense and head-on style equally often, independently shuffled) so the rare but
dangerous ab_cap style is well covered; real-field proportions (ATTACK weights) are applied when scoring, not here.
"""
import argparse
import hashlib
import os
import random
import sys

import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)
ATTACK = (("press", 0.64), ("ab_cap", 0.15), ("ab_full", 0.21))
DEFEND = ("break", "zoom", "extend", "dive")
HEADON = ("stable", "lead", "aimoff")


def C(name, **kw):
    return {"condition": dict(name=name, **kw)} if kw else {"condition": name}


def NOT(c):
    return {"inverter": c}


def seq(*items, action):
    return {"sequence": [*items, {"action": action}]}


def styles(rng, n, names):
    """n labels with every style equally often (stratified), in random order."""
    out = [names[i % len(names)] for i in range(n)]
    rng.shuffle(out)
    return out


def variant(rng, name, att, dfn, ho):
    r = lambda a, b: int(round(rng.uniform(a, b) / 50.0) * 50)
    p = dict(att=att, dfn=dfn, ho=ho,
             floor=r(2500, 5000), look=round(rng.uniform(1.5, 5.0), 1), gf=rng.randint(20, 35),
             aim=r(-300, 300), gun=rng.choice(["stable", "track", "track"]), gun_rng=r(3000, 4500),
             ovs=rng.random() < 0.5, stall=r(150, 200))
    if p["att"] == "ab_cap":
        p["cap"] = r(490, 540)
    elif p["att"] == "ab_full":
        p["cap"] = r(560, 650)
        p["dive"] = r(-2500, 0)
    else:
        p["lead"] = rng.choice([0.0, 0.0, round(rng.uniform(0.2, 0.8), 1)])
    p["dfn_rng"] = r(3500, 8000)
    if p["dfn"] == "break":
        p["dfn_aim"] = r(-1000, 2000)
        p["lagd"] = r(1000, 3000)
    elif p["dfn"] == "zoom":
        p["dfn_aim"] = r(2500, 5000)
    elif p["dfn"] == "extend":
        p["dfn_aim"] = r(-1500, 500)
        p["ext_out"] = r(9000, 18000)        # stop running beyond this range (then the attack nodes turn back in)
    else:
        p["dfn_aim"] = r(-5000, -2500)
        p["ext_out"] = r(9000, 18000)
    if p["ho"] == "lead":
        p["ho_lead"] = round(rng.uniform(0.2, 0.8), 1)
    elif p["ho"] == "aimoff":
        p["ho_aim"] = r(150, 750)
    p["ho_rng"] = r(5000, 9000)

    sel = [seq(C("low_altitude", floor_ft=p["floor"], lookahead_s=p["look"]),
               action=dict(pursuit="pure", g_burst=0.8, aim_above_ft=4000, name="deck")),
           seq(C("below_fighting_speed", kcas=p["stall"]),
               action=dict(pursuit="lag", lag_dist_ft=1500, aim_above_ft=-1500, g_burst=0.0, name="stall"))]
    if p["gun"] == "stable":
        gun = dict(pursuit="pure", mode="stable", g_burst=1.0, aim_above_ft=0, name="gun_stable")
    else:
        gun = dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=0, track_rng_ft=3000,
                   track_ata_deg=30, name="gun_track")
    sel.append(seq(C("in_gun_envelope", range_ft=p["gun_rng"], ata_deg=30), action=gun))
    # head-on approach (also the neutral_duel opening)
    if p["ho"] == "stable":
        ho = dict(pursuit="pure", mode="stable", g_burst=1.0, aim_above_ft=0, name="ho_stable")
    elif p["ho"] == "lead":
        ho = dict(pursuit="lead", lead_time_s=p["ho_lead"], g_burst=1.0, g_full_ata_deg=20, aim_above_ft=0,
                  name="ho_lead")
    else:
        ho = dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=p["gf"], aim_above_ft=p["ho_aim"], name="ho_aimoff")
    sel.append(seq(C("is_head_on", hca_deg=120), C("merged", range_ft=p["ho_rng"]), action=ho))
    # defense (attacker in our rear hemisphere, nose far from it)
    dgate = [C("is_defensive", aspect_deg=120), C("nose_far", ata_deg=120)]
    if p["dfn"] == "break":
        sel.append(seq(*dgate, C("merged", range_ft=p["dfn_rng"]),
                       action=dict(pursuit="lag", lag_dist_ft=p["lagd"], g_burst=1.0, g_full_ata_deg=20,
                                   aim_above_ft=p["dfn_aim"], name="def_break")))
    elif p["dfn"] == "zoom":
        sel.append(seq(*dgate, C("merged", range_ft=p["dfn_rng"]),
                       action=dict(pursuit="rundown", g_burst=1.0, aim_above_ft=p["dfn_aim"], name="def_zoom")))
    else:
        sel.append(seq(*dgate, C("merged", range_ft=p["ext_out"]),
                       action=dict(pursuit="extend", aim_above_ft=p["dfn_aim"], name=f"def_{p['dfn']}")))
    if p["ovs"]:
        sel.append(seq(C("behind_foe", aspect_deg=60), C("overshoot_risk", closure_fps=150, range_ft=2000),
                       action=dict(pursuit="lag", mode="control_zone", cz_range_ft=2000, lag_dist_ft=1500,
                                   aim_above_ft=0, name="ovs")))
    # attack chase from the rear hemisphere
    chase = [C("behind_foe", aspect_deg=90), NOT(C("merged", range_ft=3000))]
    if p["att"] == "press":
        if p["lead"]:
            act = dict(pursuit="lead", lead_time_s=p["lead"], g_burst=1.0, g_full_ata_deg=p["gf"],
                       aim_above_ft=p["aim"], name="press_lead")
        else:
            act = dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=p["gf"], aim_above_ft=p["aim"], name="press_pure")
        sel.append(seq(*chase, action=act))
    else:
        aim = p["aim"] + p.get("dive", 0)
        sel.append(seq(*chase, NOT(C("above_fighting_speed", kcas=p["cap"])),
                       action=dict(pursuit="rundown", g_burst=1.0, g_full_ata_deg=p["gf"], aim_above_ft=aim,
                                   name="ab_chase")))
    sel.append({"action": dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=p["gf"], aim_above_ft=p["aim"],
                               name="press")})
    return {"agent_name": name, "selector": sel}, p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--n", type=int, default=36)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from aircombat.engine.factory import load_policy
    rng = random.Random(a.seed)
    os.makedirs(a.out, exist_ok=True)
    lines, man = [f"# real-field families (lab/r2_tools/mk_realfam.py --seed {a.seed}); group = ATTACK_DEFENSE"], []
    plan = list(zip(styles(rng, a.n, [k for k, _ in ATTACK]), styles(rng, a.n, DEFEND), styles(rng, a.n, HEADON)))
    for i, (att, dfn, ho) in enumerate(plan):
        stem = f"rf_{i + 1:02d}"
        t, p = variant(rng, "RealFam" + os.path.basename(a.out.rstrip("/")) + f"_{i + 1:02d}", att, dfn, ho)
        path = os.path.join(a.out, stem + ".yaml")
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"# GENERATED by lab/r2_tools/mk_realfam.py --seed {a.seed} - style family member, not fitted\n")
            f.write("# params: " + ", ".join(f"{k}={v}" for k, v in p.items()) + "\n")
            yaml.safe_dump(t, f, sort_keys=False)
        load_policy(path)
        rel = os.path.relpath(path, ROOT).replace(chr(92), "/")
        lines.append(f"{rel}  # {p['att'].upper()}_{p['dfn'].upper()}")
        man.append(f"{hashlib.sha1(open(path, 'rb').read()).hexdigest()}  {stem}.yaml")
    open(a.out.rstrip("/") + ".txt", "w", encoding="utf-8").write("\n".join(lines) + "\n")
    open(os.path.join(a.out, "MANIFEST.txt"), "w", encoding="utf-8").write("\n".join(man) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
