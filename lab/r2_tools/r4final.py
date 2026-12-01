"""R4 final selection, applied mechanically (lab/R4_PLAN.md 11-13 19:45 / 20:05 / 20:40, pre-registered).

  python lab/r2_tools/r4final.py select          # A / B / C verdicts -> primary + mode -> lab/results/r4final_state.json
  python lab/r2_tools/r4final.py tdv             # cycle 40: c40 into the B role, or B replication (11-13 23:50)
  python lab/r2_tools/r4final.py ic CAND         # IC-extremes panel (sdk_ex x icx16, both sides): net wins lost <= 0
  python lab/r2_tools/r4final.py test2ni CAND    # test 2, non-inferiority form (fix-only bundles)
  python lab/r2_tools/r4final.py finalize PICK   # write PICK as my_agents/SUBMIT_r4_final.yaml
  python lab/r2_tools/r4final.py get KEY         # print a state field (primary / mode / fallback)
  python lab/r2_tools/r4final.py c43             # cycle 43: c0 tdf twin vs the final pick (vbroad8 x c0x16, one shot)
  python lab/r2_tools/r4final.py c44             # cycle 44: c2 < 6,200 ft no-delay twin vs the final pick (vbroad10 x c2lo16)
  python lab/r2_tools/r4final.py c45             # cycle 45: blind check of the final pick vs dl2dn (test3 x c2s45, per band)
  python lab/r2_tools/r4final.py c45fb           # cycle 45 stage 2: c44_dl fallback after a c44_2dl FAIL

A = c30 replication (c2lo36 x vb3_40): v2s (b).  B = c36_tdo c0 slice (vbroad3 x vb3c0_12) v2s (b) + (c1) + (d).
C = c37_hj nominate (vbroad3 x vb3s15): rule v2 nominate + sdk_ex net wins lost <= 0 + lab battery >= dl2dn.
Full-form test 2 = lab/r2_tools/rulev2.py test2 (exit code). Exit 0 = PASS for ic / test2ni.
"""
import collections, json, os, statistics as S, sys

sys.path.insert(0, os.path.dirname(__file__))
from rulev2 import pairs
from r3score import boot_means, interval

BASE = "c23_dl2dn"
CRLF, LF = chr(13) + chr(10), chr(10)
STATE = "lab/results/r4final_state.json"
SWEEP = "my_agents/_sweep/r4"


def seeds(path):
    return {int(l.split("#")[0]) for l in open(path) if l.split("#")[0].strip()}


def stats(P):
    dd = [x["points"] - b["points"] for _, b, x in P]
    idx = collections.defaultdict(list)
    for (k, b, x), v in zip(P, dd):
        idx[(k[0], k[1])].append(v)
    lo, hi = interval(boot_means(idx, sorted({k[0] for k, _, _ in P}), sorted({k[1] for k, _, _ in P}), 1000, True), 0.95)
    hp = lambda r: r["hp_me"] - r["hp_opp"]
    return dict(n=len(P), d=S.mean(dd), lo=lo, hi=hi, wb=sum(b["tag"] == "W" for _, b, _ in P),
                wx=sum(x["tag"] == "W" for _, _, x in P), hp=S.mean(hp(x) - hp(b) for _, b, x in P))


def P_of(res, opps, cand, seedfile=None):
    P = pairs(res, opps, cand, BASE)
    if seedfile:
        keep = seeds(seedfile)
        P = [p for p in P if p[0][1] in keep]
    return P


def net_lost(P):
    return sum(b["tag"] == "W" and x["tag"] != "W" for _, b, x in P) - sum(x["tag"] == "W" and b["tag"] != "W" for _, b, x in P)


def report(name, checks):
    print(f"{name}:")
    for t, ok in checks:
        print(f"  {'PASS' if ok else 'FAIL'}  {t}")
    ok = bool(checks) and all(ok for _, ok in checks)
    print("  ->", "PASS" if ok else "FAIL")
    return ok


def slice_checks(st):
    return [(f"n {st['n']} d {st['d']:+.3f} 95 % CI [{st['lo']:+.3f},{st['hi']:+.3f}]: lower > 0", st["n"] > 0 and st["lo"] > 0),
            (f"W {st['wx']} vs base {st['wb']}: not lower", st["wx"] >= st["wb"]),
            (f"HP diff/g {st['hp']:+.1f} >= -2", st["hp"] >= -2)]


def same(b, x):
    return b["tag"] == x["tag"] and abs(b["time_s"] - x["time_s"]) < 1e-6 and \
        abs((b["hp_me"] - b["hp_opp"]) - (x["hp_me"] - x["hp_opp"])) < 1e-6


def complete(P, opplist, seedfile, sides=1):
    """11-14 15:20 (audit): the pre-registered sets are fixed; a short set (failed games) is inconclusive -> FAIL.
    11-14 16:10 (Codex): every opponent x seed present, and exactly `sides` pairs each (2 = --both panels)."""
    from rulev2 import opps
    want = len(opps(opplist)) * len(seeds(seedfile))
    got = len({k[:2] for k, _, _ in P})
    return (f"complete set: {got} / {want} opponent x seed, {len(P)} pairs ({sides} side(s) each)",
            got == want and len(P) == want * sides)


