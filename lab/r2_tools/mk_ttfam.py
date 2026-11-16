"""TURNING-TRACKER opponent family (round 4, lab/R4_PLAN.md 4b): a generic style that keeps the lift vector on the
error (regulated pursuit) through the head-on pass and the gun window - no stable mode anywhere - so it is still
turning when the nose comes on. Real b2b scrims 11-02 showed the style beats ApexV23's wings-level head-on pass;
lab ladders lack it. Hand-written DSL, random parameters, nothing fitted to replays or to any team (rulebook 11).
Base parts (deck, stall, defense, overshoot, chase) = mk_realfam.variant; opening = mk_b2bfam.opening (merge trade).
Stratified dimensions (equal counts, independently shuffled):

  track  pure  - head-on and gun: pure, full G until ATA < knee (knee 20-30 deg)
         lead  - head-on: lead 0.3-1.0 s; gun: pure
  gmin   none  - doctrine default (g_min 1.0)
         raised- doctrine g_min 1.3-1.5 (open band [1, 1.5]: keeps pulling near the aim point)
  aim    level - head-on aim -300..+300 ft
Opening turn: sustain (mk_b2bfam: pure, g_burst 0, soft knee 40-60 deg) for every member.
  slant  (--slant only; generation 3, 11-05) default - doctrine slant band 4,000-6,000 ft
         tight - slant_ft_lo 4,000, slant_ft_hi 4,000-5,000 (R4_PLAN cycle-6 finding: the band pull overshoots
                 the head-on; a short band pulls the nose on just before the window and then holds it)
  floor  (--floor only; generation 4, 11-05) default - doctrine energy_backoff_floor 0.5
         high  - energy_backoff_floor 0.65-0.8 (R4_PLAN cycle-7 finding: below 325 KCAS energy_backoff overrides the
                 gun-track G, so slow turning fights stall 14-17 deg off; a high floor keeps pulling - harder low/slow foe)
  speed  (--speed only; generation 5, 11-07) default - doctrine fighting_kts_hi 375
         slow  - fighting_kts_hi 335-360 (R4_PLAN cycle-15 finding: after an even pass-1 trade the pass-2 one-circle
                 is a radius fight; the slower foe gets its nose on first)

Calibration adjustment 1 (11-03, tt_cal x b2b_dev4 vs ApexV23, 94 games: pass 1 lost 6 %): only sustain-turn members
with a level head-on aim won pass 1 (tt_07, tt_13: 5 of 8 games, foe entry ATA 5-7 deg); the other turn styles and
the low-aim stratum (head-on aim -2,500..-800) reached the pass 17-65 deg off. g_min and the knee made no difference.
-> turn = sustain, aim = level only (were: all mk_b2bfam turns; aim level / low).

  python lab/r2_tools/mk_ttfam.py --seed 20261221 --n 24 --out lab/archetypes/tt_cal    (calibration only)
  python lab/r2_tools/mk_ttfam.py --seed 20261222 --n 24 --out lab/archetypes/tt_dev    (screens / diagnosis)
  python lab/r2_tools/mk_ttfam.py --seed 20261223 --n 24 --out lab/archetypes/tt_test   (release check, one shot)
"""
import argparse
import hashlib
import os
import random
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mk_b2bfam import LATE, opening  # noqa: E402
from mk_realfam import ATTACK, DEFEND, ROOT, styles, variant  # noqa: E402

TRACK = ("pure", "lead")
GMIN = ("none", "raised")
AIM = ("level",)       # calibration adjustment 1 (was level / low)
TURN = ("sustain",)    # calibration adjustment 1 (was mk_b2bfam.TURN)
KNEE = (20, 30)        # calibration knob (R4_PLAN 4b): smaller = full G held closer to the nose (open band [20, 90])
GMIN_RAISED = (1.3, 1.5)
SLANT = ("default", "tight")
FLOOR = ("default", "high")
SPEED = ("default", "slow")


def act_named(tree, prefix):
    for n in tree["selector"]:
        a = n.get("sequence", [{}])[-1].get("action") if "sequence" in n else None
        if a and a.get("name", "").startswith(prefix):
            return a
    raise KeyError(prefix)


