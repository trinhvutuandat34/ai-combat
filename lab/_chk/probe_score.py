import json, collections, sys
rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
by = collections.defaultdict(dict)
for r in rows:
    if not r.get("failed"):
        by[r["cand"].split("/")[-1][:-5]][(r["opponent"], r["seed"])] = r
base = by[sys.argv[2]]
for c, g in by.items():
    W = sum(r["tag"] == "W" for r in g.values()); hp = sum(r["hp_me"] - r["hp_opp"] for r in g.values()) / len(g)
    cells = " ".join(f"c{k}:{sum(r['tag'] == 'W' for r in g.values() if r['seed'] % 4 == k)}/{sum(r['seed'] % 4 == k for r in g.values())}" for k in range(4))
    d = [g[k]["points"] - base[k]["points"] for k in g if k in base]
    flips = sum(g[k]["tag"] == "W" and base[k]["tag"] != "W" for k in g if k in base), sum(g[k]["tag"] != "W" and base[k]["tag"] == "W" for k in g if k in base)
    tw = sorted(r["time_s"] for r in g.values() if r["tag"] == "W")
    nodes = collections.Counter()
    for r in g.values():
        for n, v in (r.get("scan") or {}).get("node_dmg", {}).items(): nodes[n] += v[0]
    print(f"{c:12s} n {len(g)} W {W} HP {hp:+.1f} {cells} d {sum(d) / len(d):+.3f} flips +{flips[0]}/-{flips[1]} win med {tw[len(tw) // 2]:.0f}s")
