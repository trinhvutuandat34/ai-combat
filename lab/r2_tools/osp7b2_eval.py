"""Freeze and run the osp7b2 integration and final experiments (FINALS_PLAN.md)."""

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


BASE = "blo_15"
CAND = "osp7b2"
OWNERS = ("osbv02", "ospp07")
ARMS = {name: Path(f"my_agents/_checkpoints/{name}.yaml") for name in (BASE, CAND, *OWNERS)}
RESULTS = Path("lab/results")
IDENTITY = Path("lab/_chk/osp7b2_identity.txt")
FINAL = Path("lab/_chk/osp7b2_final.txt")
FROZEN = Path("lab/_chk/osp7b2_frozen.json")
REFERENCES = [RESULTS / f"{name}.jsonl" for name in ("osb", "osp", "osp_id")]
SCENARIOS = ("neutral_duel", "perch_offense", "butterfly", "back_to_back")
AFFECTED = ("perch attack", "back_to_back")
SIDES = ("blue", "red")
SALT = 11369
FAMILIES = (
    ("rf", "mk_realfam", 26112831),
    ("adv", "mk_bfadv", 26112832),
    ("b2b", "mk_b2bfam", 26112833),
)
SIGNATURE = ("tag", "points", "condition", "hp_me", "hp_opp", "kill", "time_s",
             "wez_me", "wez_opp", "ata_me", "ata_opp")


def owner(cell):
    if cell[3] == "back_to_back":
        return "osbv02"
    if cell[2:] == ("blue", "perch_offense"):
        return "ospp07"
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
    trees = {name: yaml.safe_load(path.read_text(encoding="utf-8")) for name, path in ARMS.items()}
    for name, tree in trees.items():
        if tree.pop("agent_name") != name:
            raise ValueError(f"{ARMS[name]} has an incorrect agent_name")
    base = trees[BASE]
    expected = dict(base, selector=list(base["selector"]))
    expected["selector"][:4] = trees["osbv02"]["selector"][:4]
    expected["selector"][23] = trees["ospp07"]["selector"][23]
    if trees[CAND] != expected:
        raise ValueError("Merged tree differs from the two registered component edits")


def references():
    return os1.load(*REFERENCES)


def identity_cells(ref):
    # All back-to-back win flips, and both directions of the perch-attack held-out flips.
    perch_val = set(league.read_cells("lab/_chk/px2_low2.txt") + league.read_cells("lab/_chk/px2_broad2.txt"))
    cells = set()
    controls = defaultdict(list)
    for name, cell in sorted(ref):
        if name == BASE and owner(cell) == BASE:
            controls[(cell[3], cell[2])].append(cell)
            continue
        if name == "osbv02" and cell[3] == "back_to_back":
            controls[(cell[3], cell[1] % 4, cell[2])].append(cell)
        if name == owner(cell) and (name == "osbv02" or (name == "ospp07" and cell in perch_val)):
            baseline = ref[(BASE, cell)]
            if (baseline["tag"] == "W") != (ref[(name, cell)]["tag"] == "W"):
                cells.add(cell)
    for samples in controls.values():
        cells.update(samples[:2])
    return sorted(cells)


def new_opponents():
    from aircombat.engine.factory import load_policy

    opponents = []
    for family, builder, seed in FAMILIES:
        out = Path(f"lab/archetypes/osp7b2_final_{family}")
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

    out = Path("lab/archetypes/osp7b2_final_low")
    out.mkdir(exist_ok=True)
    trees = (
        level(1775, "lead", 0.94, lead=0.83, margin=325, band=310),
        level(2450, "lag", 0.92, margin=430, band=260),
        hug(2225, 975, 0.87),
        hug(3025, 1125, 0.81),
    )
    for i, tree in enumerate(trees, 1):
        name = f"osp7b2Low{i}"
        path = out / f"{name}.yaml"
        body = yaml.safe_dump({"agent_name": name, "selector": tree}, sort_keys=False)
        if path.exists():
            if path.read_text(encoding="utf-8") != body:
                raise ValueError(f"Opponent changed during setup: {path}")
        else:
            path.write_text(body, encoding="utf-8")
        load_policy(path.as_posix())
        opponents.append((path.as_posix(), "low"))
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
    inputs = [*ARMS.values(), "metadata.json", IDENTITY, FINAL, *REFERENCES,
              *(o for o, _ in opponents), *(c[0] for c in ids), Path(__file__).relative_to(Path.cwd())]
    manifest = {"registered_kst": timestamp(), "env_hash": league.env_fingerprint(),
                "sha256": {Path(path).as_posix(): sha(path) for path in dict.fromkeys(inputs)}}
    FROZEN.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Frozen {len(ids)} integration cells and {len(final)} final pairs across {len(opponents)} opponents.")


