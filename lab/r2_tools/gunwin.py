"""Gun-window tracking quality from back_to_back / butterfly ACMI (timed WEZ: 10 deg open from 0 s, 20 from 60 s,
30 from 180 s; range 500-3,000 ft; 50 HP/s x tier 1.0 <2, 0.75 <10, 0.5 <20, 0.25 <30 deg).
Per side: firing seconds and tier mix, NEAR seconds (in range, ATA within 5 deg OUTSIDE the open cone = missed by
nose error), and per tracking window (range < 3,500 ft, ATA < open + 10) the nose oscillation: ATA reversals of
>= 0.5 deg and roll-error (RollOff) sign flips per second, with the active node. Replays are for our own study only
(rulebook 11.3).
  python lab/r2_tools/gunwin.py FILE.acmi ... [--me Blue|Red|auto] [--windows]
auto: scrim file names "<us>_scrim_vs_..." -> we are Blue when the name starts with blackmamba, else Red."""
import argparse
import os
import re

TIER = ((2, 1.0), (10, 0.75), (20, 0.5), (30, 0.25))
KEYS = ("ATA", "Distance", "Health", "RollOff", "Nz", "Gtarget")


def open_cone(t):
    return 10 if t < 60 else 20 if t < 180 else 30


def factor(ata, t):
    if ata >= open_cone(t):
        return 0.0
    return next(f for lim, f in TIER if ata < lim)


def parse(path):
    color, cur, t, frames = {}, {}, 0.0, []
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if line[0] == "#":
                if len(color) == 2:
                    frames.append((t, {k: dict(v) for k, v in cur.items()}))
                t = float(line[1:])
                continue
            m = re.match(r"(\d+),(.*)", line.rstrip("\n"))
            if not m or m.group(1) == "0":
                continue
            oid, rest = m.groups()
            s = cur.setdefault(oid, {"node": "?", "roll": 0.0})
            for p in rest.split(","):
                k, _, v = p.partition("=")
                if k == "Color":
                    color.setdefault(oid, v)       # later Color=Grey marks the dead aircraft
                elif k == "T":
                    parts = v.split("|")
                    if len(parts) > 3 and parts[3]:
                        s["roll"] = float(parts[3])
                elif k == "L1":
                    s["node"] = v.split()[0][5:] if v.startswith("node=") else v
                elif k in KEYS:
                    try:
                        s[k] = float(v)
                    except ValueError:
                        pass
    return color, frames


def windows(frames, oid):
    out, w = [], None
    for t, st in frames:
        s = st.get(oid, {})
        ata, rng = s.get("ATA", 180.0), s.get("Distance", 1e9)
        if rng < 3500 and ata < open_cone(t) + 10:
            if w is None:
                w = []
            w.append((t, ata, s.get("RollOff", 0.0), rng, s.get("node", "?")))
        elif w is not None:
            out.append(w)
            w = None
    if w:
        out.append(w)
    return [w for w in out if w[-1][0] - w[0][0] >= 0.3]


def reversals(xs, tol):
    n, ext, d = 0, xs[0], 0
    for x in xs[1:]:
        if d >= 0 and x < ext - tol:
            n += d > 0; d, ext = -1, x
        elif d <= 0 and x > ext + tol:
            n += d < 0; d, ext = 1, x
        elif (d >= 0 and x > ext) or (d <= 0 and x < ext):
            ext = x
    return n


def side_stats(frames, oid):
    fire = near = exp = 0.0
    tiers = [0.0] * 4
    for (t0, st), (t1, _) in zip(frames, frames[1:]):
        s = st.get(oid, {})
        dt, ata, rng = t1 - t0, s.get("ATA", 180.0), s.get("Distance", 1e9)
        if not 500 <= rng <= 3000:
            continue
        f = factor(ata, t0)
        if f:
            fire += dt; exp += 50 * f * dt
            tiers[[lim for lim, _ in TIER].index(next(lim for lim, _ in TIER if ata < lim))] += dt
        elif ata < open_cone(t0) + 5:
            near += dt
    ws = windows(frames, oid)
    wdur = sum(w[-1][0] - w[0][0] for w in ws) or 1e-9
    arev = sum(reversals([x[1] for x in w], 0.5) for w in ws)
    rflip = sum(sum((a[2] > 0) != (b[2] > 0) and abs(a[2] - b[2]) > 20 for a, b in zip(w, w[1:])) for w in ws)
    return dict(fire=fire, near=near, exp=exp, tiers=tiers, ws=ws, wdur=wdur, arev=arev / wdur, rflip=rflip / wdur)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--me", default="auto")
    ap.add_argument("--windows", action="store_true")
    a = ap.parse_args()
    for path in a.files:
        color, frames = parse(path)
        name = os.path.basename(path)
        me = a.me if a.me != "auto" else ("Blue" if name.split("_", 2)[-1].startswith("blackmamba") else "Red")
        us = next(i for i, c in color.items() if c == me)
        foe = next(i for i in color if i != us)
        seed = re.search(r"_s(\d+)_", name)
        hp = frames[-1][1]
        print(f"== {name[:60]}  cell {int(seed.group(1)) % 4 if seed else '?'}  end {frames[-1][0]:.1f} s  HP us "
              f"{hp[us].get('Health', 0):.0f} foe {hp[foe].get('Health', 0):.0f}")
        for lab, oid in (("us ", us), ("foe", foe)):
            s = side_stats(frames, oid)
            print(f"   {lab} fire {s['fire']:5.1f} s (tier <2 {s['tiers'][0]:.1f} / <10 {s['tiers'][1]:.1f} / <20 "
                  f"{s['tiers'][2]:.1f} / <30 {s['tiers'][3]:.1f})  NEAR-miss {s['near']:5.1f} s  exp dmg {s['exp']:5.1f}"
                  f"  track {s['wdur']:5.1f} s  ATA reversals {s['arev']:.2f}/s  roll flips {s['rflip']:.2f}/s")
            if a.windows:
                for w in s["ws"]:
                    atas = [x[1] for x in w]
                    nodes = sorted({x[4] for x in w})
                    print(f"      t {w[0][0]:6.1f}-{w[-1][0]:6.1f}  rng {w[0][3]:5.0f}->{w[-1][3]:5.0f}  ATA min {min(atas):5.1f}"
                          f" mean {sum(atas) / len(atas):5.1f}  rev {reversals(atas, 0.5)}  open {open_cone(w[0][0])}  {','.join(nodes)}")


if __name__ == "__main__":
    main()
