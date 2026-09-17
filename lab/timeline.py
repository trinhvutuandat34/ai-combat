"""Whole-match branch timeline and damage attribution from .acmi replays.

lab/diagnose.py answers "where does gun time come from" and reports only in-range /
in-cone time. That is silent on the fights that matter most for the remaining losses:
300 s matches lost on HP with zero cone time, and merges where both jets shoot and the
question is who aimed better. This reports, per replay and for BOTH jets:
  1. branch occupancy over the whole match, with mean range / ATA / AA / KCAS / altitude
  2. damage taken and dealt, attributed to (my branch, his branch, shooter's ATA tier)
  3. when and where the first hit landed

ACMI units (checked against scenario initial conditions): Distance is feet, the altitude in
`T=` is metres, CAS is metres per second. Each jet is the FIRST object seen with that colour;
later objects can reuse the colour and must not remap it.

Usage:
  python lab/timeline.py lab/results/v4b1diag_acmi/*.acmi
  python lab/timeline.py --top 8 "lab/results/v4b1diag_acmi/*phangman*"
"""
from __future__ import annotations

import argparse
import collections
import glob
import os
import sys

M_TO_FT = 3.28084
MPS_TO_KT = 1.94384


def tier(ata):
    for edge in (2, 10, 20, 30):
        if ata < edge:
            return f"<{edge}"
    return ">=30"


def parse(path):
    ids, state = {}, collections.defaultdict(dict)
    occ = {c: collections.defaultdict(lambda: [0.0] * 6) for c in ("Blue", "Red")}
    damage = {c: collections.Counter() for c in ("Blue", "Red")}   # damage TAKEN by colour
    hp_prev, first_hit, t_prev = {}, {}, None
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.rstrip("\n")
            if line.startswith("#"):
                t = float(line[1:])
                if t_prev is not None and "Blue" in ids and "Red" in ids:
                    dt = t - t_prev
                    jets = {"Blue": state[ids["Blue"]], "Red": state[ids["Red"]]}
                    for c, s in jets.items():
                        o = occ[c][s.get("node", "?")]
                        o[0] += dt
                        o[1] += dt * s.get("Distance", 0.0)
                        o[2] += dt * s.get("ATA", 0.0)
                        o[3] += dt * s.get("AA", 0.0)
                        o[4] += dt * s.get("CAS", 0.0) * MPS_TO_KT
                        o[5] += dt * s.get("alt", 0.0) * M_TO_FT
                    for c, foe in (("Blue", "Red"), ("Red", "Blue")):
                        me, him = jets[c], jets[foe]
                        hp = me.get("Health")
                        if c in hp_prev and hp is not None and hp < hp_prev[c]:
                            key = (me.get("node", "?"), him.get("node", "?"),
                                   tier(him.get("ATA", 180.0)))
                            damage[c][key] += hp_prev[c] - hp
                            first_hit.setdefault(c, (t, me.get("Distance", 0.0),
                                                     me.get("ATA", 0.0), him.get("ATA", 0.0)))
                        if hp is not None:
                            hp_prev[c] = hp
                t_prev = t
                continue
            parts = line.split(",")
            oid = parts[0]
            if not oid or oid == "0" or "=" in oid or not oid[0].isalnum():
                continue
            s = state[oid]
            for kv in parts[1:]:
                k, _, v = kv.partition("=")
                if k == "Color" and v in ("Blue", "Red") and v not in ids:
                    ids[v] = oid
                elif k == "T":
                    fields = v.split("|")
                    if len(fields) > 2 and fields[2]:
                        try:
                            s["alt"] = float(fields[2])
                        except ValueError:
                            pass
                elif k == "L1":
                    s["node"] = v.split()[0].replace("node=", "")
                elif k in ("Distance", "ATA", "AA", "CAS", "Health"):
                    try:
                        s[k] = float(v)
                    except ValueError:
                        pass
    return dict(end=t_prev or 0.0, hp=hp_prev, occ=occ, damage=damage, first_hit=first_hit)


def report(path, d, top):
    hp = d["hp"]
    print(f"\n=== {os.path.basename(path)}   end {d['end']:.0f}s   "
          f"HP blue {hp.get('Blue', float('nan')):.1f} : red {hp.get('Red', float('nan')):.1f}")
    for c in ("Blue", "Red"):
        fh = d["first_hit"].get(c)
        if fh:
            print(f"  first hit on {c}: t={fh[0]:.0f}s  range {fh[1]:.0f} ft  "
                  f"victim ATA {fh[2]:.0f}  shooter ATA {fh[3]:.0f}")
    for c in ("Blue", "Red"):
        occ = d["occ"][c]
        total = sum(o[0] for o in occ.values()) or 1.0
        print(f"  {c:<4} {'branch':<22}{'share':>6}{'range':>8}{'ATA':>5}{'AA':>5}{'KCAS':>6}{'kft':>6}")
        for name, o in sorted(occ.items(), key=lambda kv: -kv[1][0])[:top]:
            if o[0] <= 0:
                continue
            w = o[0]
            print(f"       {name:<22}{100 * o[0] / total:5.1f}%{o[1] / w:8.0f}{o[2] / w:5.0f}"
                  f"{o[3] / w:5.0f}{o[4] / w:6.0f}{o[5] / w / 1000:6.1f}")
    for c, foe in (("Blue", "Red"), ("Red", "Blue")):
        rows = d["damage"][c].most_common(4)
        if rows:
            print(f"  damage taken by {c}: " + "; ".join(
                f"{v:.0f}HP [{c.lower()}={a} {foe.lower()}={b} shooterATA{t}]"
                for (a, b, t), v in rows))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("replays", nargs="+", help=".acmi files or glob patterns")
    ap.add_argument("--top", type=int, default=6, help="branches listed per jet")
    args = ap.parse_args()
    paths = sorted({p for pattern in args.replays for p in (glob.glob(pattern) or [pattern])})
    missing = [p for p in paths if not os.path.isfile(p)]
    if missing:
        print("not found: " + ", ".join(missing))
        return 1
    for p in paths:
        report(p, parse(p), args.top)
    return 0


if __name__ == "__main__":
    sys.exit(main())
