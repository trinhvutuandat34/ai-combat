"""Per-branch parameters and gate evidence for the RED jet across a set of real .acmi replays.

red_profile.py answers "which branch, how often". This answers what a stand-in author needs next:
  * the action each branch commands  - L1 pursuit/burst and L2 gmode/pwr/aim/lead/lag value counts,
  * the geometry band it runs in     - percentiles of range/ATA/AA/HCA/closure/speed/altitude/energy,
  * how it is entered and left       - every branch switch with the geometry at that tick, so a gate
                                       threshold shows up as a hard edge (e.g. entered only below 280 KCAS).
All geometry is from the RED jet's point of view (its ATA = red nose -> blue, alt_gap = blue - red,
e_diff = red specific energy - blue). ACMI units: Distance ft, CAS m/s, T altitude m.

  python lab/red_params.py "D:/replays/acmi8/*_vs_red_tracker_*.acmi"
  python lab/red_params.py "D:/replays/acmi8/*_vs_red_tactician_*.acmi" --branch merge_one_circle --switches
Replays are for our own study only (rulebook 11) - never publish them or the parsed output.
"""
from __future__ import annotations

import argparse
import collections
import glob
import re
import statistics

KT = 1.943844          # m/s -> kt
FT = 3.28084           # m -> ft
G = 32.174             # ft/s^2
SCEN = re.compile(r"_(headon|perch_offense|perch_defense|neutral|neutral_duel|duel)_s(\d+)_")
GEOM = ("range", "ata", "aa", "hca", "clo", "kcas", "foe_kcas", "alt", "alt_gap", "e_diff", "hp", "foe_hp",
        "foe_ata")


def _kv(s):
    return dict(p.split("=", 1) for p in s.split() if "=" in p)


def frames(path):
    """Yield (t, red_state, blue_state) once per frame after both jets exist."""
    ids, st, t = {}, collections.defaultdict(dict), None
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.rstrip("\n")
            if line.startswith("#"):
                if t is not None and "Red" in ids and "Blue" in ids:
                    yield t, st[ids["Red"]], st[ids["Blue"]]
                t = float(line[1:])
                continue
            oid, _, rest = line.partition(",")
            if not rest or oid == "0":
                continue
            if "Color=Red" in rest and "Red" not in ids:
                ids["Red"] = oid
            elif "Color=Blue" in rest and "Blue" not in ids:
                ids["Blue"] = oid
            s = st[oid]
            key, _, val = rest.partition("=")
            if key == "T":
                parts = val.split(",")[0].split("|")
                if len(parts) >= 3 and parts[2]:
                    s["alt_m"] = float(parts[2])
            elif key in ("L1", "L2", "L3"):
                s[key] = val
            else:
                try:
                    s[key] = float(val)
                except ValueError:
                    s[key] = val
    if t is not None and "Red" in ids and "Blue" in ids:
        yield t, st[ids["Red"]], st[ids["Blue"]]


