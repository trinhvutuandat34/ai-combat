"""GAP families for the butterfly pool (pool audit 2026-10-27): styles that no generator in lab/r2_tools produces on
purpose. Hand-written DSL styles, every parameter drawn at random from a wide range; nothing fitted to a replay, a team
or to our results (rulebook 11). Each family rides on an existing base tree (stratified): `adv` = mk_bfadv.member core
(pure tracker, post='none') or `rf` = mk_realfam.variant (real-field base).

  abt    AB TURN-AROUND: right after a pass (and only above 300-340 KCAS), a committed max-thrust (rundown) turn in a
         drawn plane up (aim +1,000..+3,000, lead 0) | oblique (aim +500..+1,500, lead 0.5-1.5) | level
         (aim -500..+500) | down (aim -1,500..-3,500); then an optional dive-in node from above.
         (v1 drew up +3,000..+5,000: sanity game abt_04 bled to 195 kt at the top and lost 0:100 -> narrowed)
  roll   EARLY ROLLER: on a head-on pass (HCA >= 120-150), inside 1,500-3,000 ft and still closing, commit the re-entry
         turn BEFORE the merge: down (aim -2,500..-5,000) | up (aim +2,000..+4,000) | flat (lead turn, lead 1.5-3.0 s);
         gentle G knee (g_full_ata 30-90) so the nose leaves the cone late. (v1 HCA gate 160 fired only at 826 ft)
  vreact VERTICAL REACTOR: right after a pass read the foe's vertical motion: opposite (foe climbing -> split down,
         foe diving -> AB pitch up +1,500..+3,500) | follow (foe climbing -> AB pitch up, foe diving -> split down).
  --src LADDER.txt transplants the layer onto existing (strong) trees instead of drawing an adv / rf base (the layer is
         inserted after the leading deck / stall guards; drag replaces every top-level deck guard).
  drag   DECK DRAGGER: absolute-altitude deck recovery (aim_alt floor+3,000..5,000, so recovery never chases a low foe),
         post-merge committed nose-low pulls toward 2,500-4,500 ft MSL with a short cooldown (every merge), and a
         low fight after 10-30 s.
  abv    GUN FROM ABOVE (DSL audit 2026-10-27: the regulate / track_lock law has no gravity term, so the jet below
         pulling up lags ~1 G while the jet above tracks nose-falling at ~1 G; stable mode removes regulate's < 4 deg
         dead zone; lab foes hold 6-9 deg in our pass-1 window, real foes ~1 deg): a stable gun node while the foe is
         150-500 ft below inside 3,000 ft, optionally after a high-late turn-in (aim +1,500..+4,000 until 5-9 kft).
  --fam mix  stratifies abt / roll / vreact / drag / abv over the members (one layer per member).
  --doctrine adds a random doctrine block + dwell_s to every member (diversity overlay).

  python lab/r2_tools/mk_bfgap.py --fam abt --seed S --n 24 --out DIR
  Frozen R3 splits (2026-10-27, drawn before any cycle-7 result; lab/R3_BF_PLAN.md 1b8):
  python lab/r2_tools/mk_bfgap.py --fam mix --seed 20261241 --src lab/archetypes/gapsrc_dev.txt --out lab/archetypes/gapx_dev
  python lab/r2_tools/mk_bfgap.py --fam mix --seed 20261242 --n 20 --out lab/archetypes/gapf_dev
  (val: 20261251 / 20261252 with gapsrc_val, test: 20261261 / 20261262 with gapsrc_test)
"""
import argparse
import hashlib
import os
import random
import sys

import yaml

sys.path.insert(0, r"D:/ai-combat-sdk2/lab/r2_tools")
from mk_realfam import C, NOT, ROOT, seq, styles, variant  # noqa: E402
from mk_bfadv import member as adv_member  # noqa: E402

FAMS = {"abt": ("up", "oblique", "level", "down"), "roll": ("down", "up", "flat"),
        "vreact": ("opposite", "follow"), "drag": ("split", "slice"), "abv": ("gun", "hi_ti")}
sys.path.insert(0, ROOT)
BASES = ("adv", "rf")


def R(rng):
    return lambda a, b: int(round(rng.uniform(a, b) / 50.0) * 50)


