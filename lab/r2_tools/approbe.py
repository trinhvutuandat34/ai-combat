"""First head-on gun window of several agents vs one opponent / seed, side by side (our jet blue; --red: our jet red).
  python lab/r2_tools/approbe.py OPP.yaml SEED SCENARIO AGENT.yaml [AGENT.yaml ...] [--every 0.2] [--red] [--t0 S]"""
import os, sys
sys.path[:0] = ["lab/r2_tools"]
import hoprobe
a = sys.argv[1:]
every = float(a[a.index("--every") + 1]) if "--every" in a else 0.2
t0 = float(a[a.index("--t0") + 1]) if "--t0" in a else 0.0
red = "--red" in a
a = [x for i, x in enumerate(a) if x not in ("--every", "--t0", "--red") and (i == 0 or a[i - 1] not in ("--every", "--t0"))]
opp, seed, scen, agents = a[0], int(a[1]), a[2], a[3:]
f = lambda d, k: float(d.get(k, 0) or 0)
for ag in agents:
    res, rows = hoprobe.run(opp, ag, seed, scen) if red else hoprobe.run(ag, opp, seed, scen)
    if red:
        rows = [(t, {"100": s["200"], "200": s["100"]}) for t, s in rows]
    on, w, nxt, out = False, [], 0, []
    for t, s in rows:
        b, r = s["100"], s["200"]
        d = f(b, "Distance")
        if not on and t >= t0 and d < 3000 and f(b, "ClosureRate") > 0 and f(b, "HCA") > 150:
            on = True
        if on and (d < 500 or f(b, "ClosureRate") < 0 or len(w) > 120):
            break
        if on:
            w.append((t, b, r))
            if t >= nxt - 1e-9:
                nxt = t + every
                g = b.get("L2", "").split("gmode=")[-1].split()[0][:6]
                out.append(f"{f(b,'ATA'):4.1f}/{f(r,'ATA'):4.1f} R{f(b,'RollOff'):+4.0f} G{f(b,'Gtarget'):3.1f}>{f(b,'Nz'):3.1f} {b.get('L1','')[5:12]}:{g}")
    if not w:
        print(f"{os.path.basename(ag):14s} no head-on window | {res.condition} {res.winner}"); continue
    A = [f(b, "ATA") for _, b, _ in w]; F = [f(r, "ATA") for _, _, r in w]
    dealt = f(w[0][2], "Health") - f(w[-1][2], "Health"); taken = f(w[0][1], "Health") - f(w[-1][1], "Health")
    print(f"{os.path.basename(ag):14s} t {w[0][0]:5.1f} min {min(A):4.1f} mean {sum(A)/len(A):4.1f} <2 {sum(x<2 for x in A)*0.05:4.2f}s | foe min {min(F):4.1f} <2 {sum(x<2 for x in F)*0.05:4.2f}s | dealt {dealt:5.1f} taken {taken:5.1f} | {res.condition} {res.winner} {res.time_s:5.1f}s")
    print("    " + " | ".join(out[:14]))
