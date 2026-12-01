"""Round-2 opponent zoo: blind "adopter" variants of existing trees that use the v3.8.0 pursuits extend / rundown.

Teams read the same 2026-10-03 notice, so the likely styles are the notice snippet itself and simple variations of
it. Each variant takes a base tree (an archetype, an example, an older submission of ours) and inserts ONE family of
branches below the base's own deck guard (or below a generated one), with parameters drawn at random:
  snip     - the notice snippet: bugout (is_defensive & not merged R1 -> extend) + run_down (foe_extending R2 -> rundown)
  rundown  - run_down only (foe_extending R2 -> rundown)
  bugout   - bugout only, aim_above in [-2000, +1500]
  early    - rundown while in the foe's rear hemisphere and outside R3 (attacks with AB from the perch start)
  extre    - extend while defensive inside R4, then the base tree turns back in (extend-and-reattack)
plus pure runners (extend always, generated deck guard). Nothing is fitted to replays (rulebook 11) or to our results.

  python lab/r2_zoo.py --bases lab/archetypes/perch.txt --out lab/archetypes/r2dev --seed 20261005
  python lab/r2_zoo.py --bases lab/archetypes/unseen.txt --out lab/archetypes/r2final --seed 20261006
  python lab/r2_zoo.py --check lab/archetypes/r2final      # files still match MANIFEST.txt
Writes <out>/*.yaml, <out>.txt (opponent list with group labels; the bases themselves are listed as OLD) and
<out>/MANIFEST.txt (SHA-1 per file).
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import os
import random
import sys

import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
FAMILIES = ("snip", "rundown", "bugout", "early", "extre")


def C(name, **kw):
    return {"condition": dict(name=name, **kw)} if kw else {"condition": name}


def seq(*items, action):
    return {"sequence": [*items, {"action": action}]}


def r100(x):
    return int(round(x / 100.0)) * 100


def has_low_alt(node):
    return "low_altitude" in yaml.safe_dump(node)


def branches(rng, family):
    if family == "snip":
        return [seq(C("is_defensive"), {"inverter": C("merged", range_ft=r100(rng.uniform(3000, 6000)))},
                    action=dict(pursuit="extend", name="bugout")),
                seq(C("foe_extending", range_ft=r100(rng.uniform(3000, 6000))),
                    action=dict(pursuit="rundown", name="run_down"))]
    if family == "rundown":
        return [seq(C("foe_extending", range_ft=r100(rng.uniform(2500, 6000))),
                    action=dict(pursuit="rundown", name="run_down"))]
    if family == "bugout":
        return [seq(C("is_defensive", aspect_deg=rng.choice([120, 135, 150])),
                    {"inverter": C("merged", range_ft=r100(rng.uniform(2500, 6000)))},
                    action=dict(pursuit="extend", aim_above_ft=r100(rng.uniform(-2000, 1500)), name="bugout"))]
    if family == "early":
        return [seq(C("behind_foe", aspect_deg=rng.choice([45, 60, 90])),
                    {"inverter": C("merged", range_ft=r100(rng.uniform(2500, 5000)))},
                    action=dict(pursuit="rundown", g_burst=round(rng.uniform(0.5, 1.0), 2), name="early_rundown"))]
    if family == "extre":
        r_in = r100(rng.uniform(2500, 4500))
        return [seq(C("is_defensive"), C("merged", range_ft=r100(rng.uniform(9000, 16000))),
                    {"inverter": C("merged", range_ft=r_in)},
                    action=dict(pursuit="extend", aim_above_ft=r100(rng.uniform(-1500, 1000)), name="extend_re"))]
    raise ValueError(family)


def guard(rng):
    return seq(C("low_altitude", floor_ft=r100(rng.uniform(3000, 5500)), lookahead_s=rng.choice([2.0, 3.0, 5.0])),
               action=dict(pursuit="pure", g_burst=0.8, aim_above_ft=4000, name="zoo_deck_guard"))


def adopt(base_tree, rng, family):
    t = copy.deepcopy(base_tree)
    sel = t["selector"]
    i = 0
    while i < len(sel) and has_low_alt(sel[i]):
        i += 1
    ins = branches(rng, family)
    if i == 0:
        ins = [guard(rng)] + ins
    t["selector"] = sel[:i] + ins + sel[i:]
    t["agent_name"] = f"{t.get('agent_name', 'Base')}_{family}"[:60]
    return t


def runner(rng, k):
    return {"agent_name": f"ZooRunner{k}", "selector": [
        guard(rng),
        seq(C("in_gun_envelope"), action=dict(pursuit="pure", name="gun")),   # turns on a foe that gets in front
        {"action": dict(pursuit="extend", aim_above_ft=r100(rng.uniform(-1500, 2500)), name="run")}]}


def sha(path):
    return hashlib.sha1(open(path, "rb").read()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bases")
    ap.add_argument("--out")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--runners", type=int, default=4)
    ap.add_argument("--check", default=None)
    a = ap.parse_args()
    if a.check:
        bad = 0
        for line in open(os.path.join(ROOT, a.check, "MANIFEST.txt"), encoding="utf-8"):
            if line.startswith("#") or not line.strip():
                continue
            h, p = line.split()
            if sha(os.path.join(ROOT, p)) != h:
                bad += 1
                print("CHANGED", p)
        print("manifest OK" if not bad else f"{bad} files changed")
        return 1 if bad else 0
    from aircombat.engine.factory import load_policy
    rng = random.Random(a.seed)
    out = os.path.join(ROOT, a.out)
    os.makedirs(out, exist_ok=True)
    rel = os.path.relpath(out, ROOT).replace("\\", "/")
    bases = [l.split("#")[0].strip() for l in open(os.path.join(ROOT, a.bases), encoding="utf-8")]
    bases = [b for b in bases if b]
    listing = [f"# Round-2 zoo (lab/r2_zoo.py --bases {a.bases} --seed {a.seed}); OLD = unchanged bases"]
    listing += [f"{b}  # OLD" for b in bases]
    written = []
    fams = list(FAMILIES) * (len(bases) // len(FAMILIES) + 1)
    rng.shuffle(fams)   # balanced family mix, random assignment to bases
    for b, fam in zip(bases, fams):
        tree = adopt(yaml.safe_load(open(os.path.join(ROOT, b), encoding="utf-8")), rng, fam)
        name = f"{os.path.splitext(os.path.basename(b))[0]}__{fam}.yaml"
        written.append((name, tree, f"ADOPT_{fam.upper()}"))
    for k in range(1, a.runners + 1):
        written.append((f"zoo_runner_{k}.yaml", runner(rng, k), "RUNNER"))
    for name, tree, grp in written:
        p = os.path.join(out, name)
        with open(p, "w", encoding="utf-8") as f:
            f.write(f"# GENERATED by lab/r2_zoo.py seed {a.seed} - blind round-2 adopter variant, not fitted to anything\n")
            yaml.safe_dump(tree, f, sort_keys=False, allow_unicode=True)
        load_policy(p)   # validates (raises on unknown vocabulary)
        listing.append(f"{rel}/{name}  # {grp}")
    with open(out + ".txt", "w", encoding="utf-8") as f:
        f.write("\n".join(listing) + "\n")
    with open(os.path.join(out, "MANIFEST.txt"), "w", encoding="utf-8") as f:
        f.write(f"# sha1 at generation (lab/r2_zoo.py seed {a.seed})\n")
        for name, _, _ in written:
            f.write(f"{sha(os.path.join(out, name))}  {rel}/{name}\n")
    print(f"{len(written)} trees -> {rel}/, list {rel}.txt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