def sx_of(cand, base=BASE):
    """sdk_ex x sx8 pairs (the sanity panel) and its completeness check."""
    sx = c42_cmp("lab/results/sdk_ex.jsonl", "lab/archetypes/sdk_ex.txt", "lab/_chk/sx8.txt", cand, base)
    return sx, complete(sx, "lab/archetypes/sdk_ex.txt", "lab/_chk/sx8.txt")


def low_c2(s):
    """c30's trigger: a c2 start below 6,500 ft."""
    from aircombat.engine.scenarios import initial_conditions
    return s % 4 == 2 and initial_conditions("back_to_back", seed=s)["blue"]["alt"] < 6500


def verdict_A():
    P = P_of("lab/results/c2lo36.jsonl", "lab/archetypes/vb3_40.txt", "c30_c2lo", "lab/_chk/c2lo36.txt")
    # 11-14 15:20 (audit): (c1) / (d) re-checked on v3.13 sdk_ex rows (the 11-13 19:45 PASS was v3.11 = record only)
    sx, sxc = sx_of("c30_c2lo")
    out = [p for p in sx if not low_c2(p[0][1])]
    ch = (slice_checks(stats(P)) if P else [("no rows", False)]) + [
        complete(P, "lab/archetypes/vb3_40.txt", "lab/_chk/c2lo36.txt"), sxc,
        (f"(c1) sdk_ex non-trigger games identical {sum(same(b, x) for _, b, x in out)} / {len(out)}",
         bool(out) and all(same(b, x) for _, b, x in out)),
        (f"(d) sdk_ex net wins lost {net_lost(sx)} <= 0 (n {len(sx)})", bool(sx) and net_lost(sx) <= 0)]
    return report("A  c30_c2lo replication (c2lo36 x vb3_40)", ch)


def verdict_B():
    P = P_of("lab/results/vbroad3.jsonl", "lab/archetypes/vbroad3.txt", "c36_tdo", "lab/_chk/vb3c0_12.txt")
    sx, sxc = sx_of("c36_tdo")
    out = [p for p in sx if p[0][1] % 4 != 0]
    ch = (slice_checks(stats(P)) if P else [("no rows", False)]) + [
        complete(P, "lab/archetypes/vbroad3.txt", "lab/_chk/vb3c0_12.txt"), sxc,
        (f"(c1) sdk_ex non-c0 games identical {sum(same(b, x) for _, b, x in out)} / {len(out)}",
         bool(out) and all(same(b, x) for _, b, x in out)),
        (f"(d) sdk_ex net wins lost {net_lost(sx)} <= 0 (n {len(sx)})", bool(sx) and net_lost(sx) <= 0)]
    return report("B  c36_tdo c0 slice (vbroad3 x vb3c0_12)", ch)


def bat(n):
    """lab battery points of agent n, only if its provenance (agent, opponents, cells, ENGINE) matches the files now
    (battcheck.rows); a stale, missing or incomplete result -> None (check fails)."""
    import battcheck
    try:
        return battcheck.rows(n)[0]
    except (battcheck.Stale, OSError) as e:
        print(f"  battery {n}: {e}")
        return None


def verdict_C():
    P = P_of("lab/results/vbroad3.jsonl", "lab/archetypes/vbroad3.txt", "c37_hj", "lab/_chk/vb3s15.txt")
    if not P:
        return report("C  c37_hj nominate", [("no rows", False)])
    st = stats(P)
    sub = collections.defaultdict(list)
    for k, b, x in P:
        sub[k[0].replace(chr(92), "/").split("/")[2]].append(x["points"] - b["points"])
    worst = min((S.mean(v), p) for p, v in sub.items())
    sx, sxc = sx_of("c37_hj")
    bx, bb = bat("c37_hj"), bat(BASE)
    ch = [(f"n {st['n']} d {st['d']:+.3f} 95 % CI [{st['lo']:+.3f},{st['hi']:+.3f}]: lower > 0", st["lo"] > 0),
          (f"W {st['wx']} vs base {st['wb']}: not lower", st["wx"] >= st["wb"]),
          (f"HP diff/g {st['hp']:+.1f} >= -2", st["hp"] >= -2),
          (f"every sub-pool d >= -0.15 (" + ", ".join(f"{p} {S.mean(v):+.3f}" for p, v in sorted(sub.items())) + ")",
           worst[0] >= -0.15),
          (f"sdk_ex net wins lost {net_lost(sx)} <= 0 (n {len(sx)})", bool(sx) and net_lost(sx) <= 0),
          (f"lab battery {bx} >= dl2dn {bb}", bx is not None and bb is not None and bx >= bb),
          complete(P, "lab/archetypes/vbroad3.txt", "lab/_chk/vb3s15.txt"), sxc]
    return report("C  c37_hj nominate (vbroad3 x vb3s15)", ch)


def select():
    st = choose(verdict_A(), verdict_B(), verdict_C())
    json.dump(st, open(STATE, "w"), indent=1)
    print("SELECT", st)


TDV = {"c36_tdo": "c40_tdv", "c38_hjt": "c41_hjv", "c38n_hjt": "c41n_hjv", "c39_fx": "c41_fxv"}


