"""Oracle test of the 'engine-imposed defensive ceiling' hypothesis.

Any YAML tree, on a fixed (attacker, scenario, seed), emits SOME sequence of L1 actions (one per 20 Hz tick) - so the
best open-loop action schedule found by search is an upper bound on what any tree can reach on that cell (the search
is incomplete, so a failure is evidence, not proof; a success refutes the ceiling for that cell).

Defender = scripted schedule of K segments (L1 action per segment, optional doctrine overrides) for the opening, then
the fallback tree (ApexV17) for the rest of the 300 s game. Search = (mu + lambda) evolution per cell.

  python oracle.py --opp lab/archetypes/a4_press_a.yaml --seeds 1,2,3 --gens 12 --pop 48 --out oracle_press_a.jsonl
"""
import argparse, contextlib, io, json, os, random, sys, time
from concurrent.futures import ProcessPoolExecutor

ROOT = r"D:\ai-combat-sdk2"
sys.path[:0] = [ROOT, os.path.join(ROOT, "lab")]
FALLBACK = "my_agents/_sweep/r4/u_far4.yaml"
PURSUITS = ("pure", "lead", "lag", "extend", "rundown")
MODES = (None, None, "stable", "control_zone")
DOC_RANGES = {"initial_pull_g": (6, 8), "energy_backoff_floor": (0.3, 0.8), "g_fraction": (0.8, 0.95),
              "initial_pull_aspect_deg": (90, 150), "corner_kcas_lo": (330, 440), "g_min": (1, 1.5)}


DMAX = 6.0


def rand_seg(rng):
    s = {"dur": rng.uniform(0.5, DMAX), "pursuit": rng.choice(PURSUITS), "mode": rng.choice(MODES),
         "g_burst": rng.choice([0.0, rng.random(), 1.0]), "g_full_ata_deg": rng.uniform(20, 90),
         "aim_above_ft": rng.choice([0.0, rng.uniform(-5000, 5000)]), "lag_dist_ft": rng.uniform(0, 8000),
         "lead_time_s": rng.uniform(0, 3), "cz_range_ft": rng.uniform(500, 6000)}
    return s


def rand_genome(rng, k, use_doc):
    g = {"segs": [rand_seg(rng) for _ in range(k)], "doc": {}}
    if use_doc and rng.random() < 0.5:
        g["doc"] = {f: rng.uniform(*r) for f, r in DOC_RANGES.items() if rng.random() < 0.5}
    return g


def clip(v, lo, hi):
    return max(lo, min(hi, v))


def mutate(g, rng, use_doc, p=0.25):
    g = json.loads(json.dumps(g))
    for s in g["segs"]:
        if rng.random() < p: s["dur"] = clip(s["dur"] + rng.gauss(0, 1.2), 0.5, 8.0)
        if rng.random() < p: s["pursuit"] = rng.choice(PURSUITS)
        if rng.random() < p * 0.5: s["mode"] = rng.choice(MODES)
        if rng.random() < p: s["g_burst"] = clip(s["g_burst"] + rng.gauss(0, 0.3), 0, 1)
        if rng.random() < p: s["g_full_ata_deg"] = clip(s["g_full_ata_deg"] + rng.gauss(0, 15), 20, 90)
        if rng.random() < p: s["aim_above_ft"] = clip(s["aim_above_ft"] + rng.gauss(0, 1500), -5000, 5000)
        if rng.random() < p: s["lag_dist_ft"] = clip(s["lag_dist_ft"] + rng.gauss(0, 1500), 0, 8000)
        if rng.random() < p: s["lead_time_s"] = clip(s["lead_time_s"] + rng.gauss(0, 0.6), 0, 3)
        if rng.random() < p: s["cz_range_ft"] = clip(s["cz_range_ft"] + rng.gauss(0, 800), 500, 6000)
    if rng.random() < 0.15:   # replace one segment outright
        g["segs"][rng.randrange(len(g["segs"]))] = rand_seg(rng)
    if use_doc and rng.random() < 0.2:
        f = rng.choice(list(DOC_RANGES))
        if f in g["doc"] and rng.random() < 0.3:
            del g["doc"][f]
        else:
            g["doc"][f] = rng.uniform(*DOC_RANGES[f])
    return g


def crossover(a, b, rng):
    cut = rng.randrange(1, len(a["segs"]))
    return {"segs": json.loads(json.dumps(a["segs"][:cut] + b["segs"][cut:])), "doc": dict(rng.choice([a, b])["doc"])}


