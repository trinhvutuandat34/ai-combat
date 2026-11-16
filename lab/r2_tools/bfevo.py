"""Butterfly CO-EVOLUTION driver (lab/R3_BF_PLAN.md loop): one call = one generation, resumable.

  python lab/r2_tools/bfevo.py init                      # champion = ApexV23's butterfly branch (bfc_oc_lo_hs genome)
  python lab/r2_tools/bfevo.py gen                       # one generation (agent side; exploiter phase every 3rd)
  python lab/r2_tools/bfevo.py status

AGENT SIDE. A genome parameterises the butterfly branch (base tree V20 or lean core, low turn-in, head-on approach,
one-circle aim, approach lead, gun / press knees, stall guard). Each generation: champion + previous champion + K
mutants play the SAME cells: a fresh stratified sample of the opponent pool x 2 fresh training seeds (sides alternate),
so every comparison is paired and no seed is reused for selection. Promotion: best challenger with paired d pts/game
> 0 AND one-sided 90 % opponent-bootstrap lower bound > 0 vs the champion. The previous champion is always
re-tested: if it beats the current one on the new cells with the same test, the promotion is reverted.
OPPONENT SIDE (every 3rd generation): exploiters = mutants (mk_bfmut.mutate, p 0.35) of the opponents that beat the
champion most in the last generations; each plays the champion on 4 fresh seeds; the 4 hardest join the pool (EXPL,
capped at 24, oldest/weakest retired). Previous champions join the pool as HOF (cap 6).
Held-out data (bf_val2lad / bf_test2lad, bf_val2_6 / bf_test2_8) is never touched here.
State: lab/evo/state.json; rows: lab/results/evo.jsonl; trees: my_agents/_sweep/evo/.
"""
import argparse
import copy
import json
import os
import random
import statistics as S
import subprocess
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mk_r4  # noqa: E402
from mk_r4 import C, NOT, seq, idx, set_act, keep_only, turn_in, doctrine  # noqa: E402

ROOT = mk_r4.ROOT
EVO = os.path.join(ROOT, "lab", "evo")
TREES = os.path.join(ROOT, "my_agents", "_sweep", "evo")
OUT = os.path.join(ROOT, "lab", "results", "evo.jsonl")
PY = os.path.join(ROOT, ".venv", "Scripts", "python.exe")
STATE = os.path.join(EVO, "state.json")
BASE_POOL = ["lab/archetypes/bf_fun.txt", "lab/archetypes/bf_hard5.txt",
             # v7 (2026-10-25, real scrim replays): split-S, slow-turner and deck-fighter families (style ranges, not fitted)
             "lab/archetypes/split_dev.txt", "lab/archetypes/slow_dev.txt", "lab/archetypes/deck_dev.txt"]
K_MUT = 4      # v6 (2026-10-24): 3 milestones without held-out transfer -> fewer mutants, more cells per comparison
N_OPP = 60     # v10 (2026-10-27): + the always-in hard set (~30) -> ~90 opponents per generation
N_SEEDS = 4
N_EXPL = 8     # v6: exploiters are a minority of the pool (an exploiter-heavy pool rewarded pool-specific tuning)
CORE = ("deck_guard", "fast_deck_guard", "stall_guard", "gun_track", "press_always")

