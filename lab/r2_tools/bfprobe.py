"""Lab version of realp2.py: play AGENT vs opponents x seeds x sides, then classify the post-merge vertical choice
after the first gun pass (UP / LEVEL / DOWN for us and the foe) against the next pass and the game result.

  python bfprobe.py AGENT OUT.jsonl --opps FILE --seeds FILE [--scen butterfly] [--sides blue,red] [--workers 8]
Run from the repo root with PYTHONPATH="lab;lab/r2_tools". Summary: python bfprobe.py --report OUT.jsonl [...]
"""
import argparse, collections as C, concurrent.futures as cf, contextlib, io, json, os, sys, tempfile


def job(a):
    agent, opp, seed, side, scen = a
    sys.path[:0] = [os.getcwd(), "lab", "lab/r2_tools"]
    import aircombat.engine.match as M
    from aircombat.engine.factory import load_policy, make_pilot
    from aircombat.engine.scenarios import initial_conditions, wez_profile
    import league_scan as ls
    M.auto_debrief = lambda *x, **k: None
    ic = initial_conditions(scen, seed=seed)
    blue, red = (agent, opp) if side == "blue" else (opp, agent)
    mk = lambda c, p, s: make_pilot(c, s, *load_policy(p))
    acmi = os.path.join(tempfile.gettempdir(), f"bfp_{os.getpid()}_{seed}_{side}.acmi")
    devnull = os.open(os.devnull, os.O_WRONLY); saved = os.dup(1); os.dup2(devnull, 1)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            res = M.Match(mk("Blue", blue, ic["blue"]), mk("Red", red, ic["red"]), duration_s=300.0, acmi_path=acmi,
                          progress=False, wall_limit_s=1e6, log_hz=20.0, wez=wez_profile(scen)).run()
    finally:
        os.dup2(saved, 1); os.close(saved); os.close(devnull)
    d = ls.read(acmi, me_color="Blue" if side == "blue" else "Red")
    os.remove(acmi)
    met = ls.metrics(d)
    ps = [p for p in met["passes"] if sum(p["dmg"]) > 0]
    out = dict(agent=os.path.basename(agent), opp=opp, seed=seed, side=side, scen=scen, cond=res.condition,
               win=res.winner == side, hp=[round(res.hp_blue if side == "blue" else res.hp_red, 1),
                                           round(res.hp_red if side == "blue" else res.hp_blue, 1)],
               t=round(res.time_s, 1), npass=len(ps))
    if len(ps) >= 2:
        T = d["t"]
        at = lambda t: min(range(len(T)), key=lambda k: abs(T[k] - t))
        i0, i5 = at(ps[0]["t_min"]), at(ps[0]["t_min"] + 5.0)
        dz = [d["me"][i5]["z"] - d["me"][i0]["z"], d["op"][i5]["z"] - d["op"][i0]["z"]]
        cls = lambda x: "UP" if x > 1000 else "DOWN" if x < -1000 else "LEVEL"
        out.update(me=cls(dz[0]), op=cls(dz[1]), dz=[round(x) for x in dz], p1=ps[0]["dmg"], p2=ps[1]["dmg"],
                   p2ata=ps[1]["ata_in"], kt5=[round(d["me"][i5]["kcas"]), round(d["op"][i5]["kcas"])])
    return out


def lines(p):
    return [l.split("#")[0].strip() for l in open(p, encoding="utf-8") if l.split("#")[0].strip()]


def report(paths):
    R = [json.loads(l) for p in paths for l in open(p, encoding="utf-8")]
    for ag in sorted({r["agent"] for r in R}):
        X = [r for r in R if r["agent"] == ag]
        w = sum(r["win"] for r in X)
        hpd = sum(r["hp"][0] - r["hp"][1] for r in X) / len(X)
        print(f"{ag}: n={len(X)} W {w} ({100 * w / len(X):.1f}%) HPd {hpd:+.1f}")
        g = C.defaultdict(list)
        for r in X:
            if "me" in r:
                g[(r["me"], r["op"])].append(r)
        for k in sorted(g, key=lambda k: -len(g[k])):
            Y = g[k]
            won = sum(r["p2"][1] > r["p2"][0] for r in Y); lost = sum(r["p2"][0] > r["p2"][1] for r in Y)
            print(f"   me {k[0]:5s} foe {k[1]:5s} n={len(Y):4d} P2 {won:3d}-{lost:3d} net {sum(r['p2'][1] - r['p2'][0] for r in Y) / len(Y):+6.1f}"
                  f"  games W {sum(r['win'] for r in Y)}/{len(Y)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("agent", nargs="?")
    ap.add_argument("out", nargs="*")
    ap.add_argument("--opps"); ap.add_argument("--seeds"); ap.add_argument("--scen", default="butterfly")
    ap.add_argument("--sides", default="blue,red"); ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args()
    if a.report:
        return report(([a.agent] if a.agent else []) + a.out)
    jobs = [(a.agent, o, int(s), sd, a.scen) for o in lines(a.opps) for s in lines(a.seeds) for sd in a.sides.split(",")]
    with cf.ProcessPoolExecutor(a.workers) as ex, open(a.out[0], "w", encoding="utf-8") as fo:
        for f in cf.as_completed([ex.submit(job, j) for j in jobs]):
            try:
                fo.write(json.dumps(f.result()) + "\n"); fo.flush()
            except Exception as e:  # noqa: BLE001 - reported, not scored
                print("ERR", e, file=sys.stderr)
    report(a.out)


if __name__ == "__main__":
    main()