def sample(r, b):
    if "L1" not in r or "alt_m" not in r or "alt_m" not in b:
        return None
    l1, l2 = _kv(r["L1"]), _kv(r.get("L2", ""))
    v_r, v_b = r.get("CAS", 0.0) * KT, b.get("CAS", 0.0) * KT
    alt_r, alt_b = r["alt_m"] * FT, b["alt_m"] * FT
    # specific energy with CAS as a speed proxy (same proxy both sides -> the difference is what matters)
    es = lambda alt, kt: alt + (kt / KT * FT) ** 2 / (2 * G)
    g = dict(range=r.get("Distance", 0.0), ata=r.get("ATA", 0.0), aa=r.get("AA", 0.0), hca=r.get("HCA", 0.0),
             clo=r.get("ClosureRate", 0.0), kcas=v_r, foe_kcas=v_b, alt=alt_r, alt_gap=alt_b - alt_r,
             e_diff=es(alt_r, v_r) - es(alt_b, v_b), hp=r.get("Health", 100.0), foe_hp=b.get("Health", 100.0),
             foe_ata=b.get("ATA", 0.0))
    act = dict(pursuit=l1.get("pursuit", "?"), burst=l1.get("burst", "?"), gmode=l2.get("gmode", "?"),
               pwr=l2.get("pwr", "?"), aim=l2.get("aim", "?"), lead=l2.get("lead", "?"), lag=l2.get("lag", "?"),
               lim=_kv(r.get("L3", "")).get("lim", r.get("L3", "?")))
    return l1.get("node", "?"), g, act


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, max(0, int(round(q * (len(xs) - 1)))))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pattern")
    ap.add_argument("--branch", default=None, help="only print this branch's switches in detail")
    ap.add_argument("--switches", action="store_true", help="list every switch into/out of --branch")
    args = ap.parse_args()
    paths = sorted(glob.glob(args.pattern))
    geo = collections.defaultdict(lambda: collections.defaultdict(list))
    acts = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    dur = collections.Counter()
    trans = collections.Counter()
    entries = collections.defaultdict(list)     # branch -> [(file, t, from, geom)]
    exits = collections.defaultdict(list)       # branch -> [(file, t, to, geom)]
    first = collections.Counter()               # branch active at the first frame
    for p in paths:
        m = SCEN.search(p)
        tag = f"{m.group(1)}_s{m.group(2)}" if m else p
        prev_node, prev_t = None, None
        for t, r, b in frames(p):
            s = sample(r, b)
            if s is None:
                continue
            node, g, act = s
            dt = (t - prev_t) if prev_t is not None else 0.0
            if prev_node is not None:
                dur[prev_node] += dt
            if prev_node is None:
                first[node] += 1
            elif node != prev_node:
                trans[(prev_node, node)] += 1
                entries[node].append((tag, t, prev_node, g))
                exits[prev_node].append((tag, t, node, g))
            for k in GEOM:
                geo[node][k].append(g[k])
            for k, v in act.items():
                acts[node][k][v] += 1
            prev_node, prev_t = node, t
    total = sum(dur.values()) or 1.0
    print(f"{len(paths)} replays, {total:.0f} s of red flight")
    order = sorted(geo, key=lambda n: -dur[n])
    for n in order:
        if args.branch and n != args.branch:
            continue
        print(f"\n== {n}  {100 * dur[n] / total:.1f}%  ({dur[n]:.0f} s, {len(entries[n])} entries, "
              f"first-frame {first[n]})")
        for k in ("pursuit", "burst", "gmode", "pwr", "aim", "lead", "lag", "lim"):
            c = acts[n][k]
            tot = sum(c.values())
            print(f"   {k:<8}" + "  ".join(f"{v}:{100 * cnt / tot:.0f}%" for v, cnt in c.most_common(5)))
        print("   geom      p5      p50      p95   (min..max)")
        for k in GEOM:
            xs = geo[n][k]
            print(f"   {k:<8}{pct(xs, .05):8.0f} {pct(xs, .5):8.0f} {pct(xs, .95):8.0f}   "
                  f"({min(xs):.0f}..{max(xs):.0f})")
        ins = collections.Counter(e[2] for e in entries[n])
        outs = collections.Counter(e[2] for e in exits[n])
        print("   from: " + ", ".join(f"{k} {v}" for k, v in ins.most_common(8)))
        print("   to  : " + ", ".join(f"{k} {v}" for k, v in outs.most_common(8)))
        for label, evs in (("entry", entries[n]), ("exit", exits[n])):
            if not evs:
                continue
            print(f"   at {label}:" + "".join(
                f"  {k} {min(e[3][k] for e in evs):.0f}/{statistics.median(e[3][k] for e in evs):.0f}/"
                f"{max(e[3][k] for e in evs):.0f}" for k in ("range", "ata", "aa", "hca", "kcas", "alt", "clo")))
        if args.switches and args.branch:
            for label, evs in (("IN ", entries[n]), ("OUT", exits[n])):
                for tag, t, other, g in evs:
                    print(f"   {label} {tag:<26} t={t:6.1f} {'from' if label == 'IN ' else 'to  '} {other:<22}"
                          + " ".join(f"{k}={g[k]:.0f}" for k in GEOM))
    if not args.branch:
        print("\ntransitions:")
        for (a, b2), c in trans.most_common(30):
            print(f"   {a:>24} -> {b2:<24} {c}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
