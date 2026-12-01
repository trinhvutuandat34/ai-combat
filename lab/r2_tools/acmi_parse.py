"""Parse a real (or lab) ACMI into per-sample rows for both jets, plus damage events and node segments.

  python lab/r2_tools/acmi_parse.py FILE.acmi [--every 0.5] [--t0 0 --t1 300] [--segments] [--hits]

Units (lab/timeline.py): T altitude metres, CAS m/s, Distance feet. Rows label OUR jet "Blue" and the opponent "Red"
whatever their colours: our jet is the one whose CallSign is --callsign (default BlackMamba, the training centre's
name for our team); if no object carries that call sign, the Blue-coloured jet is taken as ours.
Replays are for our own study only (rulebook 11) - never publish them or the parsed output.
"""
import argparse
import math
import re
import sys

M_FT, MS_KT = 3.28084, 1.94384
FIELDS = ("CAS", "Distance", "ATA", "AA", "HCA", "ClosureRate", "Health", "Nz", "Gtarget", "Throttle", "AB")


def own_color(path, callsign="BlackMamba"):
    """colour of the jet whose CallSign is exactly `callsign` ('Blue' / 'Red'). Properties are collected per object
    id across records (Color and CallSign may arrive in separate updates), as lab/league_scan.read() does. When no
    object carries the call sign the Blue jet is taken as ours and a warning goes to stderr."""
    call, color = {}, {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith(("#", "0,", "-")) or ("CallSign=" not in line and "Color=" not in line):
                continue
            oid, _, rest = line.rstrip("\n").partition(",")
            for prop in rest.split(","):
                k, _, v = prop.partition("=")
                if k == "CallSign":
                    call[oid] = v
                elif k == "Color":
                    color.setdefault(oid, v)
    mine = [o for o, cs in call.items() if cs == callsign and color.get(o) in ("Blue", "Red")]
    if not mine:
        print(f"acmi_parse: no aircraft with CallSign={callsign!r} in {path}; taking the Blue jet as ours",
              file=sys.stderr)
        return "Blue"
    return color[mine[0]]


def load(path, callsign="BlackMamba"):
    """-> (meta, frames) with frames = [(t, {'Blue': OUR state, 'Red': OPPONENT state})], state carried forward."""
    ids, cur, frames, t, meta = {}, {"Blue": {}, "Red": {}}, [], 0.0, {}
    mine = own_color(path, callsign)
    other = "Red" if mine == "Blue" else "Blue"
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.rstrip("\n")
            if line.startswith("#"):
                if cur["Blue"]:
                    frames.append((t, {k: dict(v) for k, v in cur.items()}))
                t = float(line[1:])
                continue
            if line.startswith("0,Comments="):
                meta.update(kv.split("=", 1) for kv in line[11:].split(";") if "=" in kv)
                continue
            if line.startswith("0,Event=Bookmark"):
                meta["result"] = line.split("|", 1)[1]
                continue
            oid, _, rest = line.partition(",")
            if f"Color={mine}" in rest and "Blue" not in ids:
                ids["Blue"] = oid
            elif f"Color={other}" in rest and "Red" not in ids:
                ids["Red"] = oid
            side = "Blue" if oid == ids.get("Blue") else "Red" if oid == ids.get("Red") else None
            if not side:
                continue
            s = cur[side]
            if rest.startswith("T="):
                p = rest[2:].split(",")[0].split("|")
                if len(p) >= 6:
                    s["alt"] = float(p[2]) * M_FT
                    s["roll"], s["pitch"], s["hdg"] = (float(x) if x else 0.0 for x in p[3:6])
                continue
            k, _, v = rest.partition("=")
            if k in FIELDS:
                try:
                    s[k] = float(v)
                except ValueError:
                    s[k] = v
            elif k == "L1":
                s["node"] = v.split()[0].replace("node=", "")
                s["L1"] = v
            elif k == "L2":
                s["L2"] = v
    if cur["Blue"]:
        frames.append((t, {k: dict(v) for k, v in cur.items()}))
    return meta, frames


def kt(s):
    return s.get("CAS", 0.0) * MS_KT


def segments(frames):
    """Blue node segments: [(t0, t1, node)]."""
    out, last, t0 = [], None, 0.0
    for t, st in frames:
        n = st["Blue"].get("node", "?")
        if n != last:
            if last is not None:
                out.append((t0, t, last))
            last, t0 = n, t
    out.append((t0, frames[-1][0], last))
    return out


def hits(frames):
    """Damage intervals per victim: [(victim, t0, t1, dHP, shooter ATA min/mean)]."""
    out = []
    for victim, shooter in (("Blue", "Red"), ("Red", "Blue")):
        open_, hp0, atas = None, None, []
        prev = 100.0
        for t, st in frames:
            hp = st[victim].get("Health", 100.0)
            if hp < prev - 1e-6:
                if open_ is None:
                    open_, hp0, atas = t, prev, []
                atas.append(st[shooter].get("ATA", 180.0))
                last_t = t
            elif open_ is not None and t - last_t > 0.5:
                out.append((victim, open_, last_t, hp0 - prev, min(atas), sum(atas) / len(atas)))
                open_ = None
            prev = hp
        if open_ is not None:
            out.append((victim, open_, last_t, hp0 - prev, min(atas), sum(atas) / len(atas)))
    return sorted(out, key=lambda r: r[1])


def row(t, st):
    b, r = st["Blue"], st["Red"]
    return (f"{t:6.1f} {b.get('node','?')[:16]:16} rng {b.get('Distance',0):6.0f} "
            f"B alt {b.get('alt',0):6.0f} kt {kt(b):4.0f} p {b.get('pitch',0):+4.0f} ATA {b.get('ATA',0):5.1f} "
            f"hp {b.get('Health',0):5.1f} | R alt {r.get('alt',0):6.0f} kt {kt(r):4.0f} p {r.get('pitch',0):+4.0f} "
            f"ATA {r.get('ATA',0):5.1f} hp {r.get('Health',0):5.1f} AB {r.get('AB','-')} HCA {b.get('HCA',0):5.1f} "
            f"clo {b.get('ClosureRate',0):+5.0f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--every", type=float, default=1.0)
    ap.add_argument("--t0", type=float, default=0.0)
    ap.add_argument("--t1", type=float, default=1e9)
    ap.add_argument("--segments", action="store_true")
    ap.add_argument("--hits", action="store_true")
    ap.add_argument("--rows", action="store_true")
    ap.add_argument("--callsign", default="BlackMamba", help="our jet's call sign (labelled Blue in the output)")
    a = ap.parse_args()
    meta, frames = load(a.path, a.callsign)
    print(meta.get("scenario"), meta.get("seed"), meta.get("result"), f"end {frames[-1][0]:.1f}s")
    if a.segments:
        for t0, t1, n in segments(frames):
            if t1 >= a.t0 and t0 <= a.t1:
                print(f"  seg {t0:6.1f}-{t1:6.1f} {n}")
    if a.hits:
        for v, t0, t1, d, amin, amean in hits(frames):
            print(f"  hit {v:4} {t0:6.1f}-{t1:6.1f} -{d:5.1f} shooterATA min {amin:4.1f} mean {amean:4.1f}")
    if a.rows:
        nxt = a.t0
        for t, st in frames:
            if a.t0 <= t <= a.t1 and t >= nxt - 1e-9:
                print(row(t, st))
                nxt = t + a.every


def summary(path, callsign="BlackMamba"):
    """One line per game: result, end time, HP, hits (dealt/taken, shooter ATA), min altitudes, top nodes."""
    import collections
    meta, frames = load(path, callsign)
    occ = collections.Counter()
    for (t0, _), (t1, st) in zip(frames, frames[1:]):
        occ[st["Blue"].get("node", "?")] += t1 - t0
    minb = min(st["Blue"].get("alt", 1e9) for _, st in frames)
    minr = min(st["Red"].get("alt", 1e9) for _, st in frames)
    h = hits(frames)
    fmt = lambda v: " ".join(f"{t0:.0f}s-{d:.0f}@{am:.0f}" for vv, t0, t1, d, amn, am in h if vv == v)
    top = " ".join(f"{n}:{s:.0f}" for n, s in occ.most_common(5))
    last = frames[-1][1]
    return (f"{meta.get('scenario','?'):13} {meta.get('seed','?'):>10} {meta.get('result','?')[:28]:28} "
            f"{frames[-1][0]:5.1f}s HP {last['Blue'].get('Health',0):5.1f}/{last['Red'].get('Health',0):5.1f} "
            f"minalt {minb:5.0f}/{minr:5.0f}\n      taken[{fmt('Blue')}] dealt[{fmt('Red')}]\n      nodes {top}")


if __name__ == "__main__":
    main()
