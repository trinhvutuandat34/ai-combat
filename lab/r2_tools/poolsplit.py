"""Paired candidate-vs-base deltas split by opponent pool (directory of the opponent YAML) and by side.
  python lab/r2_tools/poolsplit.py FILE.jsonl --base c57_nostab   (PYTHONPATH="lab;lab/r2_tools")"""
import collections, statistics as st, sys
import freshrows
a = sys.argv[1:]
BASE = a[a.index("--base") + 1]
nm = lambda r: r["cand"].replace(chr(92), "/").split("/")[-1][:-5]
key = lambda r: (r["opponent"].replace(chr(92), "/"), r["seed"], r["side"], r.get("scenario"))
rows, _, _ = freshrows.load([x for x in a if x.endswith(".jsonl")])
D = collections.defaultdict(dict)
for r in rows:
    D[nm(r)][key(r)] = r
B = D.pop(BASE)
for c, X in D.items():
    ks = [k for k in X if k in B]
    print(c, len(ks))
    for lab, f in (("pool", lambda k: k[0].split("/")[-2]), ("side", lambda k: k[2])):
        g = collections.defaultdict(list)
        for k in ks:
            g[f(k)].append(k)
        for gk, kk in sorted(g.items()):
            dp = st.mean(X[k]["points"] - B[k]["points"] for k in kk)
            dh = st.mean((X[k]["hp_me"] - X[k]["hp_opp"]) - (B[k]["hp_me"] - B[k]["hp_opp"]) for k in kk)
            fp = sum(X[k]["tag"] == "W" and B[k]["tag"] != "W" for k in kk)
            fm = sum(B[k]["tag"] == "W" and X[k]["tag"] != "W" for k in kk)
            print(f"   {lab} {gk:10s} n={len(kk):4d} dpts {dp:+.3f} dHP {dh:+6.1f} flips +{fp}/-{fm}")