def base_tree(rng, name, base):
    if base == "adv":
        t, p = adv_member(rng, name, rng.choice(("track", "stable")), rng.choice(("direct", "low", "high", "ab")), "none")
    else:
        t, p = variant(rng, name, rng.choice(("press", "ab_cap", "ab_full")), rng.choice(("break", "zoom", "extend", "dive")),
                       rng.choice(("stable", "lead", "aimoff")))
    p = {f"b_{k}": v for k, v in p.items()}
    p["base"] = base
    return t, p


def commit(name, d, cd, child):
    return {"commit": {"name": name, "duration_s": d, "cooldown_s": cd, "child": child}}


def guard_end(sel):
    """first top-level index after the leading deck / stall guards"""
    i = 0
    while i < len(sel) and any(k in yaml.safe_dump(sel[i]) for k in ("low_altitude", "below_fighting_speed")) \
            and "elapsed" not in yaml.safe_dump(sel[i]):
        i += 1
    return i


def after_gun(sel):
    """index right after the plain gun node (sequence starting with in_gun_envelope), else before the default action"""
    for i, n in enumerate(sel):
        sq = n.get("sequence") if isinstance(n, dict) else None
        if sq and isinstance(sq[0], dict) and isinstance(sq[0].get("condition"), dict) \
                and sq[0]["condition"].get("name") == "in_gun_envelope":
            return i + 1
    return len(sel) - 1


def gun_index(sel):
    return next(i for i, n in enumerate(sel) if "in_gun_envelope" in yaml.safe_dump(n))


def fam_abt(rng, t, p, plane):
    r = R(rng)
    sel = t["selector"]
    p.update(plane=plane, abt_rng=r(2000, 4000), abt_nf=rng.choice([60, 90, 120]), abt_d=round(rng.uniform(3, 7), 1),
             abt_cd=round(rng.uniform(12, 30), 1))
    if plane == "up":
        p.update(abt_aim=r(1000, 3000), abt_lead=0.0)
    elif plane == "oblique":
        p.update(abt_aim=r(500, 1500), abt_lead=round(rng.uniform(0.5, 1.5), 1))
    elif plane == "level":
        p.update(abt_aim=r(-500, 500), abt_lead=round(rng.uniform(0.0, 1.0), 1))
    else:
        p.update(abt_aim=r(-3500, -1500), abt_lead=0.0)
    act = dict(pursuit="rundown", lead_time_s=p["abt_lead"], g_burst=1.0, g_full_ata_deg=rng.randint(20, 30),
               aim_above_ft=p["abt_aim"], name=f"abt_{plane}")
    p["abt_vmin"] = int(round(rng.uniform(300, 340) / 5) * 5)       # pitch-back only with energy
    node = commit("abt", p["abt_d"], p["abt_cd"],
                  seq(C("merged", range_ft=p["abt_rng"]), C("nose_far", ata_deg=p["abt_nf"]),
                      NOT(C("below_fighting_speed", kcas=p["abt_vmin"])), action=act))
    sel.insert(guard_end(sel), node)
    if rng.random() < 0.5:                       # optional dive-in from above
        p["dive_min"] = r(1000, 2500)
        p["dive_aim"] = r(-500, 0)
        sel.insert(after_gun(sel), seq(C("foe_below", min_ft=p["dive_min"]), NOT(C("merged", range_ft=3000)),
                               action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=p["dive_aim"],
                                           name="abt_dive")))
    return t, p


def fam_roll(rng, t, p, d):
    r = R(rng)
    sel = t["selector"]
    p.update(roll=d, roll_rng=r(1500, 3000), roll_hca=rng.choice([120, 130, 140, 150]), roll_d=round(rng.uniform(2.5, 5.0), 1),
             roll_cd=round(rng.uniform(10, 20), 1), roll_gf=rng.randint(30, 90), roll_gb=round(rng.uniform(0.6, 1.0), 2))
    if d == "down":
        p["roll_aim"] = r(-5000, -2500)
        act = dict(pursuit="pure", aim_above_ft=p["roll_aim"])
    elif d == "up":
        p["roll_aim"] = r(2000, 4000)
        act = dict(pursuit="pure", aim_above_ft=p["roll_aim"])
    else:
        p["roll_lead"] = round(rng.uniform(1.5, 3.0), 1)
        act = dict(pursuit="lead", lead_time_s=p["roll_lead"], aim_above_ft=0)
    act.update(g_burst=p["roll_gb"], g_full_ata_deg=p["roll_gf"], name=f"roll_{d}")
    node = commit("early_roll", p["roll_d"], p["roll_cd"],
                  seq(C("is_head_on", hca_deg=p["roll_hca"]), C("merged", range_ft=p["roll_rng"]),
                      C("closing", min_fps=600), action=act))
    sel.insert(guard_end(sel), node)             # before the gun node: the roller gives up the last part of the window
    return t, p


