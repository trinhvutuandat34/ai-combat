"""Branch-occupancy profile of the RED jet across a set of .acmi replays.

Used to recalibrate the lab/reds stand-ins against real training-centre replays: profile the real
antagonist and the stand-in on the same battery cells and compare shares, mean range, ATA and speed.
ACMI units: Distance is feet, CAS is m/s. The red jet is the first object seen with Color=Red.

  python lab/red_profile.py "D:/replays/*_vs_red_phangman_*.acmi"
  python lab/red_profile.py --by-scenario "lab/results/phang8_acmi/*.acmi"
"""
from __future__ import annotations

import argparse
import collections
import glob
import re
import sys

SCEN = re.compile(r"(headon|perch_offense|perch_defense|neutral)")


def profile(paths):
    occ = collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0.0])
    per_scen = collections.defaultdict(collections.Counter)
    for p in paths:
        m = SCEN.search(p)
        scen = m.group(1) if m else "?"
        ids, st, t_prev = {}, {}, None
        with open(p, encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.rstrip("\n")
                if line.startswith("#"):
                    t = float(line[1:])
                    if t_prev is not None and "Red" in ids:
                        r = st.get(ids["Red"], {})
                        dt = t - t_prev
                        node = r.get("node", "?")
                        o = occ[node]
                        o[0] += dt
                        o[1] += dt * r.get("Distance", 0.0)
                        o[2] += dt * r.get("ATA", 0.0)
                        o[3] += dt * r.get("CAS", 0.0) * 1.94384
                        per_scen[scen][node] += dt
                    t_prev = t
                    continue
                parts = line.split(",")
                oid = parts[0]
                if not oid or oid == "0" or "=" in oid or not oid[0].isalnum():
                    continue
                s = st.setdefault(oid, {})
                for kv in parts[1:]:
                    k, _, v = kv.partition("=")
                    if k == "Color" and v in ("Blue", "Red") and v not in ids:
                        ids[v] = oid
                    elif k == "L1":
                        s["node"] = v.split()[0].replace("node=", "")
                    elif k in ("Distance", "ATA", "CAS"):
                        try:
                            s[k] = float(v)
                        except ValueError:
                            pass
    return occ, per_scen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("replays", nargs="+", help=".acmi files or glob patterns")
    ap.add_argument("--by-scenario", action="store_true")
    args = ap.parse_args()
    paths = sorted({p for pat in args.replays for p in (glob.glob(pat) or [pat])})
    occ, per_scen = profile(paths)
    total = sum(o[0] for o in occ.values()) or 1.0
    print(f"{len(paths)} replays, {total:.0f} s of red flight")
    print(f"  {'branch':<22}{'share':>7}{'range':>8}{'ATA':>6}{'KCAS':>6}")
    for name, o in sorted(occ.items(), key=lambda kv: -kv[1][0]):
        w = o[0] or 1.0
        print(f"  {name:<22}{100 * o[0] / total:6.1f}%{o[1] / w:8.0f}{o[2] / w:6.0f}{o[3] / w:6.0f}")
    if args.by_scenario:
        for scen, c in sorted(per_scen.items()):
            tt = sum(c.values()) or 1.0
            print(f"  {scen:<14} " + "  ".join(f"{k} {100 * v / tt:.0f}%" for k, v in c.most_common(5)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
