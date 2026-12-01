"""Post-merge vertical choice after the first damaging pass vs the outcome of the next pass (real replays).

  python -I lab/r2_tools/realp2.py DIR [DIR ...] [--scen butterfly] [--callsign BlackMamba]

Per game with >= 2 gun passes: P1 = first pass with damage; at P1 minimum + 2 / + 5 s our and the foe's climb
(dz ft) and speed; P2 = next pass (entry ATA, damage). Groups by our post-merge direction (UP dz5 > +1,000 ft,
DOWN < -1,000, LEVEL) and the foe's. Replays are for our own study only (rulebook 11).
"""
import argparse, collections as C, os, re, sys
from multiprocessing import Pool

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import league_scan as ls  # noqa: E402

SCEN = re.compile(r"_(neutral_duel|perch_offense|butterfly|back_to_back)_s(\d+)_")


def at(d, t):
    T = d["t"]
    i = min(range(len(T)), key=lambda k: abs(T[k] - t))
    return d["me"][i], d["op"][i]


def one(args):
    path, cs = args
    try:
        d = ls.read(path, me_callsign=cs)
    except LookupError:
        return None
    met = ls.metrics(d)
    ps = [p for p in met["passes"] if sum(p["dmg"]) > 0]
    if len(ps) < 2:
        return None
    p1, p2 = ps[0], ps[1]
    m0, o0 = at(d, p1["t_min"])
    m5, o5 = at(d, p1["t_min"] + 5.0)
    cls = lambda dz: "UP" if dz > 1000 else "DOWN" if dz < -1000 else "LEVEL"
    hp_m, hp_o = at(d, p2["t_in"] - 0.5)
    return dict(f=os.path.basename(path), me=cls(m5["z"] - m0["z"]), op=cls(o5["z"] - o0["z"]),
                dz=[round(m5["z"] - m0["z"]), round(o5["z"] - o0["z"])], kt5=[round(m5["kcas"]), round(o5["kcas"])],
                p1=p1["dmg"], p2=p2["dmg"], p2ata=p2["ata_in"], gap=round(p2["t_in"] - p1["t_min"], 1),
                hp_before=[round(hp_m["hp"]), round(hp_o["hp"])])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--scen", default="butterfly")
    ap.add_argument("--callsign", default="BlackMamba")
    a = ap.parse_args()
    files = []
    for dr in a.dirs:
        for f in sorted(os.listdir(dr)):
            m = SCEN.search(f)
            if m and m.group(1) == a.scen and "blackmamba" in f.lower() and "(1)" not in f:
                files.append((os.path.join(dr, f), a.callsign))
    with Pool(7) as p:
        rows = [r for r in p.map(one, files) if r]
    print(f"{len(rows)} games with >= 2 gun passes / {len(files)}")
    g = C.defaultdict(list)
    for r in rows:
        g[(r["me"], r["op"])].append(r)
    for k in sorted(g, key=lambda k: -len(g[k])):
        X = g[k]
        won = sum(r["p2"][1] > r["p2"][0] for r in X)
        lost = sum(r["p2"][0] > r["p2"][1] for r in X)
        net = sum(r["p2"][1] - r["p2"][0] for r in X) / len(X)
        ea = sum(r["p2ata"][0] for r in X) / len(X), sum(r["p2ata"][1] for r in X) / len(X)
        kt = sum(r["kt5"][0] for r in X) / len(X), sum(r["kt5"][1] for r in X) / len(X)
        print(f"  me {k[0]:5s} foe {k[1]:5s} n={len(X):3d}  P2 won {won:3d} lost {lost:3d}  net/g {net:+6.1f}"
              f"  P2 entry ATA {ea[0]:5.1f} vs {ea[1]:5.1f}  kt@+5s {kt[0]:.0f} vs {kt[1]:.0f}"
              f"  gap {sum(r['gap'] for r in X) / len(X):.1f}s")


if __name__ == "__main__":
    main()