def tdv():
    """cycle 40 (lab/R4_PLAN.md 11-13 23:50): adopt c40 in the B role, or replicate / revoke B. Only before go-time."""
    import datetime
    st = json.load(open(STATE))
    if datetime.datetime.now() >= datetime.datetime(2026, 11, 16, 17, 0) or os.path.exists("lab/results/r4final.go"):
        print("TDV skipped: past go-time (no change)")
        return
    args = ("lab/results/vbroad4.jsonl", "lab/archetypes/vbroad4.txt")
    T, V = P_of(*args, "c36_tdo", "lab/_chk/vb4c0_16.txt"), P_of(*args, "c40_tdv", "lab/_chk/vb4c0_16.txt")
    if len(T) < 2600 or len(V) < 2600:
        print(f"TDV: too few pairs (T {len(T)}, V {len(V)}): no change")
        return
    sT, sV = stats(T), stats(V)
    print(f"T c36_tdo: n {sT['n']} d {sT['d']:+.3f} [{sT['lo']:+.3f},{sT['hi']:+.3f}] W {sT['wx']}/{sT['wb']} HP {sT['hp']:+.1f}")
    sx = pairs("lab/results/sdk_ex.jsonl", "lab/archetypes/sdk_ex.txt", "c40_tdv", BASE)
    out = [p for p in sx if p[0][1] % 4 != 0]
    adopt = report("V c40_tdv c0 slice (vbroad4 x vb4c0_16)", slice_checks(sV) + [
        (f"sdk_ex non-c0 games identical {sum(same(b, x) for _, b, x in out)} / {len(out)}",
         bool(out) and all(same(b, x) for _, b, x in out)),
        (f"sdk_ex net wins lost {net_lost(sx)} <= 0 (n {len(sx)})", bool(sx) and net_lost(sx) <= 0),
        (f"d_V {sV['d']:+.3f} >= d_T {sT['d']:+.3f}", sV["d"] >= sT["d"])])
    rec = dict(adopt=adopt, dT=sT["d"], dV=sV["d"], before=st["primary"])
    if adopt and st["primary"] in TDV:
        st["primary"] = TDV[st["primary"]]
        if st.get("fx") in TDV:
            st["fx"] = TDV[st["fx"]]
    elif not adopt and st["B"] and sT["d"] <= 0:
        rec["B_revoked"] = True
        st.update(choose(st["A"], False, st["C"]))
    st["tdv"] = rec
    json.dump(st, open(STATE, "w"), indent=1)
    print("TDV", st)


def choose(A, B, C):
    if B and C:
        prim, mode = ("c38_hjt" if A else "c38n_hjt"), "full"
    elif C:
        prim, mode = ("c37_hj" if A else "c37n_hj"), "full"
    elif B:
        prim, mode = ("c39_fx" if A else "c36_tdo"), "ni"
    elif A:
        prim, mode = "c30_c2lo", "identical"   # == dl2dn on every test-2 game (c2 starts 7,297 / 7,599 ft)
    else:
        prim, mode = BASE, "none"
    fb = "c30_c2lo" if A and prim != "c30_c2lo" else BASE
    # ladder step 2 (lab/R4_PLAN.md 11-14 05:55): when a full-form bundle fails test 2 and B passed, the fix-only
    # variant gets the non-inferiority test before the fallback
    fx = ("c39_fx" if A else "c36_tdo") if B and mode == "full" else None
    return dict(A=A, B=B, C=C, primary=prim, mode=mode, fallback=fb, fx=fx)


def ic(cand):
    P = c42_cmp("lab/results/icx.jsonl", "lab/archetypes/sdk_ex.txt", "lab/_chk/icx16.txt", cand, BASE)
    lost = [k for k, b, x in P if b["tag"] == "W" and x["tag"] != "W"]
    ok = report(f"IC panel {cand} vs {BASE} (sdk_ex x icx16, both sides)",
                [(f"n {len(P)} net wins lost {net_lost(P)} <= 0 (lost {lost[:6]})", len(P) > 0 and net_lost(P) <= 0),
                 complete(P, "lab/archetypes/sdk_ex.txt", "lab/_chk/icx16.txt", sides=2)]) \
        if cand != BASE else True
    sys.exit(0 if ok else 1)


def test2ni(cand):
    P = c42_cmp("lab/results/r4_test2.jsonl", "lab/archetypes/test2.txt", "lab/_chk/t2s8.txt", cand, BASE)
    if not P:
        sys.exit("no test-2 pairs")
    st = stats(P)
    cell = collections.defaultdict(list)
    for k, b, x in P:
        cell[k[1] % 4].append(x["points"] - b["points"])
    worst = min((S.mean(v), c) for c, v in cell.items())
    sx, sxc = sx_of(cand)
    ok = report(f"TEST 2 non-inferiority {cand} vs {BASE}", [complete(P, "lab/archetypes/test2.txt", "lab/_chk/t2s8.txt"), sxc,
        (f"n {st['n']} d {st['d']:+.3f} >= 0", st["d"] >= 0),
        (f"95 % CI [{st['lo']:+.3f},{st['hi']:+.3f}]: lower >= -0.03", st["lo"] >= -0.03),
        (f"W {st['wx']} vs base {st['wb']}: not lower", st["wx"] >= st["wb"]),
        (f"HP diff/g {st['hp']:+.1f} >= -2", st["hp"] >= -2),
        (f"every cell d >= -0.25 (" + ", ".join(f"c{c} {S.mean(v):+.3f}" for c, v in sorted(cell.items())) + ")", worst[0] >= -0.25),
        (f"sdk_ex net wins lost {net_lost(sx)} <= 0 (n {len(sx)})", bool(sx) and net_lost(sx) <= 0)])
    sys.exit(0 if ok else 1)


