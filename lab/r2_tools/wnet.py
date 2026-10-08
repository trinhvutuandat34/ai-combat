"""Weighted (population) estimate of a candidate's net defense/offense wins vs ApexV18 on a mk_cells.py cell set.

  python lab/r2_tools/wnet.py lab/results/r2_cellsA.jsonl lab/cells/lossA.txt CAND [CAND ...] [--loss 0.5 --win 0.1 --off 0.03
      --other 0]

Cells were sampled with different fractions per V18 outcome, so each flip counts 1/fraction: net = gains/loss_frac -
losses/win_frac (defense) and the same for offense; SD from Poisson counts. Also the weighted mean HP-diff change.
Defense cells whose V18 result was neither W nor L (X no-contact, D draw) are sampled at --other; with --other 0
(the lossA set) they are absent and the estimate is labelled W/L-only. Every candidate cell must have a V18 row
(either alias, see basealias.py) or the script fails.
"""
import argparse, json, math, sys
from basealias import base_stems, lookup

ap = argparse.ArgumentParser()
ap.add_argument("out"); ap.add_argument("cells"); ap.add_argument("cands", nargs="+")
ap.add_argument("--loss", type=float, default=0.5); ap.add_argument("--win", type=float, default=0.1)
ap.add_argument("--off", type=float, default=0.03); ap.add_argument("--base", default="SUBMIT_apex_v18")
ap.add_argument("--other", type=float, default=0.0)
a = ap.parse_args()
cells = set()
for line in open(a.cells, encoding="utf-8"):
    f = line.split("#")[0].split()
    if len(f) == 4:
        cells.add((f[0], int(f[1]), f[2], f[3]))
R = {}
for line in open(a.out, encoding="utf-8"):
    try:
        r = json.loads(line)
    except ValueError:
        continue
    c = (r["opponent"], int(r["seed"]), r["side"], r.get("scenario", "neutral_duel"))
    if c in cells:
        R[(r["cand"].replace("\\", "/").split("/")[-1].rsplit(".", 1)[0], c)] = r
stems = base_stems(a.base)
missing = 0
for cand in a.cands:
    g = l = gx = og = ol = n = 0
    dhp = 0.0
    for (stem, c), r in R.items():
        if stem != cand:
            continue
        b = lookup(R, stems, c)
        if not b:
            missing += 1
            print(f"MISSING baseline for {cand} cell {c}", file=sys.stderr)
            continue
        frac = a.off if c[2] == "blue" else a.loss if b["tag"] == "L" else a.win if b["tag"] == "W" else a.other
        if frac <= 0:
            continue   # stratum not sampled at these fractions: pass the fractions mk_cells.py used
        n += 1
        dhp += ((r["hp_me"] - r["hp_opp"]) - (b["hp_me"] - b["hp_opp"])) / frac
        bw, cw = b["tag"] == "W", r["tag"] == "W"
        if c[2] == "blue":
            og += cw and not bw; ol += bw and not cw
        elif b["tag"] in ("L", "W"):
            g += cw and not bw; l += bw and not cw
        else:
            gx += cw
    net = g / a.loss - l / a.win + (gx / a.other if a.other > 0 else 0)
    sd = math.sqrt(g / a.loss ** 2 + l / a.win ** 2 + (gx / a.other ** 2 if a.other > 0 else 0))
    onet = (og - ol) / a.off
    print(f"{cand:8s} cells {n:4d}  def gains {g:3d} (+{gx} from X/D) losses {l:3d} -> weighted net {net:+7.1f} "
          f"(sd {sd:5.1f})  off {og}-{ol} -> {onet:+.0f}  weighted dHP sum {dhp:+9.0f}"
          + ("  [W/L-only estimate]" if a.other <= 0 else ""))
if missing:
    sys.exit(f"{missing} candidate cells have no baseline row: estimate incomplete")
