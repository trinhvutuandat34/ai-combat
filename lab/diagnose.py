"""Replay diagnosis - where does gun time come from, and where is it being thrown away.

Built on the engine's own parser (`aircombat.debrief.trace.parse_trace`) rather than a
hand-rolled one. Starter-pack log 5 is a cautionary tale about this: `.acmi` records CAS
in m/s, a home-grown parser read it as knots, and the team spent hours concluding the
engine was broken. parse_trace already does the conversions.

Reports, for one side across any number of replays:
  1. time inside the 500-3,000 ft range band, split by ATA  -> where damage comes from
  2. aspect (AA) while inside the 30 deg cone               -> which BEM shot category
  3. commanded pursuit geometry while inside the cone       -> aiming, or aiming away
  4. commanded vs available G by ATA band                   -> pull left on the table
  5. active branch during firing opportunities              -> which branch owns them

Usage:
  python lab/diagnose.py --side blue lab/results/apex_v1_acmi/*.acmi
  python lab/diagnose.py --side blue --name BlackMamba acmi/*.acmi
"""
from __future__ import annotations

import argparse
import collections
import glob
import os
import sys

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from aircombat.debrief.trace import parse_trace          # noqa: E402
from aircombat.geometry.units import WEZ_ATA_TIERS       # noqa: E402

WEZ_LO_FT, WEZ_HI_FT = 500.0, 3000.0
DPS = 50.0                                    # rulebook 4: 50 HP/s x angle coefficient

ATA_EDGES = [0, 2, 10, 20, 30, 45, 60, 90, 181]
AA_EDGES = [0, 30, 60, 90, 120, 150, 181]


def coef(ata):
    """Rulebook 4 angle-coefficient staircase, vectorised."""
    out = np.zeros_like(ata, dtype=float)
    prev = 0.0
    for edge, c in WEZ_ATA_TIERS:
        out[(ata >= prev) & (ata < edge)] = c
        prev = edge
    return out


def bands(edges):
    return [(edges[i], edges[i + 1]) for i in range(len(edges) - 1)]