def finalize(pick, deadline=None):
    """write the pick as my_agents/SUBMIT_r4_final.yaml (sweep bytes, LF, header line + agent_name replaced).
    11-14 15:20 (audit): the file is written even if the state file is missing or broken.
    11-14 19:10 (Codex, cycle 43): `deadline` is re-checked right before the replace; past it nothing changes (False)."""
    src = "my_agents/SUBMIT_r4_dl2dn.yaml" if pick == BASE else f"{SWEEP}/{pick}.yaml"
    lines = open(src, encoding="utf-8").read().replace(CRLF, LF).split(LF)
    assert lines[0].startswith("#") and lines[1].startswith("agent_name:")
    if pick != BASE:
        lines[0] = f"# R4 FINAL {pick} (lab/r2_tools/r4final.py; {lines[0].lstrip('# ')})"
        lines[1] = f"agent_name: R4_{pick}"
    # 11-14 16:10 (Codex): validate a temp file, then replace atomically (a bad source keeps the old submission)
    tmp = "my_agents/SUBMIT_r4_final.tmp.yaml"
    open(tmp, "w", encoding="utf-8", newline=LF).write(LF.join(lines))
    from aircombat.engine.factory import load_policy
    load_policy(tmp)
    import datetime
    if deadline and datetime.datetime.now() >= deadline:
        os.remove(tmp)
        print("FINALIZE: past the deadline, submission unchanged")
        return False
    os.replace(tmp, "my_agents/SUBMIT_r4_final.yaml")
    try:
        st = json.load(open(STATE))
    except (OSError, ValueError):
        st = {}
    st["final"] = pick
    json.dump(st, open(STATE, "w"), indent=1)
    print("FINAL", pick, "-> my_agents/SUBMIT_r4_final.yaml")
    return True


def psc():
    """post-selection check (lab/R4_PLAN.md 11-14 06:02): the final pick vs dl2dn on fresh vbroad5 x vb5s16 (v3.13.0).
    Measurement for the report; one guard: a pick whose d 95 % CI upper bound is < 0 (clearly worse on fresh data)
    is replaced by dl2dn. Only before 11-16 21:00 (the freeze)."""
    import datetime
    st = json.load(open(STATE))
    pick = st.get("final")
    if pick in (None, BASE):
        print("PSC: final pick is dl2dn (nothing to check)")
        return
    P = P_of("lab/results/vbroad5.jsonl", "lab/archetypes/vbroad5.txt", pick)
    if len(P) < 2600:  # 11-14 15:20 (audit): was 5000, unreachable (166 x 16 = 2,656 pairs)
        print(f"PSC: too few pairs ({len(P)}): no change")
        return
    s = stats(P)
    rec = dict(n=s["n"], d=s["d"], lo=s["lo"], hi=s["hi"], w=s["wx"], wb=s["wb"], hp=s["hp"])
    print(f"PSC {pick} vs {BASE}: n {s['n']} d {s['d']:+.3f} [{s['lo']:+.3f},{s['hi']:+.3f}] W {s['wx']} vs {s['wb']} "
          f"HP {s['hp']:+.1f}/g")
    if s["hi"] < 0 and datetime.datetime.now() < datetime.datetime(2026, 11, 16, 21, 0):
        rec["reverted"] = True
        st["psc"] = rec
        json.dump(st, open(STATE, "w"), indent=1)
        print("PSC: pick clearly worse on fresh data -> revert to dl2dn")
        finalize(BASE)
        return
    st["psc"] = rec
    json.dump(st, open(STATE, "w"), indent=1)
    print("PSC: pick kept")


C42 = {"c23_dl2dn": "c42_dl", "c30_c2lo": "c42_lo", "c36_tdo": "c42_tdo", "c39_fx": "c42_fx", "c40_tdv": "c42_tdv",
       "c41_fxv": "c42_fxv"}


def c42_pair():
    """(final pick, its cycle-42 twin) - the twin differs from the pick only in the c2 delay gate (mk_r4 --r4c42)."""
    pick = json.load(open(STATE)).get("final")
    return pick, C42.get(pick)


def c42_cmp(res, opplist, seedfile, cand, base):
    keep = seeds(seedfile)
    return [p for p in pairs(res, opplist, cand, base) if p[0][1] in keep]