# gene -> (allowed values) ; continuous genes are stepped grids
GENES = {
    "base": ["v20", "core"],
    "ti_aim": list(range(-3000, 1, 250)),
    "ti_rng": list(range(4000, 8001, 500)),
    "ti_tend": [12, 15, 20, 25, 30],
    "ti_purs": ["pure", "lead"],
    "ho_hca": list(range(135, 171, 5)),
    "ho_rng": list(range(5000, 9001, 500)),
    "ho_mode": ["stable", "pure"],
    "oc_aim": list(range(-500, 1001, 250)),
    "ap_lead": [0.0, 0.25, 0.5, 0.75],
    "gun_gfa": [20, 25, 30],
    "gun_tata": [20, 25, 30],
    "press_gfa": [20, 25, 30, 35],
    "stall": [160, 175, 190, 205, 220],
    # v2 (2026-10-23, after gen 6: the 14 genes above sit at a local optimum) - global doctrine knobs that shape the
    # turn and the gun tracking range; None = leave the doctrine default (the champion's tree is unchanged)
    "d_ipg": [None, 6, 8],
    "d_gfrac": [None, 0.85, 0.9],
    "d_ebf": [None, 0.3, 0.4, 0.6, 0.7],
    "d_corner": [None, 360, 400],
    "gun_trng": [3000, 2500, 2000],
    # v5 (2026-10-24) ADAPTIVE genes - react to what the foe does during the turn-in phase (None = off):
    #   ad_high: foe >= 1,000 ft above us -> turn-in aim offset ad_high instead of ti_aim (high turn-in trackers)
    #   ad_ext:  foe still opening the range beyond 12 kft after 7 s (extending / delayed / runner) -> max-thrust chase
    "ad_high": [None, -500, 0, 500],
    "ad_ext": [None, "ab"],
    # v7 (2026-10-26, split-S family + real scrim traces): which way to turn in the first pm_s seconds after the FIRST
    # merge (V23 pulls up into a loop while split-S foes go down and win the re-entry); None = off
    # v10 (2026-10-27): OFF - the post-merge dive failed held-out validation (-0.08, lineage) and the real scrims (S4 4-4)
    "pm_aim": [None],
    "pm_s": [5],
    # v9 (2026-10-26 validation: unconditional pm lost 15 games vs our V13-V20 lineage, which loops UP after the merge like
    # V23): pm only when the foe is DIVING (split-S) right after the merge; None = unconditional
    "pm_cond": [None],
}
LEADER = dict(base="v20", ti_aim=-1500, ti_rng=6000, ti_tend=20, ti_purs="pure", ho_hca=150, ho_rng=6500,
              ho_mode="stable", oc_aim=0, ap_lead=0.5, gun_gfa=20, gun_tata=30, press_gfa=20, stall=190,
              d_ipg=None, d_gfrac=None, d_ebf=None, d_corner=None, gun_trng=3000, ad_high=None, ad_ext=None,
              pm_aim=None, pm_s=5, pm_cond=None)


LEADER_V2_DEFAULTS = dict(d_ipg=None, d_gfrac=None, d_ebf=None, d_corner=None, gun_trng=3000, ad_high=None, ad_ext=None,
                          pm_aim=None, pm_s=5, pm_cond=None)


def gid(g):
    return "_".join(f"{k}{g[k]}" for k in GENES).replace(".", "p").replace("-", "m")


