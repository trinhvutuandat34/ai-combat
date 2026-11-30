"""Damage we take within 12 s after a deck recovery (recover_* node) in real replays, per folder / scenario.
  python -I lab/r2_tools/realrec.py DIR [DIR ...]
Replays are for our own study only (rulebook 11)."""
import collections as C, os, re, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import league_scan as ls  # noqa: E402
SCEN = re.compile(r"_(neutral_duel|perch_offense|butterfly|back_to_back)_s(\d+)_")


def one(path):
    try:
        d = ls.read(path, me_callsign="BlackMamba")
    except LookupError:
        return None
    T, M = d["t"], d["me"]
    rec = [T[i] for i in range(len(T)) if M[i]["node"].startswith("recover_")]
    taken = [e for e in d["events"] if e["victim"] == "me" and e["d"] > 0]
    after = sum(e["d"] for e in taken if any(0 <= e["t"] - r <= 12 for r in rec))
    who, cond = d["result"] or ("?", "?")
    lost = not (d["my_color"] and who.startswith(d["my_color"].upper())) and not who.startswith("DRAW")
    return (os.path.basename(os.path.dirname(path)), SCEN.search(os.path.basename(path)).group(1),
            bool(rec), round(after, 1), round(sum(e["d"] for e in taken), 1), lost)


if __name__ == "__main__":
    fs = [os.path.join(dr, f) for dr in sys.argv[1:] for f in sorted(os.listdir(dr))
          if SCEN.search(f) and "blackmamba" in f.lower() and "(1)" not in f]
    with Pool(7) as p:
        rows = [r for r in p.map(one, fs) if r]
    g = C.defaultdict(list)
    for r in rows:
        g[(r[0][:10], r[1])].append(r)
    for k, X in sorted(g.items()):
        wr = [r for r in X if r[2]]
        print(f"{k[0]:10s} {k[1]:14s} games {len(X):3d} with-recovery {len(wr):3d} "
              f"dmg-taken-after-recovery {sum(r[3] for r in X):6.0f} / total taken {sum(r[4] for r in X):6.0f}  "
              f"losses with recovery {sum(r[5] for r in wr)} (of {sum(r[5] for r in X)} losses)")
