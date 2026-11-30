"""Pass-geometry scan of lab games (user "Diagnose pass geometry", 11-18).
For every gun-window entry (range crosses 3,000 ft closing) of OUR jet: the approach band 4,800-4,520 ft (where c57's
ho_skip gate looks: HCA > 150, closure > 600 fps, our ATA <= 3.5), the doctrine initial-pull start, ATA us / foe at
the 3,000 ft entry, min ATA / dwell in the window, damage dealt / taken.
  python pgeo.py AGENT OUT.jsonl SCEN:SEED [SCEN:SEED ...] [--opps lab/_chk/pd_opps.txt] [--dur 150] [--workers 8]
                 [--side blue|red]  (default both)
Run from the repo root with PYTHONPATH="lab;lab/r2_tools"."""
import concurrent.futures as cf
import contextlib
import io
import json
import os
import re
import sys
import tempfile

KT_FPS = 1.68781


def job(a):
    agent, opp, seed, side, scen, dur = a
    sys.path[:0] = [os.getcwd(), "lab", "lab/r2_tools"]
    import aircombat.engine.match as M
    from aircombat.engine.factory import load_policy, make_pilot
    from aircombat.engine.scenarios import initial_conditions, wez_profile
    import acmi_parse as ap
    M.auto_debrief = lambda *x, **k: None
    ic = initial_conditions(scen, seed=seed)
    blue, red = (agent, opp) if side == "blue" else (opp, agent)
    mk = lambda c, p, s: make_pilot(c, s, *load_policy(p))
    acmi = os.path.join(tempfile.gettempdir(), f"pgeo_{os.getpid()}_{seed}_{side}.acmi")
    devnull = os.open(os.devnull, os.O_WRONLY); saved = os.dup(1); os.dup2(devnull, 1)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            res = M.Match(mk("Blue", blue, ic["blue"]), mk("Red", red, ic["red"]), duration_s=dur, acmi_path=acmi,
                          progress=False, wall_limit_s=1e6, log_hz=20.0, wez=wez_profile(scen)).run()
    finally:
        os.dup2(saved, 1); os.close(saved); os.close(devnull)
    mine = "Blue" if side == "blue" else "Red"
    ap.own_color = lambda p, c="": mine
    _, fr = ap.load(acmi)
    os.remove(acmi)
    return dict(opp=opp, seed=seed, side=side, scen=scen, cond=res.condition, winner=res.winner,
                passes=passes(fr))


def g(s, k, d=0.0):
    v = s.get(k, d)
    return v if isinstance(v, float) else d


def gm(s):
    m = re.search(r"gmode=(\w+)", s.get("L2", "") or "")
    return m.group(1) if m else None


