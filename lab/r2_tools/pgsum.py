"""Aggregate pgeo.py output: python pgsum.py FILE.jsonl [--first]"""
import collections
import json
import statistics as st
import sys

a = sys.argv[1:]
rows = [json.loads(l) for l in open(a[0], encoding="utf-8")]
first_only = "--first" in a


def role(r):
    if r["scen"] == "perch_offense":
        return "perch_off" if r["side"] == "blue" else "perch_def"
    return f'{r["scen"][:7]}_{r["side"]}' if r["scen"] == "butterfly" else r["scen"][:7]


def bucket(x):
    for lim, lab in ((2, "<=2"), (3.5, "2-3.5"), (6, "3.5-6"), (10, "6-10"), (20, "10-20")):
        if x <= lim:
            return lab
    return ">20"


B = ("<=2", "2-3.5", "3.5-6", "6-10", "10-20", ">20")
med = lambda xs: f"{st.median(xs):5.1f}" if xs else "   - "
G = collections.defaultdict(list)
for r in rows:
    ps = [p for p in r["passes"] if p["band"]]
    for k, p in enumerate(ps[:1] if first_only else ps):
        G[role(r)].append((r, k, p))
        G["ALL"].append((r, k, p))

print(f"{'role':14s} {'pass':>5s} {'HO%':>4s} | HO passes: band-min our ATA buckets {' '.join(f'{b:>5s}' for b in B)} | "
      f"gate  pull%  ATA@pull  ATA@3k us/foe   dealt taken")
for g, L in sorted(G.items()):
    ho = [p for _, _, p in L if p["hogate"]]
    c = collections.Counter(bucket(p["b_ata"]) for p in ho)
    pl = [p for p in ho if p["pull"]]
    print(f"{g:14s} {len(L):5d} {100 * len(ho) / max(len(L), 1):4.0f} | {' ' * 37}{' '.join(f'{c[b]:5d}' for b in B)} | "
          f"{sum(p['gate'] for p in ho):4d}  {100 * len(pl) / max(len(ho), 1):4.0f}   {med([p['p_ata'] for p in pl])}   "
          f"{med([p['e_ata'] for p in ho])} / {med([p['e_foe'] for p in ho])}   "
          f"{st.mean([p['dealt'] for p in ho]) if ho else 0:5.1f} {st.mean([p['taken'] for p in ho]) if ho else 0:5.1f}")
print()
# pull effect on head-on passes: ATA before pull vs at 3k entry
print("pull effect (HO passes with initial pull): ATA at pull start bucket -> median ATA at 3k entry, n, dealt / taken")
for g in sorted(G):
    ho = [p for _, _, p in G[g] if p["hogate"] and p["pull"]]
    s = []
    for b in B:
        x = [p for p in ho if bucket(p["p_ata"]) == b]
        if x:
            s.append(f"{b}:{st.median(p['e_ata'] for p in x):4.1f}(n{len(x)})")
    print(f"  {g:14s} " + "  ".join(s))
print()
print("non-pull HO passes: band-min ATA bucket -> median ATA at 3k entry (n)")
for g in sorted(G):
    ho = [p for _, _, p in G[g] if p["hogate"] and not p["pull"]]
    s = []
    for b in B:
        x = [p for p in ho if bucket(p["b_ata"]) == b]
        if x:
            s.append(f"{b}:{st.median(p['e_ata'] for p in x):4.1f}(n{len(x)})")
    print(f"  {g:14s} " + "  ".join(s))
print()
print("band nodes on HO passes (count of passes whose 4.8-4.52 kft band includes the node)")
for g in sorted(G):
    c = collections.Counter(n for _, _, p in G[g] if p["hogate"] for n in p["b_nodes"])
    print(f"  {g:14s} " + ", ".join(f"{n} {v}" for n, v in c.most_common(6)))
print()
print("all passes: HCA at band (max) buckets")
for g in sorted(G):
    c = collections.Counter(min(int(p["b_hca"] // 30) * 30, 150) for _, _, p in G[g])
    print(f"  {g:14s} " + "  ".join(f"{k}-{k + 30}:{c[k]}" for k in range(0, 180, 30)))