def cmd_kwargs(s):
    kw = {"pursuit": s["pursuit"], "name": "oracle", "g_burst": s["g_burst"], "g_full_ata_deg": s["g_full_ata_deg"],
          "aim_above_ft": s["aim_above_ft"], "mode": s["mode"]}
    if s["pursuit"] == "lag": kw["lag_dist_ft"] = s["lag_dist_ft"]
    if s["pursuit"] in ("lead", "rundown"): kw["lead_time_s"] = s["lead_time_s"]
    if s["mode"] == "control_zone": kw["cz_range_ft"] = s["cz_range_ft"]
    return kw


def play(genome, opp, seed, scenario="perch_offense", side="red", fallback=FALLBACK, duration=300.0):
    import aircombat.engine.match as M
    from aircombat.engine.factory import load_policy, make_pilot
    from aircombat.engine.scenarios import initial_conditions, wez_profile
    from aircombat.tactics.context import TacticCommand
    from aircombat.guidance.doctrine import Doctrine
    M.auto_debrief = lambda *a, **k: None
    ic = initial_conditions(scenario, seed=seed)
    pol, doc = load_policy(os.path.join(ROOT, fallback))
    if genome and genome.get("doc"):
        base = doc.to_yaml_dict(); base.update(genome["doc"])
        if base["corner_kcas_lo"] > base["corner_kcas_hi"]: base["corner_kcas_lo"] = base["corner_kcas_hi"]
        doc = Doctrine.from_overrides(base)
    segs = genome["segs"] if genome else []
    ends, t = [], 0.0
    for s in segs:
        t += s["dur"]; ends.append(t)
    kws = [cmd_kwargs(s) for s in segs]
    orig = pol.tick

    clock = [0.0]   # ctx.t_s is not populated by the engine (always 0.0): count the 20 Hz L1 ticks instead

    def tick(ctx):
        now = clock[0]; clock[0] += 0.05
        for e, kw in zip(ends, kws):
            if now < e:
                ctx.set_command(**kw)
                return TacticCommand(**kw)
        return orig(ctx)
    pol.tick = tick
    me = make_pilot("Blue" if side == "blue" else "Red", ic[side], pol, doc)
    op_pol, op_doc = load_policy(os.path.join(ROOT, opp))
    other = "red" if side == "blue" else "blue"
    them = make_pilot("Red" if side == "blue" else "Blue", ic[other], op_pol, op_doc)
    blue, red = (me, them) if side == "blue" else (them, me)
    with contextlib.redirect_stdout(io.StringIO()):
        res = M.Match(blue, red, duration_s=duration, acmi_path=None, wall_limit_s=1e6,
                      wez=wez_profile(scenario)).run()
    import arena
    tag, pts, hp_me, hp_opp = arena.score(res.condition, res.winner, res.hp_blue, res.hp_red, side)
    return dict(tag=tag, cond=res.condition, t=res.time_s, hp_me=hp_me, hp_opp=hp_opp, t_open=t,
                wez_me=res.wez_time[side], wez_opp=res.wez_time[other])


def fitness_trunc(r):
    """smooth objective for a game truncated at --dur seconds: HP kept (alive) / time survived (dead)"""
    if r["cond"] in ("hard_deck", "stall") and r["hp_me"] == 0: return -100 + min(r["t"], 300) / 10
    if r["hp_me"] <= 0: return min(r["t"], 300) / 4 - 15
    return r["hp_me"] + 0.5 * (100 - r["hp_opp"]) + 10 + (100 if r["hp_opp"] <= 0 else 0)


def fitness(r):
    if r["tag"] == "W": return 300 + r["hp_me"] - r["hp_opp"]
    if r["tag"] == "D": return 200
    if r["tag"] == "X": return 150
    if r["cond"] in ("hard_deck", "stall"): return -300 + min(r["t"], 300) / 10   # never reward crashing late
    return (100 - r["hp_opp"]) + min(r["t"], 300) / 3 + r["hp_me"] * 0.5 - 100


