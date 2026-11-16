"""Aim-quality scan of local games at 20 Hz (both jets): gun-window dwell by ATA tier, near-miss time (in range, ATA
just outside the open cone), nose oscillation (ATA reversals with >= 0.5 deg swing while in range), damage dealt.
  python lab/r2_tools/aimq.py ME.yaml --opps a.yaml b.yaml --seeds 1 2 [--scenario back_to_back] [--workers 4]
Prints one line per game (ME as blue) and the mean over games. Per pass = contiguous span with range 500-3,000 ft.
"""
import argparse, os, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hoprobe import run  # noqa: E402

FT = 1.0  # ACMI Distance is ft


def cone(t):  # R4 time-opened WEZ cone (deg)
    return 10.0 if t < 60 else 20.0 if t < 180 else 30.0


def side(rows, o, other):
    out = dict(rng=0.0, t2=0.0, t10=0.0, near=0.0, rev=0, dealt=0.0, passes=0)
    dt = 0.05
    prev = None; trend = 0; ext = None; inr = False
    for t, st in rows:
        d = st[o]
        try:
            ata = float(d.get("ATA", "nan")); rng = float(d.get("Distance", "nan")) * FT
        except ValueError:
            continue
        r_in = 500 <= rng <= 3000
        if r_in and not inr:
            out["passes"] += 1; prev = None; trend = 0; ext = None
        inr = r_in
        if not r_in:
            continue
        out["rng"] += dt
        c = cone(t)
        if ata < 2: out["t2"] += dt
        if ata < c: out["t10"] += dt
        elif ata < c + 5: out["near"] += dt
        if prev is not None:
            s = 1 if ata > prev else -1 if ata < prev else 0
            if s and trend and s != trend and ext is not None and abs(prev - ext) >= 0.5:
                out["rev"] += 1; ext = prev
            if s:
                if trend == 0: ext = prev
                trend = s
        prev = ata
    h0 = float(rows[0][1][other].get("Health", 100)); h1 = float(rows[-1][1][other].get("Health", 0))
    out["dealt"] = h0 - h1
    return out


def game(args):
    me, opp, seed, scen = args
    res, rows = run(me, opp, seed, scen)
    r = res if isinstance(res, dict) else vars(res)
    return opp, seed, r, side(rows, "100", "200"), side(rows, "200", "100")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("me"); ap.add_argument("--opps", nargs="+", required=True)
    ap.add_argument("--seeds", nargs="+", type=int, required=True)
    ap.add_argument("--scenario", default="back_to_back"); ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    jobs = [(a.me, o, s, a.scenario) for o in a.opps for s in a.seeds]
    keys = ("rng", "t2", "t10", "near", "rev", "dealt")
    tot = {k: [0.0, 0.0] for k in keys}; n = 0; w = 0
    with ProcessPoolExecutor(a.workers) as ex:
        for opp, seed, r, us, foe in ex.map(game, jobs):
            n += 1; w += r.get("winner") == "blue"
            for k in keys:
                tot[k][0] += us[k]; tot[k][1] += foe[k]
            print(f"{os.path.basename(opp)[:12]:12} {seed:>10} c{seed % 4} {r.get('winner', '?')[:4]:4} "
                  f"{r.get('condition', '?')[:8]:8} {r.get('time_s', 0):5.0f}s  " +
                  "  ".join(f"{k} {us[k]:.1f}/{foe[k]:.1f}" for k in keys), flush=True)
    print(f"MEAN n {n} W {w}  " + "  ".join(f"{k} {v[0] / n:.2f}/{v[1] / n:.2f}" for k, v in tot.items()))


if __name__ == "__main__":
    main()