def verify_frozen():
    manifest = json.loads(FROZEN.read_text(encoding="utf-8"))
    changed = [path for path, digest in manifest["sha256"].items() if sha(path) != digest]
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
    rows = os1.load(RESULTS / "osp7b2_final.jsonl")
    missing = [(name, c) for name in (BASE, CAND) for c in cells if (name, c) not in rows]
    if missing:
        raise ValueError(f"Missing {len(missing)} final result rows")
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
    battery = json.loads((RESULTS / "batt_osp7b2.json").read_text(encoding="utf-8"))
    stamp = json.loads((RESULTS / "batt_osp7b2.prov.json").read_text(encoding="utf-8"))
    if stamp != battery_tool.stamp(ARMS[CAND].as_posix()):
        raise ValueError("The battery provenance does not match the frozen build and engine.")
    battery_rows = battery["rows"]
    battery_points = sum(r["points"] for r in battery_rows)
    checks = {
        "official_keys_improve": rank(CAND) > rank(BASE),
        "unchanged_roles_identical": all(by_group[g]["identical"] == by_group[g]["n"]
                                         for g in ("neutral_duel", "perch defence", "butterfly")),
        "changed_role_points_nonnegative": all(by_group[g]["point_delta"] >= 0 for g in AFFECTED),
        "no_extra_changed_role_deck_losses": all(by_group[g][CAND]["deck"] <= by_group[g][BASE]["deck"]
                                                  for g in AFFECTED),
        "battery": len(battery_rows) == 40 and battery_points >= 117
                   and all(row["condition"] != "error" for row in battery_rows),
    }
    summary = {"opponents": len({c[0] for c in cells}), "battery_points": battery_points,
               "total": whole, "groups": by_group, "checks": checks, "passed": all(checks.values())}
    (RESULTS / "osp7b2_final_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    for name in ("neutral_duel", "perch attack", "perch defence", "butterfly", "back_to_back", "total"):
        g = whole if name == "total" else by_group[name]
        print(f"{name:15} n={g['n']:3} {g[BASE]['record']} -> {g[CAND]['record']}  "
              f"dpts={g['point_delta']:+d}  dHP={g[CAND]['hp_diff'] - g[BASE]['hp_diff']:+.2f}  "
              f"identity={g['identical']}/{g['n']}")
    print(f"Battery {battery_points}/120. Gate {'PASS' if summary['passed'] else 'KEEP ' + BASE}: {checks}")


def run(workers):
    verify_frozen()
    id_out = RESULTS / "osp7b2_identity.jsonl"
    league_run(IDENTITY, id_out, workers, CAND)
    ref, actual = references(), os1.load(id_out)
    cells = league.read_cells(IDENTITY)
    mismatches = [c for c in cells if (CAND, c) not in actual
                  or not identical(ref[(owner(c), c)], actual[(CAND, c)])]
    print(f"Merge identity: {len(cells) - len(mismatches)}/{len(cells)} exact owner results.", flush=True)
    if mismatches:
        raise SystemExit(f"Merge identity failed: {mismatches}")
    league_run(FINAL, RESULTS / "osp7b2_final.jsonl", workers, BASE, CAND)
    subprocess.run([sys.executable, "lab/r2_tools/battery.py", ARMS[CAND].as_posix(),
                    "batt_osp7b2", "--workers", str(workers)], check=True)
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