def fam_vreact(rng, t, p, mode):
    r = R(rng)
    sel = t["selector"]
    p.update(vr=mode, vr_rng=r(3000, 5000), vr_nf=rng.choice([60, 75, 90, 100]), vr_fps=rng.randint(30, 150),
             vr_d=round(rng.uniform(3, 6), 1), vr_cd=round(rng.uniform(8, 20), 1), vr_split=r(-5000, -3000),
             vr_pitch=r(1500, 3500))
    split = dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=p["vr_split"], name="vr_split")
    pitch = dict(pursuit="rundown", lead_time_s=0.0, g_burst=1.0, g_full_ata_deg=20, aim_above_ft=p["vr_pitch"],
                 name="vr_pitch")
    on_climb, on_dive = (split, pitch) if mode == "opposite" else (pitch, split)
    gate = [C("merged", range_ft=p["vr_rng"]), C("nose_far", ata_deg=p["vr_nf"])]
    gi = guard_end(sel)
    sel.insert(gi, commit("vr_climb", p["vr_d"], p["vr_cd"],
                         seq(*gate, C("foe_climbing", min_fps=p["vr_fps"]), action=on_climb)))
    sel.insert(gi + 1, commit("vr_dive", p["vr_d"], p["vr_cd"],
                         seq(*gate, C("foe_diving", min_fps=p["vr_fps"]), action=on_dive)))
    return t, p


def fam_drag(rng, t, p, kind):
    r = R(rng)
    sel = t["selector"]
    p.update(drag=kind, dfloor=r(1800, 2800), dlook=round(rng.uniform(2.5, 4.5), 1), drec=0, drag_alt=r(2500, 4500),
             drag_d=round(rng.uniform(3, 6), 1), drag_cd=round(rng.uniform(5, 12), 1), low_t=rng.randint(10, 30),
             low_alt=r(3000, 5000))
    p["drec"] = p["dfloor"] + r(3000, 5000)
    sel[:] = [n for n in sel if "low_altitude" not in yaml.safe_dump(n)]
    sel.insert(0, None)
    sel[0] = commit("deck", round(rng.uniform(2.0, 3.0), 1), 0.0,
                    seq(C("low_altitude", floor_ft=p["dfloor"], lookahead_s=p["dlook"]),
                        action=dict(pursuit="pure", g_burst=round(rng.uniform(0.8, 1.0), 2), aim_alt_ft=p["drec"],
                                    name="deck")))
    gate = [C("merged", range_ft=3000), C("nose_far", ata_deg=90)]
    if kind == "split":     # committed nose-low pull after every pass
        act = dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_alt_ft=p["drag_alt"], name="drag_split")
    else:                   # descending lead turn (slice) toward the low block
        p["drag_lead"] = round(rng.uniform(0.5, 1.5), 1)
        act = dict(pursuit="lead", lead_time_s=p["drag_lead"], g_burst=1.0, g_full_ata_deg=20, aim_alt_ft=p["drag_alt"],
                   name="drag_slice")
    sel.insert(guard_end(sel), commit("drag", p["drag_d"], p["drag_cd"], seq(*gate, action=act)))
    sel.insert(after_gun(sel), seq(C("elapsed", min_s=p["low_t"]), NOT(C("in_gun_envelope", range_ft=4000, ata_deg=45)),
                           action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=25, aim_alt_ft=p["low_alt"],
                                       name="fight_low")))
    return t, p


def fam_abv(rng, t, p, style):
    r = R(rng)
    sel = t["selector"]
    p.update(abv=style, abv_gate=r(150, 500), abv_ata=rng.choice([10, 15, 20, 30]))
    sel.insert(max(gun_index(sel), guard_end(sel)), seq(C("in_gun_envelope", range_ft=3000, ata_deg=p["abv_ata"]),
                                   C("foe_below", min_ft=p["abv_gate"]),
                                   action=dict(pursuit="pure", mode="stable", g_burst=1.0, aim_above_ft=0,
                                               name="gun_from_above")))
    if style == "hi_ti":                         # high-late converter: arrive above with the nose falling
        p.update(abv_ti=r(1500, 4000), abv_rng=r(5000, 9000))
        sel.insert(guard_end(sel), seq(NOT(C("elapsed", min_s=20)), NOT(C("merged", range_ft=p["abv_rng"])),
                                       action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20,
                                                   aim_above_ft=p["abv_ti"], name="abv_turnin")))
    return t, p