def c42v():
    """cycle 42 validation (lab/R4_PLAN.md 11-14 15:40): twin vs pick on vbroad6 x c2v16 + sdk_ex + IC panel."""
    pick, cand = c42_pair()
    if not cand:
        print(f"C42V: no twin for final pick {pick}"); sys.exit(1)
    P = c42_cmp("lab/results/vbroad6.jsonl", "lab/archetypes/vbroad6.txt", "lab/_chk/c2v16.txt", cand, pick)
    sx, sxc = sx_of(cand, pick)
    out = [p for p in sx if p[0][1] % 4 != 2]
    icp = c42_cmp("lab/results/icx.jsonl", "lab/archetypes/sdk_ex.txt", "lab/_chk/icx16.txt", cand, pick)
    st = stats(P) if P else None
    ok = report(f"C42 V {cand} vs {pick} (vbroad6 x c2v16)", (slice_checks(st) if P else [("no rows", False)]) + [
        complete(P, "lab/archetypes/vbroad6.txt", "lab/_chk/c2v16.txt"), sxc,
        complete(icp, "lab/archetypes/sdk_ex.txt", "lab/_chk/icx16.txt", sides=2),
        (f"sdk_ex non-c2 games identical {sum(same(b, x) for _, b, x in out)} / {len(out)}",
         bool(out) and all(same(b, x) for _, b, x in out)),
        (f"sdk_ex net wins lost {net_lost(sx)} <= 0 (n {len(sx)})", bool(sx) and net_lost(sx) <= 0),
        (f"IC panel net wins lost {net_lost(icp)} <= 0 (n {len(icp)})", bool(icp) and net_lost(icp) <= 0)])
    s = json.load(open(STATE))
    s["c42"] = dict(pick=pick, cand=cand, V=st, v_pass=ok)
    json.dump(s, open(STATE, "w"), indent=1)
    sys.exit(0 if ok else 1)


def c42t():
    """cycle 42 one-shot test (lab/R4_PLAN.md 11-14 15:40): twin vs pick on vbroad7 x c2t16, non-inferiority form.
    PASS (after V PASS) and before the 11-16 21:00 freeze -> the twin becomes my_agents/SUBMIT_r4_final.yaml."""
    import datetime
    s = json.load(open(STATE))
    rec = s.get("c42") or {}
    pick, cand = c42_pair()
    if not (rec.get("v_pass") and rec.get("pick") == pick and rec.get("cand") == cand):
        print(f"C42T: validation not passed for the current pick {pick}: no change"); sys.exit(1)
    P = c42_cmp("lab/results/vbroad7.jsonl", "lab/archetypes/vbroad7.txt", "lab/_chk/c2t16.txt", cand, pick)
    st = stats(P) if P else None
    ch = [("no rows", False)] if not P else [
        (f"n {st['n']} d {st['d']:+.3f} >= 0", st["d"] >= 0),
        (f"95 % CI [{st['lo']:+.3f},{st['hi']:+.3f}]: lower >= -0.03", st["lo"] >= -0.03),
        (f"W {st['wx']} vs base {st['wb']}: not lower", st["wx"] >= st["wb"]),
        (f"HP diff/g {st['hp']:+.1f} >= -2", st["hp"] >= -2)]
    ok = report(f"C42 T {cand} vs {pick} (vbroad7 x c2t16, one shot)",
                ch + [complete(P, "lab/archetypes/vbroad7.txt", "lab/_chk/c2t16.txt")])
    late = datetime.datetime.now() >= datetime.datetime(2026, 11, 16, 21, 0)
    rec.update(T=st, t_pass=ok, adopted=bool(ok and not late))
    s["c42"] = rec
    json.dump(s, open(STATE, "w"), indent=1)
    if ok and late:
        print("C42T: PASS but past the 11-16 21:00 freeze: no change")
    elif ok:
        finalize(cand)
    sys.exit(0 if ok and not late else 1)


C43 = {"c36_tdo": "c43_tdo", "c40_tdv": "c43_tdo", "c39_fx": "c43_fx", "c41_fxv": "c43_fx",
       "c42_tdo": "c43_2tdo", "c42_tdv": "c43_2tdo", "c42_fx": "c43_2fx", "c42_fxv": "c43_2fx"}


def c43_pair():
    """(final pick, its cycle-43 twin) - the twin differs from the pick only in the c0 post-merge turn_down gate
    (mk_r4 --r4c43); dl2dn / c30_c2lo-family picks have no twin (no tdo latch to gate)."""
    pick = (json.load(open(STATE)) if os.path.exists(STATE) else {}).get("final")
    return pick, C43.get(pick)


