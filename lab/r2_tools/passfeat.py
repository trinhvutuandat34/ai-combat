"""Observable PASS / TURN-AROUND features from any ACMI (real or lab): what each jet does around and after every close
pass, to compare real opponents with our lab families (calibration, not fitting - nothing here builds a tree).

  python -I lab/r2_tools/passfeat.py OUT.jsonl ACMI [ACMI ...]      (directories are expanded to *.acmi)

Per game (our jet = CallSign BlackMamba, else Blue; see acmi_parse.load), for each of the first 4 close passes
(range minimum < 3,000 ft, 3 s apart):
  t, range_min, min ATA (ours / theirs) inside 500-3,000 ft, damage taken each side in the pass,
  AFTER the pass (t_min .. t_min + 12 s), for both jets: speed at +12 s, minimum speed, altitude change, mean pitch,
  mean |Nz|, afterburner fraction,
  NEXT ENTRY (first sample after the pass with range < 3,000 ft again): ATA ours / theirs, speeds, altitude difference.
Replays are for our own study only (rulebook 11.3) - never publish them or this output.
"""
import glob
import json
import os
import statistics as S
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acmi_parse as ap

KT = ap.MS_KT


def feats(path):
    meta, fr = ap.load(path)
    T = [t for t, _ in fr]
    rng = [st["Blue"].get("Distance", 1e9) for _, st in fr]
    mins = []
    for i in range(1, len(fr) - 1):
        if T[i] < 3 or rng[i] >= 3000:
            continue
        if rng[i] <= rng[i - 1] and rng[i] <= rng[i + 1]:
            if mins and T[i] - T[mins[-1]] < 3:
                if rng[i] < rng[mins[-1]]:
                    mins[-1] = i
                continue
            mins.append(i)
    passes = []
    for n, i in enumerate(mins[:4]):
        j = i
        while j > 0 and rng[j - 1] <= 3000 and rng[j - 1] >= rng[j]:
            j -= 1
        win = [k for k in range(j, i + 1) if rng[k] >= 500] or [j]
        hp0 = {c: fr[max(0, j - 3)][1][c].get("Health", 100.0) for c in ("Blue", "Red")}
        k_end = next((k for k in range(i, len(fr)) if T[k] >= T[i] + 1.0), len(fr) - 1)
        hp1 = {c: fr[k_end][1][c].get("Health", 100.0) for c in ("Blue", "Red")}
        k12 = next((k for k in range(i, len(fr)) if T[k] >= T[i] + 12.0), len(fr) - 1)
        after = range(i, k12 + 1)
        p = dict(n=n + 1, t=round(T[i], 1), range_min=round(rng[i]),
                 ata_min=[round(min(fr[k][1][c].get("ATA", 180) for k in win), 1) for c in ("Blue", "Red")],
                 dmg_taken=[round(hp0[c] - hp1[c], 1) for c in ("Blue", "Red")])
        for c, tag in (("Blue", "us"), ("Red", "op")):
            sp = [ap.kt(fr[k][1][c]) for k in after]
            p[f"{tag}_kt12"] = round(sp[-1])
            p[f"{tag}_ktmin"] = round(min(sp))
            p[f"{tag}_dalt"] = round(fr[k12][1][c].get("alt", 0) - fr[i][1][c].get("alt", 0))
            p[f"{tag}_pitch"] = round(S.mean(fr[k][1][c].get("pitch", 0) for k in after), 1)
            p[f"{tag}_nz"] = round(S.mean(abs(fr[k][1][c].get("Nz", 1) or 1) for k in after), 2)
            p[f"{tag}_ab"] = round(S.mean(1.0 if str(fr[k][1][c].get("AB", 0)) not in ("0", "0.0", "False", "") else 0.0
                                          for k in after), 2)
        nxt = next((k for k in range(k_end, len(fr)) if rng[k] < 3000 and T[k] > T[i] + 3), None)
        if nxt is not None:
            b, r = fr[nxt][1]["Blue"], fr[nxt][1]["Red"]
            p["next"] = dict(t=round(T[nxt], 1), ata=[round(b.get("ATA", 180), 1), round(r.get("ATA", 180), 1)],
                             kt=[round(ap.kt(b)), round(ap.kt(r))], dalt=round(b.get("alt", 0) - r.get("alt", 0)))
        passes.append(p)
    hb, hr = fr[-1][1]["Blue"].get("Health", 100.0), fr[-1][1]["Red"].get("Health", 100.0)
    return dict(file=os.path.basename(path), scenario=meta.get("scenario"), seed=meta.get("seed"),
                t_end=round(T[-1], 1), hp=[round(hb, 1), round(hr, 1)],
                res="W" if hr <= 0 or (T[-1] >= 299 and hb > hr) else "L" if hb <= 0 or (T[-1] >= 299 and hr > hb) else "D/X",
                passes=passes)


def main():
    out = sys.argv[1]
    paths = []
    for a in sys.argv[2:]:
        paths += sorted(glob.glob(os.path.join(a, "*.acmi"))) if os.path.isdir(a) else [a]
    with open(out, "w", encoding="utf-8") as f:
        for p in paths:
            try:
                f.write(json.dumps(feats(p)) + "\n")
            except Exception as exc:            # a truncated replay is skipped, never silently mixed in
                print(f"skip {p}: {exc}", file=sys.stderr)
    print(f"{len(paths)} replays -> {out}")


if __name__ == "__main__":
    main()
