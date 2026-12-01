"""Freeze and run the osfinal integration and final experiments (FINALS_PLAN.md)."""

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import random
from statistics import mean
import subprocess
import sys

import yaml

import battery as battery_tool
import os1
from mk_lofam import hug, level
from os1 import deck, hp, key, league


BASE = "osp7b2"
CAND = "osfinal"
CONFIG = (json.loads(Path("lab/_chk/osfinal_owners.json").read_text(encoding="utf-8"))
          if Path("lab/_chk/osfinal_owners.json").exists() else {"owners": {}, "references": [], "affected": []})
OWNERS = tuple(CONFIG["owners"])
ARMS = {BASE: Path("my_agents/_checkpoints/osp7b2.yaml"),
        CAND: Path("my_agents/_sweep/finals/combo/osfinal.yaml"),
        **{n: Path(v["path"]) for n,v in CONFIG["owners"].items()}}
RESULTS = Path("lab/results")
IDENTITY = Path("lab/_chk/osfinal_identity.txt")
FINAL = Path("lab/_chk/osfinal_final.txt")
FROZEN = Path("lab/_chk/osfinal_frozen.json")
REFERENCES = [Path(x) for x in CONFIG["references"]]
SCENARIOS = ("neutral_duel", "perch_offense", "butterfly", "back_to_back")
AFFECTED = tuple(CONFIG["affected"])
SIDES = ("blue", "red")
SALT = 11371
FAMILIES = (
    ("rf", "mk_realfam", 26112841),
    ("adv", "mk_bfadv", 26112842),
    ("b2b", "mk_b2bfam", 26112843),
)
SIGNATURE = ("tag", "points", "condition", "hp_me", "hp_opp", "kill", "time_s",
             "wez_me", "wez_opp", "ata_me", "ata_opp")


def owner(cell):
    for name, info in CONFIG["owners"].items():
        if region(cell) == info["region"]:
            return name
    return BASE


def region(cell):
    if cell[3] == "perch_offense":
        return "perch attack" if cell[2] == "blue" else "perch defence"
    return cell[3]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def timestamp():
    return datetime.now(timezone(timedelta(hours=9))).strftime("%m-%d %H:%M")


def verify_trees():
    trees = {n: yaml.safe_load(p.read_text(encoding="utf-8")) for n,p in ARMS.items()}
    for n,t in trees.items():
        assert t.pop("agent_name") == n
    expected = dict(trees[BASE], selector=list(trees[BASE]["selector"]))
    claimed=set()
    for n,info in CONFIG["owners"].items():
        origin=yaml.safe_load(Path(info["base"]).read_text(encoding="utf-8"))
        origin.pop("agent_name")
        assert len(origin["selector"]) == len(trees[n]["selector"])
        changed=[i for i,(a,b) in enumerate(zip(origin["selector"],trees[n]["selector"])) if a!=b]
        assert changed and set(changed)<=set(info["children"])
        rest=dict(trees[n],selector=origin["selector"])
        assert rest==origin
        for i in info["children"]:
            assert i not in claimed
            claimed.add(i)
            expected["selector"][i]=trees[n]["selector"][i]
    assert trees[CAND]==expected


def references():
    return os1.load(*REFERENCES)


def identity_cells(ref):
    cells=set()
    controls=defaultdict(list)
    for (name,c),row in sorted(ref.items()):
        if name != owner(c):
            continue
        controls[(name,region(c),c[2],c[1]%4 if c[3]=="back_to_back" else 0)].append(c)
        if name in OWNERS:
            bn=Path(CONFIG["owners"][name]["base"]).stem
            if (bn,c) in ref and (ref[(bn,c)]["tag"]=="W") != (row["tag"]=="W"):
                cells.add(c)
    for cc in controls.values():
        cells.update(cc[:2])
    assert all(any(owner(c)==n for c in cells) for n in (BASE,*OWNERS))
    return sorted(cells)


