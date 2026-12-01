"""Paired re-test cell sets from earlier ApexV18 results (league --cells format: opponent seed side scenario).

  python lab/r2_tools/mk_cells.py --out lab/cells/lossA.txt --loss 0.5 --win 0.10 --off 0.03 [--other 0] [--seed 20261008]
      [--copy-to lab/results/r2_cellsA.jsonl]

Takes every ApexV18 (= y29) perch_offense row of the listed result files, keeps a random fraction of its defense
LOSSES (L), defense wins (W) and offense games, and writes them as cells. Loss cells are where a fix can gain; the
win and offense samples measure what it costs (unbiased net = gained on loss cells - lost on win cells / win
fraction). Defense rows that are neither L nor W (X no-contact, D draw) are kept at --other (default 0:
wnet.py then reports a W/L-only estimate; give wnet.py the same fractions). --copy-to appends the V18 rows of exactly those cells to a league output file, so the baseline needs no
re-run (same YAML hashes; env fingerprints declared equivalent in lab/env_equiv.txt).
"""
import argparse, json, os, random

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SOURCES = ("lab/results/r2_final.jsonl", "lab/results/r2_final2.jsonl", "lab/results/r2_final3.jsonl",
           "lab/results/r2_wide.jsonl")
V18 = ("my_agents/SUBMIT_apex_v18.yaml", "my_agents/_sweep/r4/y29.yaml")


def rows():
    for src in SOURCES:
        for line in open(os.path.join(ROOT, src), encoding="utf-8"):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("scenario") == "perch_offense" and r["cand"] in V18 and not r.get("failed"):
                yield src, r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--loss", type=float, default=0.5)
    ap.add_argument("--win", type=float, default=0.1)
    ap.add_argument("--off", type=float, default=0.03)
    ap.add_argument("--other", type=float, default=0.0)
    ap.add_argument("--seed", type=int, default=20261008)
    ap.add_argument("--copy-to", default=None)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    picked, seen = [], set()
    for src, r in sorted(rows(), key=lambda x: (x[0], x[1]["opponent"], x[1]["seed"], x[1]["side"])):
        cell = (r["opponent"], int(r["seed"]), r["side"], r["scenario"])
        if cell in seen:
            continue
        seen.add(cell)
        frac = a.off if r["side"] == "blue" else a.loss if r["tag"] == "L" else a.win if r["tag"] == "W" else a.other
        if rng.random() < frac:
            picked.append((cell, r))
    os.makedirs(os.path.dirname(os.path.join(ROOT, a.out)), exist_ok=True)
    kinds = {}
    with open(os.path.join(ROOT, a.out), "w", encoding="utf-8") as f:
        f.write(f"# mk_cells.py --loss {a.loss} --win {a.win} --off {a.off} --other {a.other} --seed {a.seed} (ApexV18 rows of "
                f"{', '.join(SOURCES)})\n")
        for (o, s, sd, sc), r in picked:
            k = "off" if sd == "blue" else "def_" + r["tag"]
            kinds[k] = kinds.get(k, 0) + 1
            f.write(f"{o} {s} {sd} {sc}  # V18 {r['tag']} {r['condition']}\n")
    print(f"{len(picked)} cells -> {a.out}: {kinds}")
    if a.copy_to:
        with open(os.path.join(ROOT, a.copy_to), "a", encoding="utf-8") as f:
            for _, r in picked:
                f.write(json.dumps(r) + "\n")
        print(f"copied {len(picked)} V18 rows -> {a.copy_to}")


if __name__ == "__main__":
    main()
