"""Blind generator of UNSEEN opponent policies for the one-shot FINAL evaluation (lab/V18_DEFENSE_PLAN.md section 6).

The trees are drawn at random from the public DSL vocabulary (docs/REFERENCE.md) and six generic style families
(press, lead-turner, lag/energy, stable head-on, yo-yo, example-like). Each family varies the parameters that the
2026-10-01 experiments found decisive for perch defense, without fitting anything to replays (rulebook 11) or to
our own results:
  * chase-node pull aggressiveness: g_full_ata_deg 20-90 or omitted (doctrine default 50), g_burst 0-1;
  * pursuit geometry: pure / lead / lag, aim offsets;
  * deck-guard floor 2,500-5,500 ft and lookahead 0-3 s (E6: the floor relative to ours changes defense outcomes);
  * an optional doctrine block inside the allowed ranges.

Freeze protocol: generate once with the fixed seed, validate, write MANIFEST.txt (SHA-1 per file), and never tune on
these trees. They are scored only in the FINAL run, together with lab/seeds/final40.txt.

  python lab/unseen.py            # writes lab/archetypes/unseen/*.yaml, unseen.txt, MANIFEST.txt
  python lab/unseen.py --check    # verifies the files still match MANIFEST.txt
"""
from __future__ import annotations

import argparse
import hashlib
import os
import random
import sys

import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "lab", "archetypes", "unseen")
LIST = os.path.join(ROOT, "lab", "archetypes", "unseen.txt")
MANIFEST = os.path.join(OUT, "MANIFEST.txt")
SEED = 20261001
FAMILIES = ("press", "leadturn", "lagenergy", "stablehead", "yoyo", "examplelike")
PER_FAMILY = 3
DOCTRINE = {  # field: (lo, hi) from docs/REFERENCE.md; paired lo/hi fields are kept ordered below
    "fighting_kts_lo": (325, 375), "fighting_kts_hi": (325, 375), "corner_kcas_lo": (330, 440),
    "corner_kcas_hi": (330, 440), "lv_above_ft": (500, 1000), "initial_pull_g": (6, 8), "g_fraction": (0.8, 0.95),
    "g_min": (1, 1.5), "energy_backoff_floor": (0.3, 0.8), "initial_pull_aspect_deg": (90, 150),
}


def C(name, **kw):
    return {"condition": dict(name=name, **kw)}


def seq(*conds, action):
    return {"sequence": [*conds, {"action": action}]}


def r100(x):
    return int(round(x / 100.0)) * 100


def chase(rng, family):
    """The family's default (last) action - the node that flies most of a tail chase."""
    a = {"name": "chase"}
    if family == "press":
        a.update(pursuit="pure", g_burst=round(rng.uniform(0.7, 1.0), 2), g_full_ata_deg=rng.randint(20, 35),
                 aim_above_ft=rng.choice([0, 100, 150, 200]))
    elif family == "leadturn":
        a.update(pursuit="lead", lead_time_s=round(rng.uniform(0.5, 2.0), 1), g_burst=round(rng.uniform(0.6, 1.0), 2),
                 g_full_ata_deg=rng.randint(20, 60), aim_above_ft=rng.choice([0, 150, 300]))
    elif family == "lagenergy":
        a.update(pursuit="lag", lag_dist_ft=r100(rng.uniform(1000, 4000)), g_burst=round(rng.uniform(0.0, 0.6), 2),
                 g_full_ata_deg=rng.randint(40, 90))
    elif family == "stablehead":
        a.update(pursuit="pure", g_burst=round(rng.uniform(0.5, 1.0), 2))          # gf omitted: doctrine default
    elif family == "yoyo":
        a.update(pursuit="pure", g_burst=round(rng.uniform(0.6, 1.0), 2), g_full_ata_deg=rng.randint(25, 50))
    else:  # examplelike
        a.update(pursuit="pure", g_burst=round(rng.uniform(0.4, 0.7), 2), g_full_ata_deg=rng.randint(60, 80))
    return a


