import json, sys, collections
path = sys.argv[1]; cands = sys.argv[2:]
rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
for c in cands:
    rs = [r for r in rows if r["cand"].endswith(c) and r.get("tag")]
    print(f"== {c}: {len(rs)} games")
    for r in sorted(rs, key=lambda r: (r["opponent"], r["seed"])):
        if r["tag"] != "W":
            print(f"  {r['tag']} {r['opponent'].split('/')[-1][:40]:40s} s{r['seed']:<11} {r['side']:4s} {r['condition']:12s} t={r['time_s']:5.1f} HP {r['hp_me']:5.1f}:{r['hp_opp']:5.1f}")
    ts = sorted(r["time_s"] for r in rs if r["tag"] == "W")
    if ts: print(f"  wins {len(ts)} median t {ts[len(ts)//2]:.1f}  mean {sum(ts)/len(ts):.1f}")
