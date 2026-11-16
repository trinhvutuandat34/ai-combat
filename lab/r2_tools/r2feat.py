"""Observable OPPONENT behaviour features from real R2 replays (perch_offense role swap), one JSON row per match.

  python -I lab/r2_tools/r2feat.py ACMI_DIR OUT.jsonl

Only what the opponent's jet visibly did is used (rulebook 11.2: position/attitude, CAS, Nz, AB, ATA to us) - their
design fields are not in the replays. The features describe STYLE (how fast, how hard, how precise), to set the
parameter ranges of hand-written archetype families; nothing is fitted tick by tick.
Replays are for our own study only (rulebook 11.3) - never publish them or this output.
"""
import json
import os
import statistics as S
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acmi_parse as ap
from r2real import NAME


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))] if xs else None


def r1(x):
    return None if x is None else round(x, 1)


def at(fr, t):
    return next((st for tt, st in fr if tt >= t), fr[-1][1])


def window(fr, t0, t1):
    return [(t, st) for t, st in fr if t0 <= t < t1]


def att_feats(fr):
    """opponent ATTACKING (we defend). 'Red' = opponent in acmi_parse frames."""
    w30 = window(fr, 0, 30)
    w60 = window(fr, 0, 60)
    kt = lambda st: ap.kt(st["Red"])
    first3k = next((t for t, st in fr if st["Red"].get("Distance", 1e9) < 3000), None)
    trk = [st["Red"].get("ATA", 180) for t, st in fr if t < 60 and 3000 <= st["Red"].get("Distance", 1e9) < 6000
           and st["Blue"].get("ATA", 0) > 90]
    gun = [st["Red"].get("ATA", 180) for t, st in fr if t < 60 and 500 <= st["Red"].get("Distance", 1e9) <= 3000
           and st["Blue"].get("ATA", 0) > 90]
    vert = [abs(st["Red"].get("pitch", 0)) > 30 for t, st in window(fr, 20, 120)]
    return dict(
        kt0=r1(kt(fr[0][1])), kt10=r1(kt(at(fr, 10))), kt20=r1(kt(at(fr, 20))),
        kt_max30=r1(max(kt(st) for _, st in w30)), kt_p90_60=r1(pct([kt(st) for _, st in w60], 0.9)),
        ab10=r1(S.mean(st["Red"].get("AB", 0) == 1.0 for _, st in window(fr, 0, 10))),
        ab30=r1(S.mean(st["Red"].get("AB", 0) == 1.0 for _, st in w30)),
        nz30=r1(S.mean(st["Red"].get("Nz", 1) for _, st in w30)),
        nzmax30=r1(max(st["Red"].get("Nz", 1) for _, st in w30)),
        pitch30=r1(S.mean(st["Red"].get("pitch", 0) for _, st in w30)),
        dalt30=r1(w30[-1][1]["Red"].get("alt", 0) - fr[0][1]["Red"].get("alt", 0)),
        t_first3k=r1(first3k), rmin30=r1(min(st["Red"].get("Distance", 1e9) for _, st in w30)),
        trk_ata_med=r1(S.median(trk)) if trk else None, gun_ata_med=r1(S.median(gun)) if gun else None,
        gun_ata_p25=r1(pct(gun, 0.25)), vert_frac=r1(S.mean(vert)) if vert else None)


def def_feats(fr):
    """opponent DEFENDING (we attack)."""
    w10 = window(fr, 0, 10)
    w30 = window(fr, 0, 30)
    hdg = [st["Red"].get("hdg", 0) for _, st in w10]
    turn = sum(abs((b - a + 180) % 360 - 180) for a, b in zip(hdg, hdg[1:]))
    rolls = [st["Red"].get("roll", 0) for _, st in w30]
    rev = sum(1 for a, b in zip(rolls, rolls[1:]) if (a > 20 and b < -20) or (a < -20 and b > 20) or
              (abs(a) > 20 and abs(b) > 20 and a * b < 0))
    kt = lambda st: ap.kt(st["Red"])
    return dict(
        kt0=r1(kt(fr[0][1])), kt10=r1(kt(at(fr, 10))), kt30=r1(kt(at(fr, 30))),
        ab10=r1(S.mean(st["Red"].get("AB", 0) == 1.0 for _, st in w10)),
        nz10=r1(S.mean(st["Red"].get("Nz", 1) for _, st in w10)),
        nzmax10=r1(max(st["Red"].get("Nz", 1) for _, st in w10)),
        turn10=r1(turn), pitch10=r1(S.mean(st["Red"].get("pitch", 0) for _, st in w10)),
        pitchmax30=r1(max(st["Red"].get("pitch", 0) for _, st in w30)),
        pitchmin30=r1(min(st["Red"].get("pitch", 0) for _, st in w30)),
        dalt30=r1(w30[-1][1]["Red"].get("alt", 0) - fr[0][1]["Red"].get("alt", 0)) if w30 else None,
        roll_rev30=rev, rng30=r1(w30[-1][1]["Red"].get("Distance", 0)) if w30 else None)


def one(path):
    m = NAME.match(os.path.basename(path))
    day, att, dfn, seed, mid = m.groups()
    if not (att.startswith("blackmamba_") or dfn.startswith("blackmamba_")):
        return None    # live game between two other teams: no own jet
    meta, fr = ap.load(path)
    opp_att = not att.startswith("blackmamba_")
    f = att_feats(fr) if opp_att else def_feats(fr)
    return dict(mid=mid, live=day == "20261013", opp=att if opp_att else dfn, seed=int(seed),
                opp_role="att" if opp_att else "def", **f)


def main():
    d, outp = sys.argv[1], sys.argv[2]
    seen, n = set(), 0
    with open(outp, "w", encoding="utf-8") as f:
        for fn in sorted(os.listdir(d)):
            if not fn.endswith(".acmi"):
                continue
            mid = NAME.match(fn).group(5)
            if mid in seen:
                continue
            seen.add(mid)
            r = one(os.path.join(d, fn))
            if r:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
                n += 1
    print(n, "rows")


if __name__ == "__main__":
    main()
