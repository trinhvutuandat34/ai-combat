"""Release-gate verdict for a V21 candidate vs ApexV20 (lab/V20_PLAN.md 11.2 step 3) on the reserve sets.

  python lab/r2_tools/gatecheck.py CAND [--base ecd20] [--base-only]
--base-only checks that the base rows are complete (run BEFORE any candidate touches the reserve sets).
Conditions: base and candidate rows complete on exactly the expected cells (opponent list x seed file: FINAL8
r2final8 x final8_20 = 800 pairs, rltt_val x final8_20 = 240 pairs, neutral perch.txt x perch_screen10 x 2 sides =
620 games; rows outside those cells are ignored); FINAL8 and rltt_val delta points/pair >= 0 over those pairs;
neutral_duel 620 wins lost <= wins gained + 2; lab battery >= 117 with no base win lost. Exit 0 = PASS, 1 = FAIL. Rows are hash-checked (freshrows).
--final9: the section-12 gate instead (FINAL9 r2final9 x final9_20 = 800 pairs only - rltt_val is spent - with offense
wins lost <= 1 as an extra condition; neutral and battery unchanged).
"""
import argparse
import sys

import battcheck
import freshrows
import r2score

SEEDS8 = "lab/seeds/final8_20.txt"
SETS = (("FINAL8", "lab/results/r2_final8.jsonl", "lab/archetypes/r2final8.txt", SEEDS8),
        ("rltt_val", "lab/results/r2_rlttval.jsonl", "lab/archetypes/rltt_val.txt", SEEDS8))
SETS9 = (("FINAL9", "lab/results/r2_final9.jsonl", "lab/archetypes/r2final9.txt", "lab/seeds/final9_20.txt"),)
NEUTRAL = ("lab/results/r2_neutral.jsonl", "lab/archetypes/perch.txt", "lab/seeds/perch_screen10.txt")


def entries(path, conv=str):
    """first token of every non-comment line (the opponent / seed list files league.py reads)."""
    return {conv(l.split("#")[0].split()[0]) for l in open(path, encoding="utf-8") if l.split("#")[0].strip()}


def perch(path, opps, seeds, cand, base):
    """(expected pairs, base pairs complete, cand pairs complete, delta points/pair over the EXPECTED pairs only,
    offense wins the candidate lost vs the base)."""
    want = {(o, s) for o in entries(opps) for s in entries(seeds, int)}
    R = r2score.load([path])
    Gb, Gc = R.get(base, {}), R.get(cand, {})
    have = lambda G: {p for p in want if all(p + (sd,) in G for sd in ("blue", "red"))}
    pb, pc = have(Gb), have(Gc)
    pairs = sorted(want) if pb == pc == want else []
    d = (r2score.metrics(Gc, pairs)["pts_pair"] - r2score.metrics(Gb, pairs)["pts_pair"]) if pairs else float("nan")
    off_lost = sum(Gb[p + ("blue",)]["tag"] == "W" and Gc[p + ("blue",)]["tag"] != "W" for p in pairs)
    return len(want), len(pb), len(pc), d, off_lost


def neutral(cand, base):
    path, opps, seeds = NEUTRAL
    want = {(o, s, sd) for o in entries(opps) for s in entries(seeds, int) for sd in ("blue", "red")}
    rows, _, _ = freshrows.load([path], scenario="neutral_duel")
    G = {}
    for r in rows:
        G[(r2score.stem(r["cand"]), r["opponent"].replace(chr(92), "/"), int(r["seed"]), r["side"])] = r["tag"]
    kb = {k for k in want if (base,) + k in G}
    common = [k for k in want if (base,) + k in G and (cand,) + k in G]
    gained = sum(G[(cand,) + k] == "W" and G[(base,) + k] != "W" for k in common)
    lost = sum(G[(base,) + k] == "W" and G[(cand,) + k] != "W" for k in common)
    return len(kb), len(common), gained, lost


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cand", nargs="?"); ap.add_argument("--base", default="ecd20"); ap.add_argument("--base-only", action="store_true")
    ap.add_argument("--final9", action="store_true")
    a = ap.parse_args()
    ok = True
    for name, path, opps, seeds in (SETS9 if a.final9 else SETS):
        need, nb, n, d, ol = perch(path, opps, seeds, a.cand or "-", a.base)
        good = nb == need and (a.base_only or (n == need and d >= 0 and (not a.final9 or ol <= 1)))
        ok &= good
        print(f"{name:8} base pairs {nb}/{need}" + ("" if a.base_only else f"  cand pairs {n}  d pts/pair {d:+.3f}"
                                                     f"  offense wins lost {ol}")
              + f"  {'ok' if good else 'FAIL'}")
    nb, n, g, l = neutral(a.cand or "-", a.base)
    good = nb == 620 and (a.base_only or (n == 620 and l <= g + 2))
    ok &= good
    print(f"neutral  base games {nb}/620" + ("" if a.base_only else f"  cand games {n}  wins gained {g} lost {l}")
          + f"  {'ok' if good else 'FAIL'}")
    if not a.base_only:
        bok, pc, lost = battcheck.check(a.cand, a.base)
        ok &= bok
        print(f"battery  {pc}, base wins lost {len(lost)}  {'ok' if bok else 'FAIL'}")
    print("GATE", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
