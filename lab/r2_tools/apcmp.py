"""Paired first-head-on-pass comparison of pgeo.py files (user "Probe the 4 deg plateau", 11-18).
  python lab/r2_tools/apcmp.py BASE.jsonl CAND.jsonl [CAND.jsonl ...]
Per game (opp, seed, side, scenario): the first gun-window entry with a head-on band (HCA > 150, closure > 600 fps).
Prints means over games where both have one: entry ATA, window min / mean ATA, < 2 deg dwell, dealt, taken, net
(dealt - taken), and a bootstrap 95 % CI of the net difference over opponents."""
import collections
import json
import os
import random
import statistics as st
import sys


def first_ho(path):
    out = {}
    for l in open(path, encoding="utf-8"):
        r = json.loads(l)
        p = next((p for p in r["passes"] if p["band"] and p["hogate"]), None)
        if p:
            out[(r["opp"], r["seed"], r["side"], r["scen"])] = p
    return out


def boot(pairs, n=4000):
    by = collections.defaultdict(list)
    for k, d in pairs:
        by[k[0]].append(d)
    us, rng = list(by), random.Random(1)
    xs = sorted(st.mean([x for u in (rng.choice(us) for _ in us) for x in by[u]]) for _ in range(n))
    return xs[int(0.025 * n)], xs[int(0.975 * n)]


B = first_ho(sys.argv[1])
F = ("e_ata", "w_min", "w_mean", "w_lt2", "dealt", "taken")
print(f"{'agent':12s} {'n':>4s} {'same':>4s} " + " ".join(f"{k:>7s}" for k in F) + "   net   dnet [CI]")
for path in sys.argv[1:]:
    C = first_ho(path)
    ks = sorted(set(B) & set(C))
    same = sum(abs(B[k]["e_ata"] - C[k]["e_ata"]) < 1e-6 and B[k]["dealt"] == C[k]["dealt"] for k in ks)
    m = {f: st.mean(C[k][f] for k in ks) for f in F}
    net = st.mean(C[k]["dealt"] - C[k]["taken"] for k in ks)
    d = [(k, (C[k]["dealt"] - C[k]["taken"]) - (B[k]["dealt"] - B[k]["taken"])) for k in ks]
    lo, hi = boot(d) if path != sys.argv[1] else (0, 0)
    name = os.path.basename(path).replace(".jsonl", "").replace("ap_", "", 1)
    print(f"{name:12s} {len(ks):4d} {same:4d} " + " ".join(f"{m[f]:7.2f}" for f in F)
          + f" {net:6.1f} {st.mean(x for _, x in d):+6.1f} [{lo:+.1f},{hi:+.1f}]")