def doctrine(rng):
    fk_lo = rng.choice([325, 325, 335, 350, 375])
    fk_hi = max(fk_lo, rng.choice([340, 355, 375, 375]))
    c_lo = int(round(rng.uniform(330, 400) / 5) * 5)
    c_hi = max(c_lo, int(round(rng.uniform(380, 440) / 5) * 5))
    a_lo = rng.randint(35, 45)
    return {"fighting_kts_lo": fk_lo, "fighting_kts_hi": fk_hi, "corner_kcas_lo": c_lo, "corner_kcas_hi": c_hi,
            "initial_pull_g": round(rng.uniform(6, 8), 1), "g_fraction": round(rng.uniform(0.8, 0.95), 2),
            "energy_backoff_floor": round(rng.uniform(0.3, 0.8), 2), "ata_target_lo": a_lo,
            "ata_target_hi": max(a_lo, rng.randint(40, 50)), "entry_kcas": rng.randint(450, 480),
            "closure_saddle_ft": rng.randint(600, 1500)}, rng.choice([0.0, 0.15, 0.3, 0.6])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fam", required=True, choices=sorted(FAMS) + ["mix"])
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--n", type=int, default=24)
    ap.add_argument("--out", required=True)
    ap.add_argument("--doctrine", action="store_true")
    ap.add_argument("--src", help="ladder txt of SOURCE trees to transplant the layer onto (strong bases)")
    a = ap.parse_args()
    from aircombat.engine.factory import load_policy
    rng = random.Random(a.seed)
    os.makedirs(a.out, exist_ok=True)
    tag = os.path.basename(a.out.rstrip("/"))
    fns = {"abt": fam_abt, "roll": fam_roll, "vreact": fam_vreact, "drag": fam_drag, "abv": fam_abv}
    lines, man = [f"# gap family {a.fam} (mk_bfgap.py --seed {a.seed}{' --doctrine' if a.doctrine else ''}"
                  f"{' --src ' + a.src if a.src else ''}); group = FAM_STYLE_BASE"], []
    srcs = []
    if a.src:
        srcs = [ln.split("#")[0].strip() for ln in open(a.src, encoding="utf-8")
                if ln.strip() and not ln.startswith("#") and "INCUMBENT" not in ln]
        a.n = len(srcs)
    fams = styles(rng, a.n, sorted(fns)) if a.fam == "mix" else [a.fam] * a.n
    plan = list(zip(fams, srcs or styles(rng, a.n, BASES)))
    for i, (fam, base) in enumerate(plan):
        fn, st = fns[fam], rng.choice(FAMS[fam])
        stem = f"{fam}_{i + 1:02d}"
        if a.src:
            t = yaml.safe_load(open(os.path.join(ROOT, base), encoding="utf-8"))
            t["agent_name"] = f"Gap_{tag}_{i + 1:02d}"
            p, base = {"src": base}, "src"
        else:
            t, p = base_tree(rng, f"Gap_{tag}_{i + 1:02d}", base)
        t, p = fn(rng, t, p, st)
        if a.doctrine:
            t["doctrine"], dw = doctrine(rng)
            t["dwell_s"] = dw
            p["doc"] = t["doctrine"]
        t = {"agent_name": t.pop("agent_name"), **t}
        path = os.path.join(a.out, stem + ".yaml")
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"# GENERATED by lab/r2_tools/mk_bfgap.py --fam {a.fam} --seed {a.seed} - gap-family member, not fitted\n")
            f.write("# params: " + ", ".join(f"{k}={v}" for k, v in p.items()) + "\n")
            yaml.safe_dump(t, f, sort_keys=False)
        load_policy(path)
        rel = os.path.relpath(os.path.abspath(path), ROOT).replace(chr(92), "/")
        lines.append(f"{rel}  # {fam.upper()}_{st.upper()}_{base.upper()}")
        man.append(f"{hashlib.sha1(open(path, 'rb').read()).hexdigest()}  {stem}.yaml")
    open(a.out.rstrip("/") + ".txt", "w", encoding="utf-8").write("\n".join(lines) + "\n")
    open(os.path.join(a.out, "MANIFEST.txt"), "w", encoding="utf-8").write("\n".join(man) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