def c43():
    """cycle 43 single-stage test (lab/R4_PLAN.md 11-14 19:00): twin vs pick on vbroad8 x c0x16 + sdk_ex + IC panel.
    PASS before the 11-16 21:00 freeze -> the twin becomes my_agents/SUBMIT_r4_final.yaml."""
    import datetime, hashlib
    freeze = datetime.datetime(2026, 11, 16, 21, 0)
    pick, cand = c43_pair()
    if not cand:
        print(f"C43: no twin for final pick {pick}"); sys.exit(1)
    # 11-14 19:10 (Codex): the pre-registered set is pinned by content (332 opponents x 16 c0 seeds), so a shortened
    # manifest cannot shrink the panel that complete() expects
    pin = {"lab/archetypes/vbroad8.txt": "b56e85e7f5567fe276ce8d64cfa1a802d431be5a",
           "lab/_chk/c0x16.txt": "7a4f4938c411cc48d968d14d1e6ea6cc037c9a09", **PANEL_PIN}
    pinned = pins_ok(pin)
    P = c42_cmp("lab/results/vbroad8.jsonl", "lab/archetypes/vbroad8.txt", "lab/_chk/c0x16.txt", cand, pick)
    sx, sxc = sx_of(cand, pick)
    out = [p for p in sx if p[0][1] % 4 != 0]
    icp = c42_cmp("lab/results/icx.jsonl", "lab/archetypes/sdk_ex.txt", "lab/_chk/icx16.txt", cand, pick)
    st = stats(P) if P else None
    ok = report(f"C43 {cand} vs {pick} (vbroad8 x c0x16, one shot)", (slice_checks(st) if P else [("no rows", False)]) + [
        ("set + panel files = the pre-registered vbroad8 / c0x16 / sdk_ex / sx8 / icx16 (sha1)", pinned),
        complete(P, "lab/archetypes/vbroad8.txt", "lab/_chk/c0x16.txt"), sxc,
        complete(icp, "lab/archetypes/sdk_ex.txt", "lab/_chk/icx16.txt", sides=2),
        exact(P, "lab/archetypes/vbroad8.txt", "lab/_chk/c0x16.txt"), exact(sx, "lab/archetypes/sdk_ex.txt", "lab/_chk/sx8.txt"),
        exact(icp, "lab/archetypes/sdk_ex.txt", "lab/_chk/icx16.txt", both=True),
        (f"sdk_ex non-c0 games identical {sum(same(b, x) for _, b, x in out)} / {len(out)}",
         bool(out) and all(same(b, x) for _, b, x in out)),
        (f"sdk_ex net wins lost {net_lost(sx)} <= 0 (n {len(sx)})", bool(sx) and net_lost(sx) <= 0),
        (f"IC panel net wins lost {net_lost(icp)} <= 0 (n {len(icp)})", bool(icp) and net_lost(icp) <= 0)])
    late = datetime.datetime.now() >= freeze
    if ok and late:
        print("C43: PASS but past the 11-16 21:00 freeze: no change")
    done = bool(ok and not late and finalize(cand, deadline=freeze))   # 11-14 19:10 (Codex): adopted only once replaced
    s = json.load(open(STATE))
    s["c43"] = dict(pick=pick, cand=cand, S=st, ok=ok, adopted=done)
    json.dump(s, open(STATE, "w"), indent=1)
    sys.exit(0 if done else 1)


PANEL_PIN = {"lab/archetypes/sdk_ex.txt": "9a2c795af0bd0544812379269598362b9fa342c5",
             "lab/_chk/sx8.txt": "a94fac186e80598ad159484997c2d6a527485bf3",
             "lab/_chk/icx16.txt": "034df40ad07836c4ed8dcdb148c9657677617fc5"}


def pins_ok(pin):
    """11-14 20:25 (Codex, cycle 44): set and safety-panel manifests pinned by content (sha1)."""
    import hashlib
    return all(os.path.exists(f) and hashlib.sha1(open(f, "rb").read()).hexdigest() == h for f, h in pin.items())


def exact(P, opplist, seedfile, both=False):
    """11-14 20:25 (Codex, cycle 44): the exact league schedule (league.plan) - every opponent x seed, the side by
    seed-file index parity (both sides for --both panels); nothing missing, nothing extra."""
    from rulev2 import opps
    S = [int(l.split("#")[0]) for l in open(seedfile) if l.split("#")[0].strip()]
    want = {(o, s, sd) for o in opps(opplist) for i, s in enumerate(S)
            for sd in (("blue", "red") if both else ("blue",) if i % 2 == 0 else ("red",))}
    got = {k for k, _, _ in P}
    return (f"exact schedule {os.path.basename(seedfile)}: {len(got & want)} / {len(want)} keys, {len(got - want)} extra",
            bool(want) and got == want)


C44 = {"c23_dl2dn": "c44_dl", "c36_tdo": "c44_tdo", "c40_tdv": "c44_tdv", "c43_tdo": "c44_tdf",
       "c42_dl": "c44_2dl", "c42_tdo": "c44_2tdo", "c42_tdv": "c44_2tdv", "c43_2tdo": "c44_2tdf"}


def c44_pair():
    """(final pick, its cycle-44 twin) - the twin differs from the pick only in the c2 delay gate (no extend-first
    delay below 6,200 ft start altitude, mk_r4 --r4c44)."""
    pick = (json.load(open(STATE)) if os.path.exists(STATE) else {}).get("final")
    return pick, C44.get(pick)


def lo62(s):
    """c44's trigger: a c2 start below 6,200 ft."""
    from aircombat.engine.scenarios import initial_conditions
    return s % 4 == 2 and initial_conditions("back_to_back", seed=s)["blue"]["alt"] < 6200


