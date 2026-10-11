"""Lab training-centre battery check vs a base (lab/V20_PLAN.md 11): candidate points >= --min and no game the base
won is lost.  python lab/r2_tools/battcheck.py CAND [--base ecd20] [--min 117]   (exit 0 pass / 1 fail)

Reads lab/results/b340d_<tag>.json + .prov.json written by lab/r2_tools/battery.py. A result counts only if its
provenance still matches the files (agent, opponents, cells file, environment), its games are exactly the cells of
lab/battery_v340d.txt, and its points are recomputed from those games.
"""
import argparse
import json
import os
import sys

import battery


class Stale(Exception):
    pass


def rows(tag, rdir=os.path.join("lab", "results")):
    """(points recomputed from the games, {(opponent, scenario, seed): W/D/L/X}); raises Stale when the result
    does not belong to the current files or is incomplete."""
    path = os.path.join(rdir, f"b340d_{tag}.json")
    prov_path = os.path.join(rdir, f"b340d_{tag}.prov.json")
    if not os.path.exists(prov_path):
        raise Stale(f"{prov_path} missing: run lab/r2_tools/battery.py")
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    with open(prov_path, encoding="utf-8") as f:
        prov = json.load(f)
    if os.path.basename(prov["agent"]) != tag + ".yaml" or d["agent"].replace(chr(92), "/") != prov["agent"]:
        raise Stale(f"{path}: agent {d['agent']} / {prov['agent']} is not {tag}.yaml")
    if battery.stamp(prov["agent"], prov["cells"]) != prov:
        raise Stale(f"{path}: agent, opponents, cells or environment changed since the battery ran")
    want = battery.read_battery(prov["cells"])
    games = {}
    for r in d["rows"]:
        k = (r["opponent"].replace(chr(92), "/"), r["scenario"], int(r["seed"]))
        if k in games:
            raise Stale(f"{path}: duplicate game {k}")
        games[k] = r["tag"]
    if set(games) != want:
        raise Stale(f"{path}: {len(games)} games, expected exactly the {len(want)} cells of {prov['cells']}")
    return sum({"W": 3, "D": 1}.get(t, 0) for t in games.values()), games


def check(cand, base="ecd20", min_pts=117, rdir=os.path.join("lab", "results")):
    """(ok, candidate points, base wins lost); a stale or incomplete result fails."""
    try:
        pc, C = rows(cand, rdir)
        _, B = rows(base, rdir)
    except Stale as e:
        print(f"battcheck: {e}", file=sys.stderr)
        return False, None, []
    lost = sorted(k for k, t in B.items() if t == "W" and C[k] != "W")
    return pc >= min_pts and not lost, pc, lost


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cand"); ap.add_argument("--base", default="ecd20"); ap.add_argument("--min", type=int, default=117)
    a = ap.parse_args()
    ok, pc, lost = check(a.cand, a.base, a.min)
    print(f"{a.cand}: battery {pc} (min {a.min}), base wins lost {len(lost)} {lost} -> {'PASS' if ok else 'FAIL'}")
    sys.exit(0 if ok else 1)
