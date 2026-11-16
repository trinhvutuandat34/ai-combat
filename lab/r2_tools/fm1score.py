"""Finals measurement M1 read-out (lab/FINALS_PLAN.md 11-16): candidate vs ApexV23 per scenario / role, paired.
  python lab/r2_tools/fm1score.py lab/results/fm1_neutral.jsonl [lab/results/fm1_bfly.jsonl ...] [--cand NAME] [--base NAME] [--opps LIST]
Per group: W-D-L, points / game, HP diff, kills, undecided (timeout), no-damage games, damage dealt / taken in passes
that start before 60 s (timed WEZ: only < 10 deg counts then), median win time; paired diff with a bootstrap 95 % CI
over opponents. FLAG = the CI of the points diff or of the HP diff lies entirely below 0.
Rows: current artifacts only (freshrows: candidate / opponent / environment hashes as on disk now). A flag or verdict
is printed only for a COMPLETE file: base and cand both cover every opponent of --opps (default vbroad7) x seed of
lab/_chk/<results stem>.txt (the M1 seed files), and the same games; otherwise the file is reported PARTIAL."""
import collections
import os
import random
import statistics as st
import sys

import freshrows
from rulev2 import cover_error, opps as read_set

args = sys.argv[1:]
opt = lambda k, d: args[args.index(k) + 1] if k in args else d
CAND, BASE = opt("--cand", "c54_sk35rgh"), opt("--base", "SUBMIT_apex_v23")
OPPS = opt("--opps", "lab/archetypes/vbroad7.txt")
files = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] not in ("--cand", "--base", "--opps"))]
nm = lambda r: r["cand"].replace(chr(92), "/").split("/")[-1][:-5]
key = lambda r: (r["opponent"].replace(chr(92), "/"), r["seed"], r["side"])
hp = lambda r: r["hp_me"] - r["hp_opp"]
m = lambda x: st.mean(x) if x else float("nan")


def early(r, i):  # damage in passes starting before 60 s: i = 0 taken, 1 dealt
    return sum(p["dmg"][i] for p in ((r.get("scan") or {}).get("passes") or []) if p["t_in"] < 60)


def boot(ks, f, n=4000):
    by = collections.defaultdict(list)
    for k in ks:
        by[k[0]].append(f(k))
    opps, rng = list(by), random.Random(1)
    out = sorted(m([x for o in (rng.choice(opps) for _ in opps) for x in by[o]]) for _ in range(n))
    return out[int(0.025 * n)], out[int(0.975 * n)]


def one(lab, X, ks):
    n = len(ks)
    c = collections.Counter(X[k]["tag"] for k in ks)
    win = [X[k]["time_s"] for k in ks if X[k]["tag"] == "W"]
    return (f"{lab:16s} n {n:4d} {c['W']:3d}-{c['D']:2d}-{c['L']:3d} pts/g {m([X[k]['points'] for k in ks]):.3f} HP {m([hp(X[k]) for k in ks]):+6.1f} "
            f"kills {sum(X[k]['kill'] and X[k]['tag'] == 'W' for k in ks):3d} timeout {sum(X[k]['condition'] == 'timeout' for k in ks):3d} "
            f"no-dmg {sum(X[k]['hp_me'] > 99.95 and X[k]['hp_opp'] > 99.95 for k in ks):3d} deck-L {sum(X[k]['condition'] == 'hard_deck' and X[k]['tag'] == 'L' for k in ks):2d} "
            f"<60s dealt {m([early(X[k], 1) for k in ks]):5.1f} taken {m([early(X[k], 0) for k in ks]):5.1f} win med t {st.median(win) if win else float('nan'):5.1f}")


def group(lab, B, C, ks, complete=True):
    if not ks:
        return
    print(one(lab + " " + BASE[-3:], B, ks))
    print(one(lab + " cand", C, ks))
    dp = lambda k: C[k]["points"] - B[k]["points"]
    dh = lambda k: hp(C[k]) - hp(B[k])
    cp, ch = boot(ks, dp), boot(ks, dh)
    up = sum(B[k]["tag"] != "W" and C[k]["tag"] == "W" for k in ks)
    dn = sum(B[k]["tag"] == "W" and C[k]["tag"] != "W" for k in ks)
    flag = "  <-- FLAG regression" if cp[1] < 0 or ch[1] < 0 else ("  (cand better)" if cp[0] > 0 or ch[0] > 0 else "")
    if not complete:
        flag = "  (PARTIAL - no flag)"
    print(f"{'':16s} paired cand - base: pts {m([dp(k) for k in ks]):+.3f} [{cp[0]:+.3f}, {cp[1]:+.3f}]  HP {m([dh(k) for k in ks]):+.2f} [{ch[0]:+.2f}, {ch[1]:+.2f}]  "
          f"win flips +{up}/-{dn}{flag}")


opp_set = {o.replace(chr(92), "/") for o in read_set(OPPS)}
for f in files:
    D = collections.defaultdict(dict)
    rows, stale, legacy = freshrows.load([f])
    for r in rows:
        D[nm(r)][key(r)] = r
    B, C = D[BASE], D[CAND]
    ks = [k for k in C if k in B]
    seed_file = os.path.join("lab", "_chk", os.path.splitext(os.path.basename(f))[0] + ".txt")
    err = (cover_error(B, C, opp_set, {int(s) for s in read_set(seed_file)}, f) if os.path.exists(seed_file)
           else f"{f}: no seed file {seed_file}")
    print(f"\n===== {f}: pairs {len(ks)} (cand rows {len(C)}, base rows {len(B)}; stale rows dropped {stale}, "
          f"legacy {legacy}), cand hash {sorted({r['cand_hash'] for r in C.values()})}\n      "
          + ("COMPLETE" if err is None else "PARTIAL: " + err))
    group("all", B, C, ks, err is None)
    for sd in ("blue", "red"):
        group(f"side {sd}", B, C, [k for k in ks if k[2] == sd], err is None)
    for g in sorted({k[0].split("/")[-2] for k in ks}):
        group(g, B, C, [k for k in ks if k[0].split("/")[-2] == g], err is None)
