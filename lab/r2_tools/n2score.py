"""N2 safety net (lab/R4_PLAN.md 11-16 11:36): stack vs vbroad5 c23_dl2dn rows on n2_cells (600 non-c2 keys).
Rule: net wins lost <= 6, HP diff >= -1. FAIL -> amendment (c) 13:10. Writes changed keys with --cells OUT.
python n2.py [CAND_FILE] [CAND] [--cells OUT]"""
import json, collections, statistics as st, sys, random, hashlib
a = [x for x in sys.argv[1:] if not x.startswith("--")]
f = a[0] if a else "lab/results/n2.jsonl"; CAND = a[1] if len(a) > 1 else "c53_sk35rg12"
nm = lambda r: r["cand"].replace(chr(92), "/").split("/")[-1][:-5]
key = lambda r: (r["opponent"].replace(chr(92), "/"), r["seed"], r["side"])
B, C = {}, {}
for l in open("lab/results/vbroad5.jsonl", encoding="utf-8"):
    r = json.loads(l); B[key(r)] = r
for l in open(f, encoding="utf-8"):
    r = json.loads(l)
    if nm(r) == CAND: C[key(r)] = r
ks = [k for k in C if k in B]
hp = lambda r: r["hp_me"] - r["hp_opp"]
same = lambda x, y: x["tag"] == y["tag"] and abs(x["time_s"] - y["time_s"]) < 0.05 and abs(hp(x) - hp(y)) < 0.05
print(f"{CAND}: rows {len(C)} pairs {len(ks)}")


def row(lab, ks):
    n = len(ks)
    if not n: return
    w = lambda X: sum(X[k]["tag"] == "W" for k in ks); l = lambda X: sum(X[k]["tag"] == "L" for k in ks)
    up = sum(B[k]["tag"] != "W" and C[k]["tag"] == "W" for k in ks); dn = sum(B[k]["tag"] == "W" and C[k]["tag"] != "W" for k in ks)
    h = lambda X: st.mean(hp(X[k]) for k in ks)
    both = [k for k in ks if B[k]["tag"] == "W" == C[k]["tag"]]
    tm = lambda X: st.median(X[k]["time_s"] for k in both) if both else float("nan")
    print(f"{lab:12s} n {n:4d} W {w(B):4d}->{w(C):4d} L {l(B):3d}->{l(C):3d} flips +{up}/-{dn} net lost {dn-up:+3d} HP {h(B):+6.1f}->{h(C):+6.1f} ({h(C)-h(B):+.2f}) "
          f"identical {sum(same(B[k], C[k]) for k in ks)} win med t {tm(B):5.1f}->{tm(C):5.1f}")


row("ALL", ks)
for c in (0, 1, 2, 3): row(f" c{c}", [k for k in ks if k[1] % 4 == c])
for g in sorted({k[0].split("/")[-2] for k in ks}): row(" " + g, [k for k in ks if k[0].split("/")[-2] == g])
for sd in ("blue", "red"): row(" " + sd, [k for k in ks if k[2] == sd])
d = {k: hp(C[k]) - hp(B[k]) for k in ks}
by = collections.defaultdict(list)
for k in ks: by[k[0]].append(d[k])
rng = random.Random(1); opps = list(by); out = []
for _ in range(4000):
    out.append(st.mean([x for o in (rng.choice(opps) for _ in opps) for x in by[o]]))
out.sort(); print(f"HP diff {st.mean(d.values()):+.2f} boot95 over {len(opps)} opponents [{out[100]:+.2f}, {out[3899]:+.2f}]")
ch = sorted(k for k in ks if not same(B[k], C[k]))
print("changed", len(ch), "HP worse", sum(d[k] < -0.05 for k in ch), "better", sum(d[k] > 0.05 for k in ch), "sum", round(sum(d[k] for k in ch), 1))
for lab, lo, hi in (("<30", 0, 30), ("30-60", 30, 60), ("60-120", 60, 120), (">=120", 120, 1e9)):
    kk = [k for k in ch if lo <= B[k]["time_s"] < hi]; print(f"  base t {lab:7s} all {sum(lo <= B[k]['time_s'] < hi for k in ks):4d} changed {len(kk):3d} HP sum {sum(d[k] for k in kk):+8.1f}")
for k in sorted(ch, key=lambda k: d[k])[:8]:
    print(f"  worst {k[0].split('/')[-2]}/{k[0].split('/')[-1]:14s} {k[1]:>10d} c{k[1]%4} {k[2]:4s} {B[k]['tag']} {hp(B[k]):+6.1f} {B[k]['time_s']:6.1f}s -> {C[k]['tag']} {hp(C[k]):+6.1f} {C[k]['time_s']:6.1f}s")
if "--cells" in sys.argv:
    o = sys.argv[sys.argv.index("--cells") + 1]; txt = "".join(f"{k[0]} {k[1]} {k[2]} back_to_back\n" for k in ch)
    open(o, "w", newline="\n").write(txt); print("wrote", o, len(ch), hashlib.sha1(txt.encode()).hexdigest()[:12])