def _job(a):
    g, opp, seed, dur, fb = a
    devnull = os.open(os.devnull, os.O_WRONLY); saved = os.dup(1); os.dup2(devnull, 1)
    try:
        return play(g, opp, seed, duration=dur, fallback=fb)
    finally:
        os.dup2(saved, 1); os.close(saved); os.close(devnull)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--opp", required=True); ap.add_argument("--seeds", required=True)
    ap.add_argument("--gens", type=int, default=12); ap.add_argument("--pop", type=int, default=48)
    ap.add_argument("--elite", type=int, default=8); ap.add_argument("--k", type=int, default=10)
    ap.add_argument("--doc", action="store_true"); ap.add_argument("--rng", type=int, default=1)
    ap.add_argument("--workers", type=int, default=8); ap.add_argument("--out", required=True)
    ap.add_argument("--dur", type=float, default=300.0, help="truncate search games (smooth HP objective if < 300)")
    ap.add_argument("--dmax", type=float, default=6.0); ap.add_argument("--confirm", type=int, default=6)
    ap.add_argument("--fallback", default=None)
    a = ap.parse_args()
    global DMAX, FALLBACK
    if a.fallback:
        FALLBACK = a.fallback
    DMAX = a.dmax
    fit = fitness_trunc if a.dur < 300 else fitness
    seeds = [int(s) for s in a.seeds.split(",")]
    with ProcessPoolExecutor(a.workers) as ex, open(a.out, "a", encoding="utf-8") as f:
        base = list(ex.map(_job, [(None, a.opp, s, 300.0, FALLBACK) for s in seeds]))
        for s, r in zip(seeds, base):
            print(f"seed {s}: fallback alone -> {r['tag']} {r['cond']} t={r['t']:.1f} HP {r['hp_me']:.0f}:{r['hp_opp']:.0f}", flush=True)
            f.write(json.dumps(dict(kind="base", opp=a.opp, seed=s, res=r)) + "\n")
        for s in seeds:
            rng = random.Random(a.rng * 1000003 + s)
            pop = [rand_genome(rng, a.k, a.doc) for _ in range(a.pop)]
            scored, t0 = [], time.time()
            best_hist = []
            for gen in range(a.gens):
                res = list(ex.map(_job, [(g, a.opp, s, a.dur, FALLBACK) for g in pop], chunksize=2))
                for g, r in zip(pop, res):
                    scored.append((fit(r), g, r))
                    f.write(json.dumps(dict(kind="eval", opp=a.opp, seed=s, gen=gen, fit=fit(r), res=r, genome=g)) + "\n")
                f.flush()
                scored.sort(key=lambda x: -x[0])
                el = scored[:a.elite]
                tags = {}
                for _, _, r in scored: tags[r["tag"]] = tags.get(r["tag"], 0) + 1
                b = el[0][2]
                best_hist.append(el[0][0])
                print(f"seed {s} gen {gen:2d} evals {len(scored):4d} best fit {el[0][0]:7.1f} {b['tag']} {b['cond']} t={b['t']:.0f} "
                      f"HP {b['hp_me']:.0f}:{b['hp_opp']:.0f} wez me/opp {b['wez_me']:.1f}/{b['wez_opp']:.1f}  tags {tags}  {time.time()-t0:.0f}s", flush=True)
                pop = []
                while len(pop) < a.pop:
                    if rng.random() < 0.15:
                        pop.append(rand_genome(rng, a.k, a.doc))
                    elif rng.random() < 0.3:
                        pop.append(mutate(crossover(rng.choice(el)[1], rng.choice(el)[1], rng), rng, a.doc))
                    else:
                        pop.append(mutate(rng.choice(el)[1], rng, a.doc))
            f.write(json.dumps(dict(kind="best", opp=a.opp, seed=s, fit=el[0][0], res=el[0][2], genome=el[0][1])) + "\n")
            # confirm the top distinct schedules over the full 300 s game (V17 fallback after the schedule)
            top, seen = [], set()
            for fv, g, r in scored:
                k = json.dumps(g, sort_keys=True)
                if k in seen: continue
                seen.add(k); top.append((fv, g))
                if len(top) >= a.confirm: break
            full = list(ex.map(_job, [(g, a.opp, s, 300.0, FALLBACK) for _, g in top]))
            for (fv, g), r in zip(top, full):
                print(f"   confirm seed {s}: search fit {fv:6.1f} -> full game {r['tag']} {r['cond']} t={r['t']:.1f} "
                      f"HP {r['hp_me']:.0f}:{r['hp_opp']:.0f}", flush=True)
                f.write(json.dumps(dict(kind="confirm", opp=a.opp, seed=s, fit=fv, res=r, genome=g)) + "\n")
            f.flush()


if __name__ == "__main__":
    main()
