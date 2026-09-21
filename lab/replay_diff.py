"""Tick-by-tick diff of a lab replay against the real replay of the same battery cell.

The engine is deterministic and the local IC equals the server's, so a stand-in red whose tree matches
the real one reproduces the real replay exactly (same branch every tick, same HP, same end time). The
first tick where the RED jet's branch (L1 node) differs points at the gate the stand-in has wrong;
the geometry printed around that tick shows which threshold to move.

  python lab/replay_diff.py REAL.acmi LAB.acmi [--context 1.0]
  python lab/replay_diff.py --real-dir "D:/replays/acmi8" --lab-dir lab/results/tac_v1_acmi --match tactician

Pairs are matched on (scenario, seed) from the file names. Replays are for our own study only (rulebook 11).
"""
from __future__ import annotations

import argparse
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from red_params import frames, sample  # noqa: E402

KEY = re.compile(r"(headon|perch_offense|perch_defense|neutral_duel|neutral|duel)_s(\d+)")


def ticks(path):
    out = []
    hdg_r, hdg_b = [], []
    for t, r, b in frames(path):
        s = sample(r, b)
        if s is not None:
            node, g, act = s
            # heading rates (deg/s, +right) over the last ~0.3 s: the flow conditions (one/two_circle) key on them
            hdg_r.append((t, r.get("HDG", 0.0)))
            hdg_b.append((t, b.get("HDG", 0.0)))
            del hdg_r[:-10], hdg_b[:-10]
            g = dict(g, rt=_rate(hdg_r), bt=_rate(hdg_b))
            out.append((round(t, 2), node, g, act, b.get("L1", "")))
    return out


def _rate(h):
    if len(h) < 2 or h[-1][0] <= h[0][0]:
        return 0.0
    return ((h[-1][1] - h[0][1] + 540) % 360 - 180) / (h[-1][0] - h[0][0])


def _geo(g):
    return (f"rng={g['range']:6.0f} ata={g['ata']:4.0f} aa={g['aa']:4.0f} hca={g['hca']:4.0f} clo={g['clo']:6.0f} "
            f"kt={g['kcas']:4.0f}/{g['foe_kcas']:4.0f} ed={g['e_diff']:6.0f} alt={g['alt']:6.0f} "
            f"hp={g['hp']:3.0f}/{g['foe_hp']:3.0f} rt={g['rt']:+5.1f} bt={g['bt']:+5.1f}")


def diff(real_path, lab_path, context=1.0, quiet=False):
    real, lab = ticks(real_path), ticks(lab_path)
    li = {t: i for i, (t, *_rest) in enumerate(lab)}
    first = None
    blue_first = None
    geo_first = None
    for i, (t, node, g, act, bl1) in enumerate(real):
        j = li.get(t)
        if j is None:
            continue
        lnode, lg, lact, lbl1 = lab[j][1], lab[j][2], lab[j][3], lab[j][4]
        if blue_first is None and bl1.split(" ")[0] != lbl1.split(" ")[0]:
            blue_first = t
        if geo_first is None and (abs(lg["range"] - g["range"]) > 20 or abs(lg["ata"] - g["ata"]) > 1.0
                                  or abs(lg["kcas"] - g["kcas"]) > 2 or abs(lg["alt"] - g["alt"]) > 20):
            geo_first = (t, node, lnode, {k: lact[k] for k in lact if lact[k] != act[k]},
                         {k: (act[k], lact[k]) for k in act})
        if lnode != node:
            first = (i, t)
            break
    end_r, end_l = real[-1], lab[-1]
    summary = (f"real end {end_r[0]:6.1f}s hp {end_r[2]['hp']:5.1f}/{end_r[2]['foe_hp']:5.1f}   "
               f"lab end {end_l[0]:6.1f}s hp {end_l[2]['hp']:5.1f}/{end_l[2]['foe_hp']:5.1f}")
    if first is None:
        if not quiet:
            print(f"   IDENTICAL red branch sequence over the common span.  {summary}")
        return None, summary
    i, t = first
    if not quiet:
        print(f"   first red divergence t={t:.2f}  real={real[i][1]}  lab={lab[li[t]][1]}"
              + (f"   (blue diverged first at {blue_first:.2f})" if blue_first is not None and blue_first < t else "")
              + f"   {summary}")
        if geo_first is not None and geo_first[0] < t - 0.2:
            gt, rn, ln, dact, allact = geo_first
            print(f"   ! geometry split first at t={gt:.2f} while both in {rn}/{ln}; "
                  f"L1/L2 real->lab: " + ", ".join(f"{k} {a}->{b}" for k, (a, b) in allact.items() if a != b or k in dact))
        for k in range(len(real)):
            tk = real[k][0]
            if t - context <= tk <= t + 0.3 and tk in li:
                a, b = real[k], lab[li[tk]]
                same = abs(a[2]["range"] - b[2]["range"]) < 5 and abs(a[2]["ata"] - b[2]["ata"]) < 0.5
                print(f"     {tk:6.2f} real {a[1]:<22} {_geo(a[2])}")
                if not same or a[1] != b[1]:
                    print(f"            lab  {b[1]:<22} {_geo(b[2])}  {b[3]['gmode']}")
    return t, summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("real", nargs="?")
    ap.add_argument("lab", nargs="?")
    ap.add_argument("--real-dir")
    ap.add_argument("--lab-dir")
    ap.add_argument("--match", default="", help="substring of the real file names (e.g. tactician)")
    ap.add_argument("--context", type=float, default=1.0)
    args = ap.parse_args()
    if args.real and args.lab:
        diff(args.real, args.lab, args.context)
        return 0
    labs = {}
    for p in glob.glob(os.path.join(args.lab_dir, "*.acmi")):
        m = KEY.search(os.path.basename(p))
        if m:
            labs[(m.group(1), m.group(2))] = p
    for p in sorted(glob.glob(os.path.join(args.real_dir, f"*{args.match}*.acmi"))):
        m = KEY.search(os.path.basename(p))
        if not m:
            continue
        lp = labs.get((m.group(1), m.group(2)))
        print(f"== {m.group(1)} s{m.group(2)}")
        if lp is None:
            print("   (no lab replay)")
            continue
        diff(p, lp, args.context)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