def build(g, path):
    t = yaml.safe_load(open(mk_r4.V20, encoding="utf-8"))
    act = dict(pursuit=g["ti_purs"], g_burst=1.0, g_full_ata_deg=20, aim_above_ft=g["ti_aim"])
    if g["ti_purs"] == "lead":
        act["lead_time_s"] = 0.5
    ho = dict(pursuit="pure", mode="stable", g_burst=1.0, aim_above_ft=0, name="ho_pure") if g["ho_mode"] == "stable" \
        else dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=0, name="ho_pure")
    ho_node = seq(C("is_head_on", hca_deg=g["ho_hca"]), C("merged", range_ft=g["ho_rng"]), NOT(C("merged", range_ft=3000)),
                  C("closing", min_fps=600), action=ho)
    if g["base"] == "core":
        keep_only(*CORE)(t)
        t["selector"].insert(idx(t, "press_always"), ho_node)
    else:
        set_act("one_circle_slow", aim_above_ft=g["oc_aim"])(t)
        set_act("approach_lead5", lead_time_s=g["ap_lead"])(t)
        t["selector"].insert(idx(t, "headon_stable_low"), ho_node)
    turn_in(act, rng=g["ti_rng"], t_end=float(g["ti_tend"]))(t)
    i = idx(t, "bf_turnin")
    early = NOT(C("elapsed", min_s=float(g["ti_tend"])))
    if g.get("ad_high") is not None:
        t["selector"].insert(i, seq(early, NOT(C("merged", range_ft=g["ti_rng"])), C("foe_above", min_ft=1000),
                                    action=dict(act, aim_above_ft=g["ad_high"], name="bf_ad_high")))
    if g.get("pm_aim") is not None:
        # first merge -> a commit of pm_s seconds (cooldown 300 s = once per game) turning with aim offset pm_aim;
        # placed right after the guards so it is evaluated every tick and catches the merge
        k = idx(t, "stall_guard") + 1
        t["selector"].insert(k, {"commit": {"name": "bf_postmerge", "duration_s": float(g["pm_s"]), "cooldown_s": 300.0,
                                            "child": seq(*([C("merged", range_ft=2500), C("nose_far", ata_deg=90),
                                                           C("foe_diving", min_fps=g["pm_cond"])]
                                                          if g.get("pm_cond") else [C("merged", range_ft=1500)]),
                                                         action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20,
                                                                     aim_above_ft=g["pm_aim"], name="bf_postmerge"))}})
    if g.get("ad_ext") is not None:
        # range opens naturally for ~4-5 s at the butterfly start (both noses outward): only a foe still opening the
        # range after 7 s and beyond 12 kft is extending / delaying / running
        t["selector"].insert(i, seq(early, C("elapsed", min_s=7.0), C("foe_extending", closure_fps=0, range_ft=12000),
                                    action=dict(pursuit="rundown", lead_time_s=0.0, g_burst=1.0, g_full_ata_deg=20,
                                                aim_above_ft=0, name="bf_ad_ext")))
    set_act("gun_track", g_full_ata_deg=g["gun_gfa"], track_ata_deg=g["gun_tata"])(t)
    set_act("press_always", g_full_ata_deg=g["press_gfa"])(t)
    t["selector"][idx(t, "stall_guard")]["sequence"][0]["condition"]["kcas"] = g["stall"]
    set_act("gun_track", track_rng_ft=g["gun_trng"])(t)
    doc = {k: v for k, v in (("initial_pull_g", g["d_ipg"]), ("g_fraction", g["d_gfrac"]),
                             ("energy_backoff_floor", g["d_ebf"]), ("corner_kcas_lo", g["d_corner"])) if v is not None}
    if doc:
        doctrine(**doc)(t)
    t["agent_name"] = "Evo_" + os.path.basename(path)[:-5]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("# GENERATED by lab/r2_tools/bfevo.py - genome " + json.dumps(g, sort_keys=True) + "\n")
        yaml.safe_dump(t, f, sort_keys=False)
    from aircombat.engine.factory import load_policy
    load_policy(path)
    return path


def mutate(g, rng, p=0.15):   # v2: ~3 genes per mutant (19 genes); 0.3 changed ~6 and almost all lost
    while True:
        h = dict(g)
        for k, vals in GENES.items():
            if rng.random() < p:
                if isinstance(vals[0], (int, float)) and not isinstance(vals[0], bool) and len(vals) > 4:
                    i = vals.index(h[k]) if h[k] in vals else len(vals) // 2
                    h[k] = vals[max(0, min(len(vals) - 1, i + rng.choice([-2, -1, 1, 2])))]
                else:
                    h[k] = rng.choice(vals)
        if h != g:
            return h


def read_pool(paths):
    out = []
    for p in paths:
        for line in open(os.path.join(ROOT, p), encoding="utf-8"):
            body, _, lab = line.partition("#")
            if body.strip():
                out.append((body.strip(), (lab.strip() or "?").split()[0]))
    return out


def used_seeds():
    s = set()
    for fn in os.listdir(os.path.join(ROOT, "lab", "seeds")):
        for line in open(os.path.join(ROOT, "lab", "seeds", fn), encoding="utf-8"):
            if line[:1].isdigit():
                s.add(int(line.split()[0]))
    return s


def fresh_seeds(state, n):
    rng = random.Random(state["seed_stream"])
    used = used_seeds() | set(state["seeds_used"])
    out = []
    while len(out) < n:
        x = rng.randint(0, 2 ** 32 - 1)
        if x not in used:
            out.append(x)
            used.add(x)
    state["seed_stream"] = rng.randint(0, 2 ** 31)
    state["seeds_used"] += out
    return out