def tree(rng, family, idx):
    name = f"Unseen{family.capitalize()}{idx}"
    sel = []
    floor = r100(rng.uniform(2500, 5500))
    sel.append(seq(C("low_altitude", floor_ft=floor, lookahead_s=rng.choice([0.0, 1.0, 1.5, 2.0, 2.5, 3.0])),
                   action={"pursuit": "pure", "g_burst": round(rng.uniform(0.6, 1.0), 2),
                           "aim_above_ft": r100(rng.uniform(2000, 4500)), "name": "recover_deck"}))
    if rng.random() < 0.5:
        sel.append(seq(C("below_fighting_speed", kcas=rng.randint(180, 260)),
                       action={"pursuit": "lag", "g_burst": 0.0, "aim_above_ft": -r100(rng.uniform(500, 2000)),
                               "name": "regain_speed"}))
    gun = {"pursuit": rng.choice(["pure", "pure", "lead"]), "g_burst": round(rng.uniform(0.6, 1.0), 2),
           "g_full_ata_deg": rng.randint(20, 50), "aim_above_ft": rng.choice([0, 0, 150, 300]),
           "track_rng_ft": rng.choice([2500, 3000]), "track_ata_deg": rng.choice([20, 30]), "name": "gun"}
    if gun["pursuit"] == "lead":
        gun["lead_time_s"] = round(rng.uniform(0.3, 1.0), 1)
    gun_node = seq(C("in_gun_envelope", range_ft=3000, ata_deg=rng.choice([20, 30, 45])), action=gun)
    head = None
    if family == "stablehead" or rng.random() < 0.5:
        ha = {"pursuit": "pure" if family == "stablehead" else rng.choice(["pure", "lead"]),
              "g_burst": round(rng.uniform(0.5, 1.0), 2), "name": "headon"}
        if family == "stablehead" or rng.random() < 0.3:
            ha["mode"] = "stable"
        if ha["pursuit"] == "lead":
            ha["lead_time_s"] = round(rng.uniform(0.3, 1.5), 1)
        if rng.random() < 0.6:
            ha["aim_above_ft"] = rng.choice([0, 150, 300])
        head = seq(C("is_head_on", hca_deg=rng.randint(120, 160)), action=ha)
    if head is not None and rng.random() < 0.5:
        sel += [head, gun_node]
    else:
        sel += [gun_node] + ([head] if head is not None else [])
    if rng.random() < 0.6:
        da = {"pursuit": rng.choice(["lag", "lag", "pure"]), "g_burst": round(rng.uniform(0.5, 1.0), 2),
              "g_full_ata_deg": rng.randint(30, 75), "aim_above_ft": r100(rng.uniform(-2500, 1000)), "name": "defend"}
        if da["pursuit"] == "lag":
            da["lag_dist_ft"] = r100(rng.uniform(1000, 3000))
        sel.append(seq(C("is_defensive", aspect_deg=rng.randint(120, 160)),
                       C("merged", range_ft=r100(rng.uniform(4000, 8000))), action=da))
    if family == "yoyo":
        sel.append(seq(C("foe_below", min_ft=rng.randint(500, 1500)), C("closing", min_fps=rng.randint(0, 200)),
                       action={"pursuit": "lead", "aim_above_ft": -r100(rng.uniform(300, 1500)),
                               "g_burst": round(rng.uniform(0.6, 1.0), 2), "name": "yoyo_low"}))
        sel.append(seq(C("overshoot_risk", closure_fps=rng.randint(100, 300), range_ft=r100(rng.uniform(1500, 3000))),
                       action={"pursuit": "lag", "aim_above_ft": r100(rng.uniform(500, 1500)),
                               "lag_dist_ft": r100(rng.uniform(1000, 2500)), "name": "yoyo_high"}))
    if rng.random() < 0.4:
        sel.append(seq(C("foe_extending", closure_fps=0, range_ft=r100(rng.uniform(4000, 8000))),
                       action={"pursuit": "lead", "g_burst": round(rng.uniform(0.6, 1.0), 2), "name": "rundown"}))
    if rng.random() < 0.4:
        sel.append(seq(C(rng.choice(["one_circle", "two_circle"])),
                       action={"pursuit": rng.choice(["pure", "lead", "lag"]), "g_burst": round(rng.uniform(0.5, 1.0), 2),
                               "g_full_ata_deg": rng.randint(20, 60), "name": "circle"}))
    sel.append({"action": chase(rng, family)})
    t = {"agent_name": name}
    if rng.random() < 0.5:
        doc = {}
        for f, (lo, hi) in DOCTRINE.items():
            if rng.random() < 0.4:
                v = rng.uniform(lo, hi)
                doc[f] = round(v, 2) if isinstance(lo, float) or hi <= 1.5 else int(round(v))
        for a, b in (("fighting_kts_lo", "fighting_kts_hi"), ("corner_kcas_lo", "corner_kcas_hi")):
            if a in doc and b in doc and doc[a] > doc[b]:
                doc[a], doc[b] = doc[b], doc[a]
            elif a in doc and b not in doc:
                doc[b] = max(doc[a], DOCTRINE[b][1])
            elif b in doc and a not in doc:
                doc[a] = min(doc[b], DOCTRINE[a][0])
        if doc:
            t["doctrine"] = doc
    t["selector"] = sel
    return name, t