def c44():
    """cycle 44 single-stage test (lab/R4_PLAN.md 11-14 20:10): twin vs pick on vbroad10 x c2lo16 (all trigger
    starts) + sdk_ex + IC panel. PASS before the 11-16 21:00 freeze -> the twin becomes SUBMIT_r4_final.yaml."""
    import datetime, hashlib
    freeze = datetime.datetime(2026, 11, 16, 21, 0)
    pick, cand = c44_pair()
    if not cand:
        print(f"C44: no twin for final pick {pick}"); sys.exit(1)
    pin = {"lab/archetypes/vbroad10.txt": "d1450e06b0aee0b31b62bcda81a81ef2f4f91336",
           "lab/_chk/c2lo16.txt": "e17a50b19698ac2e87d0d0e12a9f0af9ef77a229",
           "lab/_chk/c2b8.txt": "cfeec839c9eb2316d0fded50c489f5b90c58e30b", **PANEL_PIN}
    pinned = pins_ok(pin)
    P = c42_cmp("lab/results/vbroad10.jsonl", "lab/archetypes/vbroad10.txt", "lab/_chk/c2lo16.txt", cand, pick)
    sx, sxc = sx_of(cand, pick)
    out = [p for p in sx if not lo62(p[0][1])]
    icp = c42_cmp("lab/results/icx.jsonl", "lab/archetypes/sdk_ex.txt", "lab/_chk/icx16.txt", cand, pick)
    ico = [p for p in icp if not lo62(p[0][1])]
    # 11-14 20:25 (Codex): boundary panel (c2 starts 6,200-6,400 ft x sdk_ex) - the gate reads the current altitude
    bp = c42_cmp("lab/results/c2b.jsonl", "lab/archetypes/sdk_ex.txt", "lab/_chk/c2b8.txt", cand, pick)
    st = stats(P) if P else None
    ok = report(f"C44 {cand} vs {pick} (vbroad10 x c2lo16, one shot)", (slice_checks(st) if P else [("no rows", False)]) + [
        ("set + panel files = the pre-registered vbroad10 / c2lo16 / c2b8 / sdk_ex / sx8 / icx16 (sha1)", pinned),
        complete(P, "lab/archetypes/vbroad10.txt", "lab/_chk/c2lo16.txt"), sxc,
        complete(icp, "lab/archetypes/sdk_ex.txt", "lab/_chk/icx16.txt", sides=2),
        exact(P, "lab/archetypes/vbroad10.txt", "lab/_chk/c2lo16.txt"), exact(sx, "lab/archetypes/sdk_ex.txt", "lab/_chk/sx8.txt"),
        exact(icp, "lab/archetypes/sdk_ex.txt", "lab/_chk/icx16.txt", both=True),
        exact(bp, "lab/archetypes/sdk_ex.txt", "lab/_chk/c2b8.txt"),
        (f"sdk_ex + IC non-trigger games identical {sum(same(b, x) for _, b, x in out + ico)} / {len(out + ico)}",
         bool(out) and bool(ico) and all(same(b, x) for _, b, x in out + ico)),
        (f"boundary panel (6,200-6,400 ft) games identical {sum(same(b, x) for _, b, x in bp)} / {len(bp)}",
         bool(bp) and all(same(b, x) for _, b, x in bp)),
        (f"sdk_ex net wins lost {net_lost(sx)} <= 0 (n {len(sx)})", bool(sx) and net_lost(sx) <= 0),
        (f"IC panel net wins lost {net_lost(icp)} <= 0 (n {len(icp)})", bool(icp) and net_lost(icp) <= 0)])
    late = datetime.datetime.now() >= freeze
    if ok and late:
        print("C44: PASS but past the 11-16 21:00 freeze: no change")
    done = bool(ok and not late and finalize(cand, deadline=freeze))
    s = json.load(open(STATE))
    s["c44"] = dict(pick=pick, cand=cand, S=st, ok=ok, adopted=done)
    json.dump(s, open(STATE, "w"), indent=1)
    sys.exit(0 if done else 1)


C45_PIN = {"lab/archetypes/test3.txt": "38ee449ebae22d9ee2a6040fbdb285cc7fd7364e",
           "lab/_chk/c2s45.txt": "5117d3fcad3cfdf9a25c60b0dbeecf249274e914",
           "lab/_chk/c2b8.txt": "cfeec839c9eb2316d0fded50c489f5b90c58e30b", **PANEL_PIN}
C45_FB = {"c44_2dl": "c44_dl"}  # both c2 changes adopted -> the c44-only twin is the one blind-tested fallback


def c45_checks(cand):
    """cycle 45 blind check (lab/R4_PLAN.md 11-15): cand vs dl2dn on test3 x c2s45 (fresh non-lineage pool, the test 2
    recipe) - non-inferiority in EACH start band (< 6,200 ft = c44 trigger, >= 6,200 ft = c42 only) so a gain in one
    band cannot hide a loss in the other: d >= 0, 95 % CI lower >= -0.03, W not lower, HP >= -2; + sdk_ex net wins
    lost <= 0; set files pinned, exact schedule."""
    P = c42_cmp("lab/results/test3.jsonl", "lab/archetypes/test3.txt", "lab/_chk/c2s45.txt", cand, BASE)
    sx, sxc = sx_of(cand)
    out = [("set + panel files = the pre-registered test3 / c2s45 / c2b8 / sdk_ex / sx8 / icx16 (sha1)", pins_ok(C45_PIN)),
           complete(P, "lab/archetypes/test3.txt", "lab/_chk/c2s45.txt"), exact(P, "lab/archetypes/test3.txt", "lab/_chk/c2s45.txt"),
           sxc, exact(sx, "lab/archetypes/sdk_ex.txt", "lab/_chk/sx8.txt"),
           (f"sdk_ex net wins lost {net_lost(sx)} <= 0 (n {len(sx)})", bool(sx) and net_lost(sx) <= 0)]
    S45 = {}
    for band, sel in (("lo", lo62), ("hi", lambda s: not lo62(s))):
        Q = [p for p in P if sel(p[0][1])]
        if not Q:
            out.append((f"band {band}: no pairs", False)); continue
        st = stats(Q); S45[band] = st
        out += [(f"{band} n {st['n']} d {st['d']:+.3f} >= 0", st["d"] >= 0),
                (f"{band} 95 % CI [{st['lo']:+.3f},{st['hi']:+.3f}]: lower >= -0.03", st["lo"] >= -0.03),
                (f"{band} W {st['wx']} vs base {st['wb']}: not lower", st["wx"] >= st["wb"]),
                (f"{band} HP diff/g {st['hp']:+.1f} >= -2", st["hp"] >= -2)]
    return out, S45