def tracker(rng, base, bp, track, gmin, aim):
    r = lambda a, b: int(round(rng.uniform(a, b) / 50.0) * 50)
    p = dict(track=track, gmin=gmin, aimst=aim, knee=rng.randint(*KNEE),
             tt_aim=r(-300, 300) if aim == "level" else r(-2500, -800))
    ho = act_named(base, "ho_")
    ho.clear()
    if track == "lead":
        p["ho_lead"] = round(rng.uniform(0.3, 1.0), 1)
        ho.update(pursuit="lead", lead_time_s=p["ho_lead"])
    else:
        ho.update(pursuit="pure")
    ho.update(g_burst=1.0, g_full_ata_deg=p["knee"], aim_above_ft=p["tt_aim"], name="tt_ho")
    gun = act_named(base, "gun_")
    gun.clear()
    gun.update(pursuit="pure", g_burst=1.0, g_full_ata_deg=p["knee"], aim_above_ft=0, track_rng_ft=3000,
               track_ata_deg=30, name="gun_track")
    if gmin == "raised":
        p["g_min"] = round(rng.uniform(*GMIN_RAISED), 2)
        base["doctrine"] = {"g_min": p["g_min"]}
    return base, p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--n", type=int, default=24)
    ap.add_argument("--out", required=True)
    ap.add_argument("--slant", action="store_true", help="add the doctrine slant-band dimension (generation 3)")
    ap.add_argument("--floor", action="store_true", help="add the energy_backoff_floor dimension (generation 4)")
    ap.add_argument("--speed", action="store_true", help="add the fighting_kts_hi dimension (generation 5)")
    a = ap.parse_args()
    from aircombat.engine.factory import load_policy
    rng = random.Random(a.seed)
    os.makedirs(a.out, exist_ok=True)
    tag = os.path.basename(a.out.rstrip("/"))
    lines, man = [f"# turning-tracker family (lab/r2_tools/mk_ttfam.py --seed {a.seed}); group = TT_TRACK_GMIN_AIM"], []
    plan = list(zip(styles(rng, a.n, [k for k, _ in ATTACK]), styles(rng, a.n, DEFEND), styles(rng, a.n, TURN),
                    styles(rng, a.n, LATE), styles(rng, a.n, TRACK), styles(rng, a.n, GMIN), styles(rng, a.n, AIM)))
    slants = styles(rng, a.n, SLANT) if a.slant else ["default"] * a.n   # drawn after plan: old pools unchanged
    floors = styles(rng, a.n, FLOOR) if a.floor else ["default"] * a.n   # drawn after slants: gen-3 plans unchanged
    speeds = styles(rng, a.n, SPEED) if a.speed else ["default"] * a.n   # drawn after floors: gen-4 plans unchanged
    for i, ((att, dfn, tu, lt, tr, gm, am), sl, fl, sp) in enumerate(zip(plan, slants, floors, speeds)):
        stem = f"tt_{i + 1:02d}"
        base, bp = variant(rng, f"TtFam_{tag}_{i + 1:02d}", att, dfn, "aimoff")
        base, tp = tracker(rng, base, bp, tr, gm, am)
        t, op = opening(rng, base, tu, "none", "trade", lt)
        if sl == "tight":
            op["slant_hi"] = int(round(rng.uniform(4000, 5000) / 100.0) * 100)
            t.setdefault("doctrine", {}).update(slant_ft_lo=4000, slant_ft_hi=op["slant_hi"])
        if fl == "high":                          # ponytail: floor value drawn after the member's other draws
            op["floor"] = round(rng.uniform(0.65, 0.8), 2)
            t.setdefault("doctrine", {}).update(energy_backoff_floor=op["floor"])
        if sp == "slow":
            op["fk_hi"] = int(round(rng.uniform(335, 360) / 5.0) * 5)
            t.setdefault("doctrine", {}).update(fighting_kts_hi=op["fk_hi"])
        if "doctrine" in t:                       # doctrine block first, as in the SDK examples
            t = {"doctrine": t.pop("doctrine"), **t}
        path = os.path.join(a.out, stem + ".yaml")
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"# GENERATED by lab/r2_tools/mk_ttfam.py --seed {a.seed} - style family member, not fitted\n")
            f.write("# params: " + ", ".join(f"{k}={v}" for k, v in {**tp, **op, **bp}.items()) + "\n")
            yaml.safe_dump(t, f, sort_keys=False)
        load_policy(path)
        rel = os.path.relpath(path, ROOT).replace(chr(92), "/")
        lines.append(f"{rel}  # TT_{tr.upper()}_{gm.upper()}_{am.upper()}" + (f"_{sl.upper()}" if a.slant else "")
                     + (f"_{fl.upper()}" if a.floor else "") + (f"_{sp.upper()}" if a.speed else ""))
        man.append(f"{hashlib.sha1(open(path, 'rb').read()).hexdigest()}  {stem}.yaml")
    open(a.out.rstrip("/") + ".txt", "w", encoding="utf-8").write("\n".join(lines) + "\n")
    open(os.path.join(a.out, "MANIFEST.txt"), "w", encoding="utf-8").write("\n".join(man) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