def sha(path):
    return hashlib.sha1(open(path, "rb").read()).hexdigest()


def generate():
    rng = random.Random(SEED)
    os.makedirs(OUT, exist_ok=True)
    paths = []
    for fam in FAMILIES:
        for i in range(1, PER_FAMILY + 1):
            name, t = tree(rng, fam, i)
            p = os.path.join(OUT, f"u_{fam}_{i}.yaml")
            with open(p, "w", encoding="utf-8") as f:
                f.write(f"# UNSEEN opponent (lab/unseen.py, seed {SEED}, family {fam}) - FINAL evaluation only, "
                        "never tune on it.\n")
                yaml.safe_dump(t, f, sort_keys=False, allow_unicode=True, width=120)
            paths.append(p)
    rel = [os.path.relpath(p, ROOT).replace("\\", "/") for p in paths]
    with open(LIST, "w", encoding="utf-8") as f:
        f.write(f"# UNSEEN opponents for the FINAL run only (lab/unseen.py seed {SEED}); group label UNSEEN\n")
        f.writelines(f"{r}  # UNSEEN\n" for r in rel)
    with open(MANIFEST, "w", encoding="utf-8") as f:
        f.write(f"# sha1 of every UNSEEN tree at freeze time (lab/unseen.py seed {SEED})\n")
        f.writelines(f"{sha(p)}  {r}\n" for p, r in zip(paths, rel))
    return rel


def check():
    bad = 0
    for line in open(MANIFEST, encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        h, rel = line.split()
        if sha(os.path.join(ROOT, rel)) != h:
            print(f"CHANGED: {rel}")
            bad += 1
    print("manifest OK" if not bad else f"{bad} file(s) changed since freeze")
    return 1 if bad else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--seed", type=int, default=None, help="generate a further independent set (default: the frozen 20261001 set)")
    ap.add_argument("--out", default=None, help="output dir for --seed (list = <out>.txt, MANIFEST inside)")
    a = ap.parse_args()
    if a.seed is not None or a.out:
        if a.seed is None or not a.out:
            ap.error("--seed and --out go together")
        SEED = a.seed
        OUT = os.path.join(ROOT, a.out)
        LIST = OUT + ".txt"
        MANIFEST = os.path.join(OUT, "MANIFEST.txt")
    if a.check:
        sys.exit(check())
    for r in generate():
        print(r)