def label(lo, hi):
    return f"{lo}-{'180' if hi > 180 else hi}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--side", choices=("blue", "red"), default="blue")
    ap.add_argument("--name", default=None, help="label for the report header")
    args = ap.parse_args()

    paths = []
    for f in args.files:                       # expand globs ourselves for Windows
        paths.extend(sorted(glob.glob(f)) or [f])

    ata_t = collections.Counter()              # in range, by ATA band -> seconds
    aa_in = collections.Counter()              # inside the cone, by AA band -> seconds
    aa_all = collections.Counter()
    pursuit_in = collections.Counter()
    node_in = collections.Counter()
    node_door = collections.Counter()
    gacc = collections.defaultdict(lambda: collections.Counter())
    out_of_range_aimed = 0.0
    total_time = 0.0
    n_files = 0

    for p in paths:
        try:
            sides, _events = parse_trace(p)
        except Exception as exc:
            print(f"  [skip] {os.path.basename(p)}: {type(exc).__name__}: {exc}")
            continue
        s = sides.get(args.side)
        o = sides.get("red" if args.side == "blue" else "blue")
        if s is None:
            continue
        n_files += 1

        t = np.asarray(s.t, dtype=float)
        dt = np.diff(t, prepend=t[0])
        dt[(dt <= 0) | (dt > 1.0)] = 0.0       # drop the seam at t0 and any log gaps
        ata = np.asarray(s.ata, dtype=float)
        aa = np.asarray(s.aa, dtype=float)
        rng = np.asarray(s.dist, dtype=float)
        total_time += float(dt.sum())

        in_rng = (rng >= WEZ_LO_FT) & (rng <= WEZ_HI_FT)
        in_cone = in_rng & (ata < 30.0)
        out_of_range_aimed += float(dt[(rng > WEZ_HI_FT) & (ata < 30.0)].sum())

        for lo, hi in bands(ATA_EDGES):
            m = in_rng & (ata >= lo) & (ata < hi)
            ata_t[label(lo, hi)] += float(dt[m].sum())
        for lo, hi in bands(AA_EDGES):
            m = (aa >= lo) & (aa < hi)
            aa_all[label(lo, hi)] += float(dt[in_rng & m].sum())
            aa_in[label(lo, hi)] += float(dt[in_cone & m].sum())

        pur = np.asarray(s.pursuit, dtype=object)
        nod = np.asarray(s.node, dtype=object)
        for i in np.flatnonzero(in_cone):
            pursuit_in[str(pur[i])] += dt[i]
            node_in[str(nod[i])] += dt[i]
        door = in_rng & (ata >= 30.0) & (ata < 45.0)
        for i in np.flatnonzero(door):
            node_door[str(nod[i])] += dt[i]

        gt, ga = np.asarray(s.gtgt, dtype=float), np.asarray(s.gavail, dtype=float)
        cas = np.asarray(s.cas, dtype=float)
        clo = np.asarray(s.clo, dtype=float)
        for name, lo, hi in (("in-cone 0-30", 0, 30), ("doorstep 30-45", 30, 45),
                             ("wide 45-90", 45, 90), ("away 90+", 90, 181)):
            m = in_rng & (ata >= lo) & (ata < hi)
            w = dt[m].sum()
            if w <= 0:
                continue
            g = gacc[name]
            g["s"] += w
            g["gt"] += float((gt[m] * dt[m]).sum())
            g["ga"] += float((ga[m] * dt[m]).sum())
            g["cas"] += float((cas[m] * dt[m]).sum())
            g["clo"] += float((clo[m] * dt[m]).sum())

    who = args.name or args.side.upper()
    print(f"\n{'=' * 72}\n  {who} - {n_files} replays, {total_time:.0f} s of flight\n{'=' * 72}")

    print(f"\n1. Time inside the {WEZ_LO_FT:.0f}-{WEZ_HI_FT:.0f} ft range band, by ATA")
    print(f"   {'ATA band':<12}{'coef':>6}{'seconds':>10}{'damage HP':>11}   {'share':>6}")
    tot_rng = sum(ata_t.values()) or 1.0
    dmg_tot = 0.0
    for lo, hi in bands(ATA_EDGES):
        k = label(lo, hi)
        c = coef(np.array([float(lo)]))[0] if lo < 30 else 0.0
        d = DPS * c * ata_t[k]
        dmg_tot += d
        print(f"   {k:<12}{c:>6.2f}{ata_t[k]:>10.1f}{d:>11.1f}   "
              f"{100 * ata_t[k] / tot_rng:>5.1f}%")
    in_cone_s = sum(ata_t[label(lo, hi)] for lo, hi in bands(ATA_EDGES) if lo < 30)
    print(f"   {'-' * 46}")
    print(f"   in range           {tot_rng:>10.1f}")
    print(f"   of that, in cone   {in_cone_s:>10.1f}   "
          f"({100 * in_cone_s / tot_rng:.1f}%)   -> {dmg_tot:.0f} HP")
    print(f"   aimed but >3,000ft {out_of_range_aimed:>10.1f}")

    print(f"\n2. Aspect while inside the cone   (BEM 4.5.31: <30 low, 30-70 medium, >=70 high)")
    print(f"   {'AA band':<12}{'in range s':>12}{'in cone s':>12}{'cone share':>12}")
    tin = sum(aa_in.values()) or 1.0
    for lo, hi in bands(AA_EDGES):
        k = label(lo, hi)
        print(f"   {k:<12}{aa_all[k]:>12.1f}{aa_in[k]:>12.1f}"
              f"{100 * aa_in[k] / tin:>11.1f}%")

    print(f"\n3. Commanded pursuit while inside the cone")
    for p, v in pursuit_in.most_common():
        print(f"   pursuit={p:<8}{v:>9.1f} s{100 * v / tin:>8.1f}%")

    print(f"\n4. Commanded vs available G, by ATA band (in range)")
    print(f"   {'band':<16}{'sec':>8}{'Gcmd':>7}{'Gavail':>8}{'unused':>8}"
          f"{'KCAS':>7}{'closure':>9}")
    for name in ("in-cone 0-30", "doorstep 30-45", "wide 45-90", "away 90+"):
        g = gacc.get(name)
        if not g or not g["s"]:
            continue
        s = g["s"]
        print(f"   {name:<16}{s:>8.1f}{g['gt'] / s:>7.2f}{g['ga'] / s:>8.2f}"
              f"{(g['ga'] - g['gt']) / s:>8.2f}{g['cas'] / s:>7.0f}{g['clo'] / s:>9.0f}")

    for title, ctr in (("inside the cone (the shot)", node_in),
                       ("at the doorstep, ATA 30-45", node_door)):
        tot = sum(ctr.values()) or 1.0
        print(f"\n5. Active branch {title}")
        for nm, v in ctr.most_common(8):
            print(f"   {nm:<28}{v:>9.1f} s{100 * v / tot:>8.1f}%")
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
