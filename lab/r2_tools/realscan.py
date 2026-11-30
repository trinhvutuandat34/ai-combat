"""Scan folders of REAL replays (league stage-1, live stages, scrims; any scenario) -> one JSON row per file.

  python -I lab/r2_tools/realscan.py OUT.jsonl DIR [DIR ...] [--workers 6]

Row: file, dir, scenario, seed, blue / red call signs, ours (Blue / Red / None = game between two other teams, then
Blue is taken as "me"), role (perch: att / def; butterfly: blue / red; back_to_back: cell = seed % 4; neutral: side),
tag W / L / D / X, cond, t_end, hp [me, op] at the end, first hit (t, who), deck (our min altitude ft),
passes (league_scan.metrics), node_dmg, share.
Replays are for our own study only (rulebook 11) - never publish them or the parsed output.
"""
import argparse, json, os, re, sys
from multiprocessing import Pool

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import league_scan as ls  # noqa: E402

SCEN = re.compile(r"_(neutral_duel|perch_offense|butterfly|back_to_back)_s(\d+)_")


def calls(path):
    out = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for i, line in enumerate(f):
            if i > 400:
                break
            if "CallSign=" in line and "Color=" in line:
                col = re.search(r"Color=(\w+)", line).group(1)
                out.setdefault(col, re.search(r"CallSign=([^,\n]+)", line).group(1))
    return out


def one(path):
    m = SCEN.search(os.path.basename(path))
    if not m:
        return None
    scen, seed = m.group(1), int(m.group(2))
    cs = calls(path)
    ours = next((c for c, v in cs.items() if v == "BlackMamba"), None)
    try:
        d = ls.read(path, me_color=ours or "Blue")
    except LookupError:
        return None
    met = ls.metrics(d)
    who, cond = d["result"] if d["result"] else ("?", "?")
    col = d["my_color"] or "Blue"
    tag = ("X" if cond == "no_contact" else "D" if who.startswith("DRAW") else
           "W" if who.startswith(col.upper()) else "L" if who.startswith(("BLUE", "RED")) else "?")
    role = {"perch_offense": "att" if col == "Blue" else "def", "butterfly": col.lower(),
            "back_to_back": f"cell{seed % 4}", "neutral_duel": col.lower()}[scen]
    hits = [e for e in d["events"] if e["d"] > 0]
    first = (hits[0]["t"], hits[0]["victim"]) if hits else None
    zmin = min(s["z"] for s in d["me"]) if d["me"] else None
    zmin_op = min(s["z"] for s in d["op"]) if d["op"] else None
    me_hp = d["me"][-1]["hp"] if d["me"] else None
    op_hp = d["op"][-1]["hp"] if d["op"] else None
    return dict(file=os.path.basename(path), dir=os.path.basename(os.path.dirname(path)), scen=scen, seed=seed,
                blue=cs.get("Blue"), red=cs.get("Red"), ours=ours, opp=cs.get("Red" if col == "Blue" else "Blue"),
                role=role, tag=tag, cond=cond, t_end=met.get("t_end"), hp=[me_hp, op_hp], first=first,
                zmin=[round(zmin) if zmin is not None else None, round(zmin_op) if zmin_op is not None else None],
                dealt_t=[round(e["t"], 1) for e in hits if e["victim"] == "opp"][:1],
                taken_t=[round(e["t"], 1) for e in hits if e["victim"] == "me"][:1],
                passes=met.get("passes"), node_dmg=met.get("node_dmg"), share=met.get("share"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    files = []
    for dr in a.dirs:
        for root, _, fs in os.walk(dr):
            files += [os.path.join(root, f) for f in sorted(fs) if f.endswith(".acmi") and "(1)" not in f]
    with Pool(a.workers) as p, open(a.out, "w", encoding="utf-8") as fo:
        n = 0
        for r in p.imap_unordered(one, files, chunksize=4):
            if r:
                fo.write(json.dumps(r) + "\n")
                n += 1
    print(f"{n} rows / {len(files)} files -> {a.out}")


if __name__ == "__main__":
    main()