def passes(fr):
    out, last_exit = [], -1
    D = [g(st["Blue"], "Distance", 9e9) for _, st in fr]
    for e in range(1, len(fr)):
        if not (D[e - 1] >= 3000 > D[e]) or g(fr[e][1]["Blue"], "ClosureRate") <= 0 or e <= last_exit:
            continue
        # approach band: last downward crossing of 4,800 ft before e (after the previous window)
        i4 = next((i for i in range(e, max(last_exit, 0), -1) if D[i - 1] >= 4800 > D[i]), None)
        band = []
        if i4 is not None:
            i45 = next((i for i in range(i4, e + 1) if D[i] < 4520), e)
            band = [fr[i][1] for i in range(i4, i45 + 1)]
        pull = next((i for i in range(i4 if i4 is not None else max(e - 100, 1), e + 1)
                     if gm(fr[i][1]["Blue"]) == "initial_pull" and gm(fr[i - 1][1]["Blue"]) != "initial_pull"), None)
        # window: from entry until range < 500, opening, or 6 s
        t0 = fr[e][0]; w = []
        for i in range(e, len(fr)):
            s = fr[i][1]
            if D[i] < 500 or g(s["Blue"], "ClosureRate") < 0 or fr[i][0] - t0 > 6:
                break
            w.append(s)
        last_exit = e + len(w)
        b0, eb, er = (band[0] if band else fr[e][1]), fr[e][1]["Blue"], fr[e][1]["Red"]
        dt = 0.05
        hb = [g(s["Blue"], "Health", 100) for s in w] or [0]
        hr = [g(s["Red"], "Health", 100) for s in w] or [0]
        out.append(dict(
            t=round(t0, 2),
            band=bool(band),
            b_ata=round(min(g(s["Blue"], "ATA", 99) for s in band), 2) if band else None,
            b_ata0=round(g(b0["Blue"], "ATA", 99), 2),
            b_foe=round(g(b0["Red"], "ATA", 99), 2),
            b_hca=round(max(g(s["Blue"], "HCA") for s in band), 1) if band else None,
            b_hca0=round(g(b0["Blue"], "HCA"), 1),
            b_cl=round(min(g(s["Blue"], "ClosureRate") for s in band) * KT_FPS) if band else None,
            b_nodes=sorted({s["Blue"].get("node", "?") for s in band}),
            gate=any(g(s["Blue"], "HCA") > 150 and g(s["Blue"], "ClosureRate") * KT_FPS > 600
                     and g(s["Blue"], "ATA", 99) <= 3.5 for s in band),
            hogate=any(g(s["Blue"], "HCA") > 150 and g(s["Blue"], "ClosureRate") * KT_FPS > 600 for s in band),
            pull=pull is not None,
            p_rng=round(g(fr[pull][1]["Blue"], "Distance")) if pull else None,
            p_ata=round(g(fr[pull - 1][1]["Blue"], "ATA", 99), 2) if pull else None,
            p_node=fr[pull][1]["Blue"].get("node") if pull else None,
            e_ata=round(g(eb, "ATA", 99), 2), e_foe=round(g(er, "ATA", 99), 2), e_hca=round(g(eb, "HCA"), 1),
            e_node=eb.get("node"),
            w_min=round(min((g(s["Blue"], "ATA", 99) for s in w), default=99), 2),
            w_mean=round(sum(g(s["Blue"], "ATA", 99) for s in w) / len(w), 2) if w else None,
            w_fmean=round(sum(g(s["Red"], "ATA", 99) for s in w) / len(w), 2) if w else None,
            w_fmin=round(min((g(s["Red"], "ATA", 99) for s in w), default=99), 2),
            w_lt2=round(sum(g(s["Blue"], "ATA", 99) < 2 for s in w) * dt, 2),
            w_flt2=round(sum(g(s["Red"], "ATA", 99) < 2 for s in w) * dt, 2),
            hp_me=round(hb[0], 1), hp_foe=round(hr[0], 1),
            dealt=round(hr[0] - hr[-1], 1), taken=round(hb[0] - hb[-1], 1)))
    return out


def main():
    a = sys.argv[1:]
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    agent, out = a[0], a[1]
    cells = [x.split(":") for x in a[2:] if re.fullmatch(r"[a-z_]+:[0-9]+", x)]
    opps = [l.split("#")[0].strip() for l in open(opt("--opps", "lab/_chk/pd_opps.txt"), encoding="utf-8")]
    opps = [o for o in opps if o]
    dur, wk = float(opt("--dur", 150)), int(opt("--workers", 8))
    sides = (opt("--side", None),) if "--side" in a else ("blue", "red")
    jobs = [(agent, o, int(sd), side, sc, dur) for sc, sd in cells for o in opps for side in sides]
    done = set()
    if os.path.exists(out):
        for l in open(out, encoding="utf-8"):
            r = json.loads(l); done.add((r["opp"], r["seed"], r["side"], r["scen"]))
    jobs = [j for j in jobs if (j[1], j[2], j[3], j[4]) not in done]
    print(len(jobs), "jobs", flush=True)
    with cf.ProcessPoolExecutor(wk) as ex, open(out, "a", encoding="utf-8") as f:
        for n, fu in enumerate(cf.as_completed([ex.submit(job, j) for j in jobs]), 1):
            try:
                f.write(json.dumps(fu.result()) + "\n"); f.flush()
            except Exception as exc:
                print("ERR", exc, flush=True)
            if n % 20 == 0:
                print(n, flush=True)


if __name__ == "__main__":
    main()
