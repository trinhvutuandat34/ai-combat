"""Parse a folder of REAL training-centre replays into the arena.py result schema.

Each replay's file name carries the antagonist, scenario and seed
(`..._vs_red_<opp>_<scenario>_s<seed>_<hash>.acmi`); the last `Event=Bookmark|... WINS (<condition>)`
line carries the result, and the last Health values the final HP. Opponents are mapped to the lab
stand-in paths so lab/compare.py can pair real cells with local runs.

  python lab/real_battery.py "D:/replays/acmi7" --agent "REAL ApexV8" --out lab/results/real_apexv8_battery.json

Rulebook §5/§8: W 3 / D 1 / L 0, no_contact = double loss (0 points); a rule-violation loser's HP is 0.
Replays are for our own study only (rulebook §11) - never publish them or the parsed output.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re

NAME = re.compile(r"_vs_red_(?P<opp>[a-z]+)_(?P<scen>headon|perch_offense|perch_defense|neutral|duel)"
                  r"_s(?P<seed>\d+)_")
RESULT = re.compile(r"Event=Bookmark\|(?P<who>BLUE WINS|RED WINS|DRAW|[A-Z ]+?)\s*\((?P<cond>[a-z_]+)\)")
VIOLATIONS = {"hard_deck", "stall", "disqualified"}


def parse(path):
    ids, health, t_end, result = {}, {}, 0.0, None
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("#"):
                t_end = float(line[1:])
                continue
            if "Event=Bookmark" in line:
                m = RESULT.search(line)
                if m:
                    result = (m.group("who"), m.group("cond"))
                continue
            oid, _, rest = line.rstrip("\n").partition(",")
            if "Color=Blue" in rest and "Blue" not in ids:
                ids["Blue"] = oid
            elif "Color=Red" in rest and "Red" not in ids:
                ids["Red"] = oid
            if rest.startswith("Health="):
                try:
                    health[oid] = float(rest[7:])
                except ValueError:
                    pass
    hp_b = health.get(ids.get("Blue"), 100.0)
    hp_r = health.get(ids.get("Red"), 100.0)
    return hp_b, hp_r, t_end, result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--agent", required=True, help="label for the uploaded tree")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    rows = []
    for path in sorted(glob.glob(os.path.join(args.folder, "*.acmi"))):
        m = NAME.search(os.path.basename(path))
        if not m:
            continue
        hp_b, hp_r, t_end, result = parse(path)
        who, cond = result if result else ("?", "unknown")
        if cond == "no_contact":
            tag = "X"
        elif who.startswith("BLUE"):
            tag = "W"
        elif who.startswith("RED"):
            tag = "L"
        else:
            tag = "D"
        if cond in VIOLATIONS:
            if tag == "W":
                hp_r = 0.0
            elif tag == "L":
                hp_b = 0.0
        rows.append(dict(
            opponent=f"lab/reds/red_{m.group('opp')}_like.yaml", scenario=m.group("scen"),
            seed=int(m.group("seed")), side="blue", tag=tag, points={"W": 3, "D": 1}.get(tag, 0),
            hp_me=hp_b, hp_opp=hp_r, condition=cond, time_s=round(t_end, 2),
            kill=(tag == "W" and cond == "health_zero"), replay=os.path.basename(path)))

    counts = {k: sum(r["tag"] == k for r in rows) for k in "WDLX"}
    out = dict(agent=args.agent, ladder="real training centre", points=sum(r["points"] for r in rows),
               max_points=3 * len(rows),
               avg_hp_diff=sum(r["hp_me"] - r["hp_opp"] for r in rows) / max(len(rows), 1),
               kills=sum(r["kill"] for r in rows), counts=counts, rows=rows)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    print(f"{len(rows)} replays  {counts['W']}-{counts['D']}-{counts['L'] + counts['X']} "
          f"({counts['X']} no_contact)  {out['points']} pts  HP {out['avg_hp_diff']:+.2f}  kills {out['kills']}")
    for r in rows:
        if r["tag"] != "W":
            print(f"  {r['tag']} {os.path.basename(r['opponent']):26} {r['scenario']:14} {r['seed']:>10}  "
                  f"{r['hp_me'] - r['hp_opp']:+7.1f}  {r['time_s']:6.1f}s  {r['condition']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