def new_opponents():
    from aircombat.engine.factory import load_policy

    opponents = []
    for family, builder, seed in FAMILIES:
        out = Path(f"lab/archetypes/osfinal_final_{family}")
        index = out.with_suffix(".txt")
        if not out.exists():
            subprocess.run([sys.executable, f"lab/r2_tools/{builder}.py", "--n", "4", "--seed", str(seed),
                            "--out", out.as_posix()], check=True)
        members = [Path(path) for path, _ in league.read_list(index)]
        manifest = {name: digest for digest, name in (line.split() for line in
                    (out / "MANIFEST.txt").read_text(encoding="utf-8").splitlines())}
        if len(members) != 4 or len(manifest) != 4 or any(
                p.parent != out or hashlib.sha1(p.read_bytes()).hexdigest() != manifest.get(p.name) for p in members):
            raise ValueError(f"Invalid opponent manifest for {out}")
        opponents.extend((p.as_posix(), family) for p in members)

    out = Path("lab/archetypes/osfinal_final_low")
    out.mkdir(exist_ok=True)
    trees = (
        level(1875, "lead", 0.93, lead=0.78, margin=345, band=290),
        level(2550, "lag", 0.91, margin=410, band=280),
        hug(2325, 925, 0.86),
        hug(3125, 1075, 0.82),
    )
    for i, tree in enumerate(trees, 1):
        name = f"osfinalLow{i}"
        path = out / f"{name}.yaml"
        body = yaml.safe_dump({"agent_name": name, "selector": tree}, sort_keys=False)
        if path.exists():
            if path.read_text(encoding="utf-8") != body:
                raise ValueError(f"Opponent changed during setup: {path}")
        else:
            path.write_text(body, encoding="utf-8")
        load_policy(path.as_posix())
        opponents.append((path.as_posix(), "low"))
    # Names/paths alone do not establish novelty: compare parsed trees without agent_name.
    def semantic(path):
        tree = yaml.load(Path(path).read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
        tree.pop("agent_name", None)
        return hashlib.sha256(json.dumps(tree, sort_keys=True).encode()).hexdigest()
    selected = {Path(p).resolve() for p, _ in opponents}
    signatures = [semantic(p) for p, _ in opponents]
    if len(set(signatures)) != 16:
        raise ValueError("New final opponents contain duplicate behavior trees")
    prior = {semantic(p) for p in Path("lab/archetypes").rglob("*.yaml") if p.resolve() not in selected}
    if prior.intersection(signatures):
        raise ValueError("A final opponent duplicates an existing archetype")
    return opponents


def final_cells(opponents, used):
    rng = random.Random(SALT)
    for i, (opp, family) in enumerate(opponents):
        for scenario in SCENARIOS:
            for j in range(2 if scenario == "perch_offense" else 4):
                while True:
                    seed = rng.randrange(100_000, 2**32)
                    if scenario == "back_to_back":
                        seed = seed - seed % 4 + j
                    if seed not in used:
                        used.add(seed)
                        break
                for side in SIDES if scenario == "perch_offense" else (SIDES[(i + j) % 2],):
                    yield (opp, seed, side, scenario), family


def freeze():
    if any(path.exists() for path in (IDENTITY, FINAL, FROZEN)):
        raise SystemExit("Experiment inputs already exist. Use run to resume with the frozen inputs.")
    if "AICOMBAT_WEZ_SCHEDULE" in os.environ:
        raise SystemExit("Unset AICOMBAT_WEZ_SCHEDULE for the official engine configuration.")
    if not OWNERS:
        raise ValueError("No gated component owners to evaluate")
    verify_trees()
    ids = identity_cells(references())
    used = os1.used_seeds()
    opponents = new_opponents()
    final = list(final_cells(opponents, used))
    if len(opponents) != 16 or len(set(c for c, _ in final)) != 256:
        raise ValueError("Expected 16 opponents with 16 distinct cells each")

    IDENTITY.write_text("# Saved component wins, regressions and identity controls\n"
                        + "".join(" ".join(map(str, c)) + "\n" for c in ids), encoding="utf-8")
    FINAL.write_text(f"# 16 complete league pairings; fresh seed draw Random({SALT}); groups after #\n"
                     + "".join(" ".join(map(str, c)) + f"  # {fam}\n" for c, fam in final), encoding="utf-8")
    inputs = ["lab/_chk/osfinal_owners.json", "lab/r2_tools/osfinal_merge.py",
              "lab/r2_tools/os1.py", "lab/r2_tools/battery.py", battery_tool.CELLS,
              *(o for o, _, _ in battery_tool.read_battery()),
              *(v["base"] for v in CONFIG["owners"].values()), *ARMS.values(), "metadata.json", IDENTITY, FINAL, *REFERENCES,
              *(o for o, _ in opponents), *(c[0] for c in ids), Path(__file__).relative_to(Path.cwd())]
    manifest = {"registered_kst": timestamp(), "env_hash": league.env_fingerprint(),
                "sha256": {Path(path).as_posix(): sha(path) for path in dict.fromkeys(inputs)}}
    FROZEN.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Frozen {len(ids)} integration cells and {len(final)} final pairs across {len(opponents)} opponents.")


def verify_frozen():
    manifest = json.loads(FROZEN.read_text(encoding="utf-8"))
    changed = [path for path, digest in manifest["sha256"].items() if sha(path) != digest]
    if "AICOMBAT_WEZ_SCHEDULE" in os.environ:
        raise ValueError("Unset AICOMBAT_WEZ_SCHEDULE")
    if changed or league.env_fingerprint() != manifest["env_hash"]:
        raise ValueError(f"Frozen experiment inputs or engine changed: {changed}")


def league_run(cells, out, workers, *names):
    subprocess.run([sys.executable, "lab/league.py", "--fast", "--cells", str(cells),
                    "--out", str(out), "--workers", str(workers), *(ARMS[n].as_posix() for n in names)], check=True)


def identical(a, b):
    return all(a[field] == b[field] for field in SIGNATURE)


def score():
    verify_frozen()
    cells = league.read_cells(FINAL)
    rows = os1.load(RESULTS / "osfinal_final.jsonl")
    missing = [(name, c) for name in (BASE, CAND) for c in cells if (name, c) not in rows]
    if missing:
        raise ValueError(f"Missing {len(missing)} final result rows")
    if any(rows[(n,c)]["condition"] == "error" or rows[(n,c)]["tag"] == "X" for n in (BASE,CAND) for c in cells):
        raise ValueError("Final contains error results")
    idcells = league.read_cells(IDENTITY)
    ref, actual = references(), os1.load(RESULTS / "osfinal_identity.jsonl")
    identity_ok = bool(idcells) and all((CAND,c) in actual and (owner(c),c) in ref
                                      and identical(ref[(owner(c),c)], actual[(CAND,c)]) for c in idcells)
    groups = defaultdict(list)
    for body, family in league.read_list(FINAL):
        opp, seed, side, scenario = body.split()
        c = (opp, int(seed), side, scenario)
        groups[f"family {family}"].append(c)
        groups[region(c)].append(c)
        groups[f"{region(c)} {c[2]}"].append(c)
        if c[3] == "back_to_back":
            groups[f"back_to_back cell {c[1] % 4}"].append(c)

    def measure(name, selected):
        data = [rows[(name, c)] for c in selected]
        counts = Counter(r["tag"] for r in data)
        return {"record": "-".join(str(counts[tag]) for tag in "WDLX"),
                "points": sum(r["points"] for r in data), "hp_diff": mean(map(hp, data)),
                "own_hp": mean(r["hp_me"] for r in data), "kills": sum(r["kill"] for r in data),
                "deck": sum(map(deck, data))}

    def compare(selected):
        a, b = [measure(name, selected) for name in (BASE, CAND)]
        pairs = [(rows[(BASE, c)], rows[(CAND, c)]) for c in selected]
        kill_times = [y["time_s"] - x["time_s"] for x, y in pairs if x["kill"] and y["kill"]]
        return {"n": len(selected), BASE: a, CAND: b, "point_delta": b["points"] - a["points"],
                "point_delta_ci_per_game": os1.boot_opp(selected, lambda c: rows[(CAND, c)]["points"]
                                                        - rows[(BASE, c)]["points"]),
                "hp_delta_ci_per_game": os1.boot_opp(selected, lambda c: hp(rows[(CAND, c)])
                                                     - hp(rows[(BASE, c)])),
                "identical": sum(identical(x, y) for x, y in pairs),
                "win_flips": [sum(x["tag"] != "W" and y["tag"] == "W" for x, y in pairs),
                              sum(x["tag"] == "W" and y["tag"] != "W" for x, y in pairs)],
                "matched_kills": len(kill_times), "matched_kill_time_delta": mean(kill_times) if kill_times else None}

    by_group = {name: compare(selected) for name, selected in groups.items()}
    whole = compare(cells)
    rank = lambda name: tuple(whole[name][field] for field in ("points", "hp_diff", "kills"))
    battery = json.loads((RESULTS / "batt_osfinal.json").read_text(encoding="utf-8"))
    stamp = json.loads((RESULTS / "batt_osfinal.prov.json").read_text(encoding="utf-8"))
    if stamp != battery_tool.stamp(ARMS[CAND].as_posix()):
        raise ValueError("The battery provenance does not match the frozen build and engine.")
    battery_rows = battery["rows"]
    battery_points = sum(r["points"] for r in battery_rows)
    checks = {
        "integration_identity": identity_ok,
        "official_keys_improve": rank(CAND) > rank(BASE),
        "unchanged_roles_identical": all(by_group[g]["identical"] == by_group[g]["n"]
                                         for g in ("neutral_duel", "perch defence", "butterfly", "perch attack", "back_to_back") if g not in AFFECTED),
        "changed_role_points_nonnegative": all(by_group[g]["point_delta"] >= 0 for g in AFFECTED),
        "no_extra_changed_role_deck_losses": all(by_group[g][CAND]["deck"] <= by_group[g][BASE]["deck"]
                                                  for g in AFFECTED),
        "battery": len(battery_rows) == 40 and battery_points >= 117
                   and all(row["condition"] != "error" for row in battery_rows),
    }
    summary = {"identity_cells": len(idcells), "opponents": len({c[0] for c in cells}), "battery_points": battery_points,
               "total": whole, "groups": by_group, "checks": checks, "passed": all(checks.values())}
    (RESULTS / "osfinal_final_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    for name in ("neutral_duel", "perch attack", "perch defence", "butterfly", "back_to_back", "total"):
        g = whole if name == "total" else by_group[name]
        print(f"{name:15} n={g['n']:3} {g[BASE]['record']} -> {g[CAND]['record']}  "
              f"dpts={g['point_delta']:+d}  dHP={g[CAND]['hp_diff'] - g[BASE]['hp_diff']:+.2f}  "
              f"identity={g['identical']}/{g['n']}")
    print(f"Battery {battery_points}/120. Gate {'PASS' if summary['passed'] else 'KEEP ' + BASE}: {checks}")


def run(workers):
    verify_frozen()
    id_out = RESULTS / "osfinal_identity.jsonl"
    league_run(IDENTITY, id_out, workers, CAND)
    ref, actual = references(), os1.load(id_out)
    cells = league.read_cells(IDENTITY)
    mismatches = [c for c in cells if (CAND, c) not in actual
                  or not identical(ref[(owner(c), c)], actual[(CAND, c)])]
    print(f"Merge identity: {len(cells) - len(mismatches)}/{len(cells)} exact owner results.", flush=True)
    if mismatches:
        raise SystemExit(f"Merge identity failed: {mismatches}")
    league_run(FINAL, RESULTS / "osfinal_final.jsonl", workers, BASE, CAND)
    subprocess.run([sys.executable, "lab/r2_tools/battery.py", ARMS[CAND].as_posix(),
                    "batt_osfinal", "--workers", str(workers)], check=True)
    score()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "run", "score"))
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    if args.action == "freeze":
        freeze()
    elif args.action == "run":
        run(args.workers)
    else:
        score()
