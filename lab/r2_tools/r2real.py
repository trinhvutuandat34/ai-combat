"""Summarise real R2 league replays (perch_offense role swap): one JSON row per unique match id.
  python -I lab/r2_tools/r2real.py ACMI_DIR OUT.jsonl
Replays are for our own study only (rulebook 11) - never publish them or the parsed output.
"""
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acmi_parse as ap

NAME = re.compile(r"^(\d{8})_\d{6}_(.+)_vs_(.+)_perch_offense_s(\d+)_([0-9a-f]{8})(?: \(\d\))?\.acmi$")


def team(s):
    # file names are "<team>_<agent>"; ours is blackmamba_BlackMamba
    return s


def one(path):
    m = NAME.match(os.path.basename(path))
    day, att, dfn, seed, mid = m.groups()
    off = att.startswith("blackmamba_")
    opp = dfn if off else att
    if not off and not dfn.startswith("blackmamba_"):   # live game between two other teams: Blue = attacker
        off, opp = True, f"{att}>{dfn}"
    meta, fr = ap.load(path)
    res = meta.get("result", "?")
    last = fr[-1][1]
    hb, hr = last["Blue"].get("Health", 0), last["Red"].get("Health", 0)   # Blue = OUR jet in acmi_parse
    # winner colour from bookmark; our colour = Blue if we attack (attacker is Blue in perch_offense)
    ourcol = "BLUE" if off else "RED"
    if "WINS" in res:
        out = "W" if res.startswith(ourcol) else "L"
    else:
        out = "D"
    h = ap.hits(fr)
    occ = collections.Counter()
    for (t0, _), (t1, st) in zip(fr, fr[1:]):
        occ[st["Blue"].get("node", "?")] += t1 - t0
    node_at = lambda tt: next((st["Blue"].get("node", "?") for t, st in fr if t >= tt), "?")
    taken = [(round(t0, 1), round(d, 1), round(am, 1), node_at(t0)) for v, t0, t1, d, amn, am in h if v == "Blue"]
    dealt = [(round(t0, 1), round(d, 1), round(am, 1)) for v, t0, t1, d, amn, am in h if v == "Red"]
    early = [st for t, st in fr if t <= 20]
    return dict(file=os.path.basename(path), mid=mid, live=day == "20261013", role="off" if off else "def",
                opp=opp, seed=int(seed), res=res, out=out, end=round(fr[-1][0], 2), hp=round(hb, 1),
                ohp=round(hr, 1), taken=taken, dealt=dealt,
                minalt=round(min(st["Blue"].get("alt", 1e9) for _, st in fr)),
                ominalt=round(min(st["Red"].get("alt", 1e9) for _, st in fr)),
                okt20=round(max(ap.kt(st["Red"]) for st in early)) if early else None,
                oab20=round(sum(1 for st in early if st["Red"].get("AB") == 1.0) / max(1, len(early)), 2),
                last_node=fr[-1][1]["Blue"].get("node", "?"),
                nodes=[(n, round(s)) for n, s in occ.most_common(6)])


def main():
    d, outp = sys.argv[1], sys.argv[2]
    seen, rows = set(), []
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".acmi"):
            continue
        r = one(os.path.join(d, fn))
        if r["mid"] in seen:
            continue
        seen.add(r["mid"])
        rows.append(r)
    with open(outp, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(len(rows), "matches")


if __name__ == "__main__":
    main()