def c45_save(key, rec):
    s = json.load(open(STATE)) if os.path.exists(STATE) else {}
    s[key] = rec
    json.dump(s, open(STATE, "w"), indent=1)


def c45():
    """stage 1: the final pick. PASS -> kept (exit 0). FAIL -> exit 3 if it has a C45_FB fallback (chain runs stage 2,
    no change yet), else dl2dn becomes SUBMIT_r4_final.yaml before the freeze (exit 1). Pick dl2dn -> nothing (exit 0)."""
    import datetime
    freeze = datetime.datetime(2026, 11, 16, 21, 0)
    pick = (json.load(open(STATE)) if os.path.exists(STATE) else {}).get("final")
    if pick in (None, BASE):
        print(f"C45: final pick {pick}: nothing to check"); sys.exit(0)
    checks, S45 = c45_checks(pick)
    ok = report(f"C45 blind check {pick} vs {BASE} (test3 x c2s45)", checks)
    fb = C45_FB.get(pick)
    c45_save("c45", dict(pick=pick, S=S45, ok=ok, fallback=fb if not ok else None))
    if ok:
        sys.exit(0)
    if fb:
        print(f"C45: FAIL -> stage 2 tests the fallback {fb}"); sys.exit(3)
    done = finalize(BASE, deadline=freeze)
    print("C45: FAIL ->", "dl2dn" if done else "past the freeze, submission unchanged"); sys.exit(1)


def c45fb():
    """stage 2 (only after a stage-1 FAIL of c44_2dl): c44_dl must pass the same blind check and play exactly like
    dl2dn off its trigger (sdk_ex + IC non-lo62 games, boundary panel c2b8) -> SUBMIT = c44_dl; else dl2dn."""
    import datetime
    freeze = datetime.datetime(2026, 11, 16, 21, 0)
    s = json.load(open(STATE))
    fb = (s.get("c45") or {}).get("fallback")
    if s.get("final") not in C45_FB or fb != C45_FB[s["final"]]:
        print(f"C45FB: no pending fallback (final {s.get('final')}, c45 {s.get('c45')})"); sys.exit(1)
    checks, S45 = c45_checks(fb)
    sx = c42_cmp("lab/results/sdk_ex.jsonl", "lab/archetypes/sdk_ex.txt", "lab/_chk/sx8.txt", fb, BASE)
    icp = c42_cmp("lab/results/icx.jsonl", "lab/archetypes/sdk_ex.txt", "lab/_chk/icx16.txt", fb, BASE)
    bp = c42_cmp("lab/results/c2b.jsonl", "lab/archetypes/sdk_ex.txt", "lab/_chk/c2b8.txt", fb, BASE)
    off = [p for p in sx + icp if not lo62(p[0][1])]
    checks += [complete(icp, "lab/archetypes/sdk_ex.txt", "lab/_chk/icx16.txt", sides=2),
               exact(icp, "lab/archetypes/sdk_ex.txt", "lab/_chk/icx16.txt", both=True),
               exact(bp, "lab/archetypes/sdk_ex.txt", "lab/_chk/c2b8.txt"),
               (f"sdk_ex + IC non-trigger games identical to dl2dn {sum(same(b, x) for _, b, x in off)} / {len(off)}",
                bool(off) and all(same(b, x) for _, b, x in off)),
               (f"boundary panel games identical to dl2dn {sum(same(b, x) for _, b, x in bp)} / {len(bp)}",
                bool(bp) and all(same(b, x) for _, b, x in bp)),
               (f"IC panel net wins lost {net_lost(icp)} <= 0 (n {len(icp)})", bool(icp) and net_lost(icp) <= 0)]
    ok = report(f"C45 stage 2 blind check {fb} vs {BASE} (test3 x c2s45)", checks)
    done = finalize(fb if ok else BASE, deadline=freeze)
    c45_save("c45fb", dict(cand=fb, S=S45, ok=ok, final=(fb if ok else BASE) if done else None))
    print("C45FB:", (fb if ok else "dl2dn") if done else "past the freeze, submission unchanged")
    sys.exit(0 if ok and done else 1)


if __name__ == "__main__":
    os.chdir(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
    sys.path.insert(0, os.getcwd())
    cmd = sys.argv[1]
    if cmd == "select":
        select()
    if cmd == "tdv":
        tdv()
    if cmd == "finalize":
        finalize(sys.argv[2])
    if cmd == "get":
        print(json.load(open(STATE)).get(sys.argv[2]))
    if cmd == "ic":
        ic(sys.argv[2])
    if cmd == "test2ni":
        test2ni(sys.argv[2])
    if cmd == "psc":
        psc()
    if cmd == "c42v":
        c42v()
    if cmd == "c42t":
        c42t()
    if cmd == "c42cand":
        print(c42_pair()[1])
    if cmd == "c43":
        c43()
    if cmd == "c43cand":
        print(c43_pair()[1])
    if cmd == "c44":
        c44()
    if cmd == "c44cand":
        print(c44_pair()[1])
    if cmd == "c45":
        c45()
    if cmd == "c45fb":
        c45fb()