def league(cands, opps_file, seeds_file, log):
    cands = [os.path.relpath(c, ROOT).replace(chr(92), "/") for c in cands]     # rows store the path as given
    cmd = [PY, os.path.join(ROOT, "lab", "league.py"), "--out", OUT, "--opps", opps_file, "--seeds", seeds_file,
           "--scenario", "butterfly", "--workers", "8", "--fast"] + cands
    with open(log, "w", encoding="utf-8") as f:
        r = subprocess.run(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
    if r.returncode:
        raise SystemExit(f"league.py failed ({r.returncode}), see {log}")


def rows_for(cands, opps, seeds):
    import freshrows
    rows, _, _ = freshrows.load([OUT], scenario="butterfly")
    want = {os.path.relpath(c, ROOT).replace(chr(92), "/") for c in cands}
    oset, sset = set(opps), set(seeds)
    R = {}
    for r in rows:
        c = r["cand"].replace(chr(92), "/")
        if c in want and r["opponent"] in oset and int(r["seed"]) in sset:
            R.setdefault(c, {})[(r["opponent"], int(r["seed"]), r["side"])] = r
    return R


def paired(a, b, rng_seed=1, boot=2000):
    """d pts/game of a vs b on common cells, one-sided 90 % lower bound (opponent bootstrap)."""
    cells = sorted(set(a) & set(b))
    by = {}
    for k in cells:
        by.setdefault(k[0], []).append(a[k]["points"] - b[k]["points"])
    if not cells:
        return 0.0, -9.0, 0
    opps = sorted(by)
    rng = random.Random(rng_seed)
    bs = []
    for _ in range(boot):
        v = [x for o in (rng.choice(opps) for _ in opps) for x in by[o]]
        bs.append(S.mean(v))
    bs.sort()
    return S.mean(x for v in by.values() for x in v), bs[int(0.10 * len(bs))], len(cells)


def summary(R):
    rs = list(R.values())
    w = [r for r in rs if r["tag"] == "W"]
    t = sorted(r["time_s"] for r in w) or [0]
    return dict(n=len(rs), W=round(100 * len(w) / max(1, len(rs)), 1), hpd=round(S.mean(r["hp_me"] - r["hp_opp"] for r in rs), 1),
                t50=round(t[len(t) // 2], 1))


def cmd_init(a):
    os.makedirs(EVO, exist_ok=True)
    if os.path.exists(STATE) and not a.force:
        raise SystemExit("state exists (use --force)")
    st = dict(gen=0, champion=LEADER, prev=None, hof=[], expl=[], seed_stream=20261201, seeds_used=[], log=[],
              rng=20261202)
    json.dump(st, open(STATE, "w"), indent=1)
    print("init: champion = ApexV23 butterfly branch")


def runner(path):
    """v4: exploiter whose non-wins against our champions are mostly no-contact (it runs) -> retire it."""
    import freshrows
    rows, _, _ = freshrows.load([OUT], scenario="butterfly")
    tags = [r["tag"] for r in rows if r["opponent"] == path and "/champ_" in r["cand"].replace(chr(92), "/")]
    return tags.count("X") >= max(1, tags.count("L"))


def self_family(path):
    """near-copy of our own tree: leader mutants, champions / hall of fame, or exploiters bred from those."""
    if any(x in path for x in ("/mut1_", "/mut2_", "bf_self/", "/hof_", "/champ_")):
        return True
    if "/expl_" in path:
        head = open(os.path.join(ROOT, path), encoding="utf-8").readline()
        return any(x in head for x in ("/mut1_", "/mut2_", "bf_self/", "/hof_", "/champ_"))
    return False


def exploiter_phase(st, champ_path, rng, R_last):
    """mutants of the opponents that beat the champion most -> keep the 4 hardest."""
    import mk_bfmut
    loss = {}
    for k, r in R_last.items():
        loss.setdefault(k[0], []).append(r["tag"] != "W")
    ranked = sorted(loss, key=lambda o: -S.mean(loss[o]))
    # v2: avoid the self-play trap - 12 of 16 exploiters descend from NON-self families (our mutants, hall of fame and
    # exploiters bred from them are near-copies of the champion: coin-flip mirror matches, not the real field)
    # v3 (2026-10-23 milestone: gen-10 champion = V23 on unseen data, +16 wins vs V23 mutants, -12 vs real-field AB
    # attackers -> it had learned to beat near-copies of itself): ALL exploiters descend from non-self families
    parents = [o for o in ranked if not self_family(o)][:8]
    g = st["gen"]
    kids = []
    for i in range(16):
        src = parents[i % len(parents)]
        t = yaml.safe_load(open(os.path.join(ROOT, src), encoding="utf-8"))
        log = []
        mk_bfmut.mutate(t["selector"], rng, 0.35, log)
        t["agent_name"] = f"Expl_g{g}_{i:02d}"
        p = os.path.join(TREES, f"expl_g{g:03d}_{i:02d}.yaml")
        with open(p, "w", encoding="utf-8") as f:
            f.write(f"# GENERATED by lab/r2_tools/bfevo.py exploiter phase gen {g} from {src}: " + "; ".join(log)[:2000] + "\n")
            yaml.safe_dump(t, f, sort_keys=False)
        try:
            from aircombat.engine.factory import load_policy
            load_policy(p)
        except Exception:
            os.remove(p)
            continue
        kids.append(os.path.relpath(p, ROOT).replace(chr(92), "/"))
    seeds = fresh_seeds(st, 4)
    of, sf = os.path.join(EVO, f"g{g:03d}_expl_opps.txt"), os.path.join(EVO, f"g{g:03d}_expl_seeds.txt")
    open(of, "w").write("\n".join(f"{k}  # EXPL" for k in kids) + "\n")
    open(sf, "w").write("\n".join(map(str, seeds)) + "\n")
    league([champ_path], of, sf, os.path.join(EVO, f"g{g:03d}_expl.log"))
    rel = os.path.relpath(champ_path, ROOT).replace(chr(92), "/")
    R = rows_for([champ_path], kids, seeds).get(rel, {})
    # v4: fitness = champion LOSSES only. A runner that extends from the start forces a no-contact double loss (both
    # 0 points) - no real team gains from it; counting X bred runners (35 % of exploiter games were X by gen 19)
    score = {o: S.mean(r["tag"] == "L" for k, r in R.items() if k[0] == o) for o in kids if any(k[0] == o for k in R)}
    best = sorted(score, key=lambda o: -score[o])[:4]
    st["expl"] = (st["expl"] + [[o, score[o]] for o in best])[-N_EXPL:]
    return {o: round(score[o], 2) for o in best}


def cmd_gen(a):
    st = json.load(open(STATE))
    st["gen"] += 1
    g = st["gen"]
    rng = random.Random(st["rng"] + g)
    champ = st["champion"] = {**LEADER_V2_DEFAULTS, **st["champion"]}
    if st["prev"]:
        st["prev"] = {**LEADER_V2_DEFAULTS, **st["prev"]}
    champ_path = build(champ, os.path.join(TREES, "champ_" + gid(champ)[:120] + ".yaml"))
    cands = [champ_path]
    if st["prev"]:
        cands.append(build(st["prev"], os.path.join(TREES, "champ_" + gid(st["prev"])[:120] + ".yaml")))
    muts = []
    for i in range(K_MUT):
        h = mutate(champ, rng)
        muts.append(h)
        cands.append(build(h, os.path.join(TREES, f"g{g:03d}_m{i}.yaml")))
    # v5: injected challengers (lab/evo/inject.json = list of partial genomes applied on top of the champion), once
    inj = os.path.join(EVO, "inject.json")
    if os.path.exists(inj):
        for j, over in enumerate(json.load(open(inj))):
            h = {**champ, **over}
            muts.append(h)
            cands.append(build(h, os.path.join(TREES, f"g{g:03d}_i{j}.yaml")))
        os.replace(inj, os.path.join(EVO, f"g{g:03d}_injected.json"))
    # opponent sample: stratified by group from the base pool + all exploiters + hall of fame
    base = [(p, grp) for p, grp in read_pool(BASE_POOL) if not self_family(p)]     # v3: no near-copies of us
    st["expl"] = [e for e in st["expl"] if not self_family(e[0]) and not runner(e[0])]
    bygrp = {}
    for p, grp in base:
        bygrp.setdefault(grp.split("_")[0], []).append(p)
    pick = []
    per = max(1, N_OPP // len(bygrp))
    for grp, ps in sorted(bygrp.items()):
        pick += rng.sample(ps, min(per, len(ps)))
    pick = sorted(set(pick))[:N_OPP]
    opps = [(p, "BASE") for p in pick] + [(e[0], "EXPL") for e in st["expl"]]      # v3: hall of fame = self -> out
    # v8 (2026-10-26, real R1 calibration: strong teams win the re-entry 25/28, lab families 21 %): ALWAYS include the
    # behaviour-selected strong-like opponents (training split only)
    have = {q for q, _ in opps}
    for lst in ("lab/archetypes/strong_like.txt", "lab/archetypes/strong_dev.txt"):
        if os.path.exists(os.path.join(ROOT, lst)):
            opps += [(q, "STRONGLIKE") for q, _ in read_pool([lst]) if q not in have and not have.add(q)]
    # v10 (2026-10-27): ALWAYS the hard set too (STRONG lineage - the post-merge dive won the pool and lost held-out
    # validation to it); the incumbent ApexV23 is a mirror match, left out
    opps += [(q, grp) for q, grp in read_pool(["lab/archetypes/hard_scr.txt"])
             if "SUBMIT_apex_v23" not in q and q not in have and not have.add(q)]
    seeds = fresh_seeds(st, N_SEEDS)
    of, sf = os.path.join(EVO, f"g{g:03d}_opps.txt"), os.path.join(EVO, f"g{g:03d}_seeds.txt")
    open(of, "w").write("\n".join(f"{p}  # {lab}" for p, lab in opps) + "\n")
    open(sf, "w").write("\n".join(map(str, seeds)) + "\n")
    league(cands, of, sf, os.path.join(EVO, f"g{g:03d}.log"))
    rel = [os.path.relpath(c, ROOT).replace(chr(92), "/") for c in cands]
    R = rows_for(cands, [p for p, _ in opps], seeds)
    C0 = R[rel[0]]
    entry = dict(gen=g, seeds=seeds, n_opp=len(opps), champion=summary(C0), challengers=[])
    best = None
    pool = ([("prev", st["prev"], rel[1])] if st["prev"] else []) + [((f"m{i}" if i < K_MUT else f"i{i - K_MUT}"), h,
                                                                     rel[i + (2 if st["prev"] else 1)])
                                                                    for i, h in enumerate(muts)]
    for name, h, rp in pool:
        d, lb, n = paired(R[rp], C0, rng_seed=g)
        entry["challengers"].append(dict(name=name, d=round(d, 3), lb=round(lb, 3), cells=n, **summary(R[rp]),
                                         genome={k: v for k, v in h.items() if v != champ.get(k)}))
        if lb > 0 and d > 0 and (best is None or d > best[1]):
            best = (name, d, h)
    if best:
        old = champ
        st["prev"] = old
        st["champion"] = best[2]
        hof_path = build(old, os.path.join(TREES, f"hof_g{g:03d}.yaml"))
        st["hof"] = (st["hof"] + [os.path.relpath(hof_path, ROOT).replace(chr(92), "/")])[-6:]
        entry["promoted"] = best[0] + (" (REVERT to previous champion)" if best[0] == "prev" else "")
    else:
        entry["promoted"] = None
    if g % 3 == 0:
        entry["exploiters"] = exploiter_phase(st, build(st["champion"], os.path.join(TREES, f"champ_g{g:03d}.yaml")),
                                              rng, R[rel[0]])
    st["log"].append(entry)
    json.dump(st, open(STATE, "w"), indent=1)
    print(json.dumps(entry, indent=1))


def cmd_status(a):
    st = json.load(open(STATE))
    print(f"gen {st['gen']}  champion {json.dumps(st['champion'])}")
    print(f"pool: {len(st['expl'])} exploiters, {len(st['hof'])} hall-of-fame")
    for e in st["log"][-10:]:
        if e.get("note"):
            print(f"  g{e['gen']:03d} NOTE: {e['note']}")
            continue
        ch = max(e["challengers"], key=lambda c: c["d"]) if e["challengers"] else {}
        print(f"  g{e['gen']:03d} champ W {e['champion']['W']} % HPd {e['champion']['hpd']} t50 {e['champion']['t50']}"
              f" | best {ch.get('name')} d {ch.get('d')} lb {ch.get('lb')} | promoted {e['promoted']}"
              + (f" | expl {e.get('exploiters')}" if e.get("exploiters") else ""))


def cmd_export(a):
    """freeze the current champion's tree to `--out` (milestone validation / release candidate)."""
    st = json.load(open(STATE))
    g = {**LEADER_V2_DEFAULTS, **st["champion"]}
    p = build(g, os.path.join(ROOT, a.out))
    print(f"gen {st['gen']} champion -> {p}: {json.dumps(g, sort_keys=True)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("init", "gen", "status", "export"))
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--out", default="my_agents/_sweep/evo/milestone.yaml")
    a = ap.parse_args()
    {"init": cmd_init, "gen": cmd_gen, "status": cmd_status, "export": cmd_export}[a.cmd](a)


if __name__ == "__main__":
    main()
