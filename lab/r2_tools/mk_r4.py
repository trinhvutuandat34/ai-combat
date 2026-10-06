"""Build round-2 candidates from ApexV17 by inserting branches (my_agents/_sweep/r4/<name>.yaml, git-ignored).

  python lab/r2_tools/mk_r4.py --all     # rebuilds every candidate the screens and job chains use, by name

Every candidate is a deterministic function of my_agents/SUBMIT_apex_v17.yaml, so a clean checkout reproduces the
exact files (run --all before any lab/r2_tools/chain*.ps1). ApexV18 = y29 (my_agents/SUBMIT_apex_v18.yaml).
"""
import copy, os, sys, yaml
ROOT = r"D:\ai-combat-sdk2"
sys.path.insert(0, ROOT)
OUT = os.path.join(ROOT, "my_agents", "_sweep", "r4")
BASE = yaml.safe_load(open(os.path.join(ROOT, "my_agents", "SUBMIT_apex_v17.yaml"), encoding="utf-8"))


def C(name, **kw):
    return {"condition": dict(name=name, **kw)} if kw else {"condition": name}


def NOT(c):
    return {"inverter": c}


def seq(*items, action):
    return {"sequence": [*items, {"action": action}]}


def anyof(*items):
    return {"selector": list(items)}


def idx(tree, name):
    for i, n in enumerate(tree["selector"]):
        if f"name: {name}\n" in yaml.safe_dump(n):
            return i
    raise KeyError(name)


def build(name, before=None, after=None, branches=(), drop=()):
    """Insert branches before the node named `before` (or after `after`)."""
    t = copy.deepcopy(BASE)
    for d in drop:
        del t["selector"][idx(t, d)]
    for spec, br in branches:
        pos, ref = spec
        i = idx(t, ref) + (1 if pos == "after" else 0)
        t["selector"][i:i] = br
    t["agent_name"] = f"R4_{name}"
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name + ".yaml")
    with open(p, "w", encoding="utf-8") as f:
        f.write(f"# round-2 candidate {name} (ApexV17 + branches) - scratchpad mk_r4.py\n")
        yaml.safe_dump(t, f, sort_keys=False)
    from aircombat.engine.factory import load_policy
    load_policy(p)
    return p


# ---- offense: rundown on a running defender ----
def rd_chase(gate, rng_in=3000, aspect=60):
    conds = [C("behind_foe", aspect_deg=aspect), NOT(C("merged", range_ft=rng_in))]
    if gate == "fast50":
        conds.append(C("foe_faster", min_kt=-50))
    elif gate == "fast30":
        conds.append(C("foe_faster", min_kt=-30))
    elif gate == "noclose":
        conds.append(NOT(C("closing", min_fps=100)))
    elif gate == "either":
        conds.append(anyof(C("foe_faster", min_kt=-50), NOT(C("closing", min_fps=100))))
    elif gate == "always":
        pass
    return [seq(*conds, action=dict(pursuit="rundown", g_burst=1.0, g_full_ata_deg=20, name="rd_chase"))]


def rd_gun(gate="fast30"):
    g = C("foe_faster", min_kt=-30) if gate == "fast30" else C("foe_faster", min_kt=0)
    return [seq(C("in_gun_envelope", range_ft=3000, ata_deg=30), g,
                action=dict(pursuit="rundown", g_burst=1.0, g_full_ata_deg=20, name="rd_gun"))]


# ---- defense: extend away while the threat is behind and outside the merge gate ----
def ext_esc(r_in=4000, r_out=None, aim=0):
    conds = [C("is_defensive", aspect_deg=120), C("nose_far", ata_deg=120), NOT(C("merged", range_ft=r_in))]
    if r_out:
        conds.insert(2, C("merged", range_ft=r_out))
    a = dict(pursuit="extend", name="ext_escape")
    if aim:
        a["aim_above_ft"] = aim
    return [seq(*conds, action=a)]


def reverse(r_out, dur=8.0):
    return [{"commit": {"name": "reverse_in", "duration_s": dur, "cooldown_s": 0.0, "child": seq(
        C("is_defensive", aspect_deg=120), C("nose_far", ata_deg=120), NOT(C("merged", range_ft=r_out)),
        action=dict(pursuit="lead", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=0, name="reverse_in"))}}]


def gen1():
    made = []
    for g in ("fast50", "noclose", "either", "always"):
        made.append(build(f"o_{g}", branches=[(("before", "gun_track"), rd_chase(g))]))
        made.append(build(f"o_{g}_gun", branches=[(("before", "gun_track"), rd_gun() + rd_chase(g))]))
    made.append(build("o_always4k", branches=[(("before", "gun_track"), rd_chase("always", 4000))]))
    for r in (4000, 6000):
        made.append(build(f"d_ext{r // 1000}k", branches=[(("before", "def_break_lag"), ext_esc(r))]))
    for ro in (12000, 18000):
        made.append(build(f"d_ext4k_rev{ro // 1000}k",
                          branches=[(("before", "def_break_lag"), reverse(ro) + ext_esc(4000, ro))]))
    made.append(build("d_ext4k_up", branches=[(("before", "def_break_lag"), ext_esc(4000, aim=2000))]))
    return made


def more_def():
    out = []
    for ro in (9000, 10000, 14000):
        out.append(build(f"d_ext4k_rev{ro // 1000}k",
                         branches=[(("before", "def_break_lag"), reverse(ro) + ext_esc(4000, ro))]))
    for ri in (3000, 5000):
        out.append(build(f"d_ext{ri // 1000}k_rev12k",
                         branches=[(("before", "def_break_lag"), reverse(12000) + ext_esc(ri, 12000))]))
    return out


def set_deck(t, lookahead):
    for n in t["selector"]:
        if "commit" in n and n["commit"]["name"] == "deck_guard":
            n["commit"]["child"]["sequence"][0]["condition"]["lookahead_s"] = lookahead


def build2(name, branches, deck=None, base=None):
    global BASE
    keep = BASE
    if base:
        BASE = yaml.safe_load(open(base, encoding="utf-8"))
    try:
        p = build(name, branches=branches)
    finally:
        BASE = keep
    if deck:
        t = yaml.safe_load(open(p, encoding="utf-8"))
        set_deck(t, deck)
        with open(p, "w", encoding="utf-8") as f:
            f.write(f"# round-2 candidate {name} - scratchpad mk_r4.py\n")
            yaml.safe_dump(t, f, sort_keys=False)
        from aircombat.engine.factory import load_policy
        load_policy(p)
    return p


def ext2(r_in=4000, r_out=12000, aim=1500, abort_ab=True):
    conds = [C("is_defensive", aspect_deg=120), C("nose_far", ata_deg=120), C("merged", range_ft=r_out),
             NOT(C("merged", range_ft=r_in))]
    if abort_ab:   # attacker kept pace with our AB -> it is on AB too; stop running, break instead
        conds.append(NOT({"sequence": [C("above_fighting_speed", kcas=520), C("foe_faster", min_kt=-40)]}))
    return [seq(*conds, action=dict(pursuit="extend", aim_above_ft=aim, name="ext_escape"))]


def rev2(r_out=12000, pursuit="lead", aim=2000, dur=8.0):
    a = dict(pursuit=pursuit, g_burst=1.0, g_full_ata_deg=20, aim_above_ft=aim, name="reverse_in")
    return [{"commit": {"name": "reverse_in", "duration_s": dur, "cooldown_s": 0.0, "child": seq(
        C("is_defensive", aspect_deg=120), C("nose_far", ata_deg=120), NOT(C("merged", range_ft=r_out)), action=a)}}]


def gen2():
    out = []
    B = ("before", "def_break_lag")
    out.append(build2("d_c1", [(B, rev2() + ext2())], deck=4.0))
    out.append(build2("d_c2", [(B, rev2() + ext2(abort_ab=False))], deck=4.0))
    out.append(build2("d_c3", [(B, rev2(10000) + ext2(r_out=10000))], deck=4.0))
    out.append(build2("d_c4", [(B, rev2(pursuit="pure") + ext2())], deck=4.0))
    out.append(build2("d_c5", [(B, rev2(aim=0) + ext2(aim=0))], deck=4.0))
    out.append(build2("v17_deck4", [], deck=4.0))
    return out


def gen3():
    out = []
    B = ("before", "def_break_lag")
    out.append(build2("d_c6", [(B, rev2(9000, aim=0) + ext2(r_out=9000, aim=0))], deck=4.0))
    out.append(build2("d_c7", [(B, rev2(12000, aim=-1500) + ext2(aim=0))], deck=4.0))
    out.append(build2("d_c8", [(B, rev2(12000, pursuit="pure", aim=0, dur=4.0) + ext2(aim=0))], deck=4.0))
    out.append(build2("d_c9", [(B, rev2(12000, pursuit="lag", aim=0) + ext2(aim=0))], deck=4.0))
    out.append(build2("d_c10", [(B, rev2(16000, aim=0) + ext2(r_out=16000, aim=0))], deck=4.0))
    return out


def gen4():
    out = []
    B = ("before", "def_break_lag")
    out.append(build2("d_c11", [(B, rev2(14000, aim=0) + ext2(r_out=14000, aim=0))], deck=4.0))
    out.append(build2("d_c12", [(B, rev2(12000, aim=0) + ext2(aim=-1000))], deck=4.0))
    out.append(build2("d_c13", [(B, rev2(12000, aim=0) + ext2(aim=0, abort_ab=False))], deck=4.0))
    out.append(build2("d_c14", [(B, rev2(12000, aim=0, dur=5.0) + ext2(aim=0))], deck=4.0))
    out.append(build2("d_c15", [(B, rev2(12000, aim=0) + ext2(aim=0))], deck=None))   # c5 with V17 deck 2.5 s
    out.append(build2("d_c16", [(B, rev2(11000, aim=-800) + ext2(r_out=11000, aim=0))], deck=4.0))
    return out


def gen5():
    out = []
    B = ("before", "def_break_lag")
    for ro in (20000, 24000):
        out.append(build2(f"d_r{ro // 1000}", [(B, rev2(ro, aim=0) + ext2(r_out=ro, aim=0))], deck=4.0))
    out.append(build2("d_r16p", [(B, rev2(16000, pursuit="pure", aim=0, dur=4.0) + ext2(r_out=16000, aim=0))], deck=4.0))
    out.append(build2("d_r16na", [(B, rev2(16000, aim=0) + ext2(r_out=16000, aim=0, abort_ab=False))], deck=4.0))
    out.append(build2("d_r16d25", [(B, rev2(16000, aim=0) + ext2(r_out=16000, aim=0))], deck=None))
    return out


def combo(name, ro=16000, rev_pursuit="lead", rev_dur=8.0, ext_aim=0, abort_ab=True, deck=4.0, rd_in=3000):
    B = ("before", "def_break_lag")
    G = ("before", "gun_track")
    return build2(name, [(B, rev2(ro, pursuit=rev_pursuit, aim=0, dur=rev_dur) + ext2(r_out=ro, aim=ext_aim, abort_ab=abort_ab)),
                         (G, rd_chase("always", rd_in))], deck=deck)


def combo2(name, ro=16000, rev_pursuit="lead", rev_aim=0, rev_dur=8.0, ext_aim=0, abort_ab=True, deck=None, rd_in=3000):
    B = ("before", "def_break_lag")
    G = ("before", "gun_track")
    return build2(name, [(B, rev2(ro, pursuit=rev_pursuit, aim=rev_aim, dur=rev_dur) + ext2(r_out=ro, aim=ext_aim, abort_ab=abort_ab)),
                         (G, rd_chase("always", rd_in))], deck=deck)


def gen6():
    out = [combo2("x_a500", rev_aim=500), combo2("x_a1000", rev_aim=1000), combo2("x_a1500", rev_aim=1500),
           combo2("x_am800", rev_aim=-800), combo2("x_p1000", rev_pursuit="pure", rev_aim=1000, rev_dur=4.0)]
    return out


def fast_deck(look=5.0, kcas=520):
    """Second deck guard for high-speed dives only (V17's 2.5 s lookahead is too short above ~600 kt)."""
    return [{"commit": {"name": "fast_deck_guard", "duration_s": 3.0, "cooldown_s": 0.0, "child": seq(
        C("low_altitude", floor_ft=3500, lookahead_s=look), C("above_fighting_speed", kcas=kcas),
        action=dict(pursuit="pure", g_burst=0.8, aim_above_ft=4000, name="recover_fast_dive"))}}]


def rd_chase2(aim=0, rng_in=3000):
    a = dict(pursuit="rundown", g_burst=1.0, g_full_ata_deg=20, name="rd_chase")
    if aim:
        a["aim_above_ft"] = aim
    return [seq(C("behind_foe", aspect_deg=60), NOT(C("merged", range_ft=rng_in)), action=a)]


def rd_gun2():
    return [seq(C("in_gun_envelope", range_ft=3000, ata_deg=30), C("foe_faster", min_kt=-60),
                action=dict(pursuit="rundown", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=0, name="rd_gun"))]


def y(name, ext_aim=0, r_in=4000, rd_aim=0, rdgun=False, rev_aim=0, fd=True, ro=16000):
    B = ("before", "def_break_lag")
    G = ("before", "gun_track")
    br = [(("after", "deck_guard"), fast_deck())] if fd else []
    br += [(B, rev2(ro, aim=rev_aim) + ext2(r_in=r_in, r_out=ro, aim=ext_aim)),
           (G, (rd_gun2() if rdgun else []) + rd_chase2(rd_aim))]
    return build2(name, br)


def gen7():
    return [y("y1"), y("y2", ext_aim=1000), y("y3", r_in=5500), y("y4", rd_aim=1000, rdgun=True),
            y("y5", ext_aim=1000, r_in=5500, rd_aim=1000, rdgun=True),
            y("y6", ext_aim=1000, r_in=5500, rd_aim=1000, rdgun=True, rev_aim=500)]


def gen8():
    out = []
    for ea in (3000, 5000):
        for ro in (12000, 16000):
            out.append(y(f"z_e{ea // 1000}k_r{ro // 1000}", ext_aim=ea, ro=ro))
    return out


def ext3(r_in=4000, r_out=16000, aim=1000, close_fps=None, close_rng=5500):
    conds = [C("is_defensive", aspect_deg=120), C("nose_far", ata_deg=120), C("merged", range_ft=r_out),
             NOT(C("merged", range_ft=r_in)),
             NOT({"sequence": [C("above_fighting_speed", kcas=520), C("foe_faster", min_kt=-40)]})]
    if close_fps:   # attacker still closing fast inside close_rng after we started running -> it is on AB: break instead
        conds.append(NOT({"sequence": [C("closing", min_fps=close_fps), C("merged", range_ft=close_rng)]}))
    return [seq(*conds, action=dict(pursuit="extend", aim_above_ft=aim, name="ext_escape"))]


def w(name, ext_aim=1000, ro=16000, close_fps=None, close_rng=5500, rev_aim=0, rd_aim=1000):
    B = ("before", "def_break_lag")
    G = ("before", "gun_track")
    br = [(("after", "deck_guard"), fast_deck()),
          (B, rev2(ro, aim=rev_aim) + ext3(r_out=ro, aim=ext_aim, close_fps=close_fps, close_rng=close_rng)),
          (G, rd_gun2() + rd_chase2(rd_aim))]
    return build2(name, br)


def gen9():
    return [w("y7"), w("y8", close_fps=150), w("y9", close_fps=200, close_rng=6000),
            w("y10", ext_aim=3000), w("y11", ext_aim=3000, close_fps=150), w("y12", ext_aim=2000, close_fps=150)]


def rev3(r_out=16000, pursuit="lead", aim=0, dur=8.0, burst=1.0):
    a = dict(pursuit=pursuit, g_burst=burst, g_full_ata_deg=20, aim_above_ft=aim, name="reverse_in")
    return [{"commit": {"name": "reverse_in", "duration_s": dur, "cooldown_s": 0.0, "child": seq(
        C("is_defensive", aspect_deg=120), C("nose_far", ata_deg=120), NOT(C("merged", range_ft=r_out)), action=a)}}]


def v(name, ext_aim=1000, rev_aim=0, burst=1.0, dur=8.0, ro=16000):
    B = ("before", "def_break_lag")
    G = ("before", "gun_track")
    br = [(("after", "deck_guard"), fast_deck()),
          (B, rev3(ro, aim=rev_aim, burst=burst, dur=dur) + ext3(r_out=ro, aim=ext_aim)),
          (G, rd_gun2() + rd_chase2(1000))]
    return build2(name, br)


def gen10():
    out = []
    for ea, ra in ((1000, 1000), (1000, 2000), (1000, 3000), (3000, 1000), (3000, 2000), (3000, 3000), (5000, 2000)):
        out.append(v(f"g_e{ea // 1000}_r{ra // 1000}", ext_aim=ea, rev_aim=ra))
    out.append(v("g_e1_r2_b5", ext_aim=1000, rev_aim=2000, burst=0.5))
    out.append(v("g_e1_r2_d5", ext_aim=1000, rev_aim=2000, dur=5.0))
    return out


def rd_far(aim=4000, rng=7000):
    return [seq(C("behind_foe", aspect_deg=60), NOT(C("merged", range_ft=rng)),
                action=dict(pursuit="rundown", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=aim, name="rd_far"))]


def u(name, ext_aim=1000, ro=16000, close_fps=150, close_rng=5500, rev_aim=0, rev_burst=1.0, rev_dur=8.0,
      far=None, far_rng=7000, rd_aim=1000):
    B = ("before", "def_break_lag")
    G = ("before", "gun_track")
    br = [(("after", "deck_guard"), fast_deck()),
          (B, rev3(ro, aim=rev_aim, burst=rev_burst, dur=rev_dur) + ext3(r_out=ro, aim=ext_aim, close_fps=close_fps, close_rng=close_rng)),
          (G, rd_gun2() + (rd_far(far, far_rng) if far else []) + rd_chase2(rd_aim))]
    return build2(name, br)


def gen11():
    return [u("u_far4", far=4000), u("u_far3_r9", far=3000, far_rng=9000), u("u_c45", close_rng=4500),
            u("u_c65", close_rng=6500), u("u_f100", close_fps=100)]


def break_into(dur=4.0, aim=-800, gf=72, close_fps=150, close_rng=5500):
    return [{"commit": {"name": "break_into", "duration_s": dur, "cooldown_s": 0.0, "child": seq(
        C("is_defensive", aspect_deg=120), C("nose_far", ata_deg=120), C("closing", min_fps=close_fps),
        C("merged", range_ft=close_rng),
        action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=gf, aim_above_ft=aim, name="break_into"))}}]


def b(name, dur=4.0, aim=-800, gf=72, ext_aim=1000):
    B = ("before", "def_break_lag")
    G = ("before", "gun_track")
    br = [(("after", "deck_guard"), fast_deck()),
          (B, rev3(16000, aim=0) + ext3(r_out=16000, aim=ext_aim, close_fps=150, close_rng=5500) + break_into(dur, aim, gf)),
          (G, rd_gun2() + rd_chase2(1000))]
    return build2(name, br)


def gen12():
    return [b("b1"), b("b2", dur=6.0), b("b3", aim=-2000), b("b4", gf=40)]


def ext4(r_in=4000, r_out=16000, aim=1000, close_fps=150, close_rng=5500, after_kcas=390):
    """ext3 + the AB-attacker abort only after we have accelerated (else the +90 kt start trips it at t=0)"""
    ab = [C("closing", min_fps=close_fps), C("merged", range_ft=close_rng)]
    if after_kcas:
        ab.insert(0, C("above_fighting_speed", kcas=after_kcas))
    conds = [C("is_defensive", aspect_deg=120), C("nose_far", ata_deg=120), C("merged", range_ft=r_out),
             NOT(C("merged", range_ft=r_in)),
             NOT({"sequence": [C("above_fighting_speed", kcas=520), C("foe_faster", min_kt=-40)]}),
             NOT({"sequence": ab})]
    return [seq(*conds, action=dict(pursuit="extend", aim_above_ft=aim, name="ext_escape"))]


def k(name, after_kcas=390, bi=None, close_fps=150):
    B = ("before", "def_break_lag")
    G = ("before", "gun_track")
    br = [(("after", "deck_guard"), fast_deck()),
          (B, rev3(16000, aim=0) + ext4(after_kcas=after_kcas, close_fps=close_fps) + (bi or [])),
          (G, rd_gun2() + rd_chase2(1000))]
    return build2(name, br)


def gen13():
    return [k("y13"), k("y14", after_kcas=410), k("y15", after_kcas=390, close_fps=120)]


def rd_gun3():
    return [seq(C("behind_foe", aspect_deg=60), C("in_gun_envelope", range_ft=3000, ata_deg=30), C("foe_faster", min_kt=-60),
                action=dict(pursuit="rundown", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=0, name="rd_gun"))]


def k2(name, after_kcas=390, close_fps=150, bi=None):
    B = ("before", "def_break_lag")
    G = ("before", "gun_track")
    br = [(("after", "deck_guard"), fast_deck()),
          (B, rev3(16000, aim=0) + ext4(after_kcas=after_kcas, close_fps=close_fps) + (bi or [])),
          (G, rd_gun3() + rd_chase2(1000))]
    return build2(name, br)


def rd_chase3(aim=1000, rng_in=3000, bank=60):
    a = dict(pursuit="rundown", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=aim, name="rd_chase")
    conds = [C("behind_foe", aspect_deg=60), NOT(C("merged", range_ft=rng_in))]
    if bank:
        conds.append(NOT(C("foe_banked", min_deg=bank)))   # foe breaking: hand over to the capped tree (no AB overshoot)
    return [seq(*conds, action=a)]


def k3(name, bank=60, rng_in=3000):
    B = ("before", "def_break_lag")
    G = ("before", "gun_track")
    br = [(("after", "deck_guard"), fast_deck()),
          (B, rev3(16000, aim=0) + ext4()),
          (G, rd_gun3() + rd_chase3(1000, rng_in, bank))]
    return build2(name, br)


def gen14():
    return [k3("y17", 60), k3("y18", 45), k3("y19", 75)]


def k4(name, bank=60, hca=90, rng_in=3000):
    """rundown only in a real tail chase: in the foe's rear hemisphere AND roughly the same heading (HCA < hca)."""
    B = ("before", "def_break_lag")
    G = ("before", "gun_track")
    tail = lambda: NOT(C("is_head_on", hca_deg=hca))
    rg = rd_gun3(); rg[0]["sequence"].insert(1, tail())
    rc = rd_chase3(1000, rng_in, bank); rc[0]["sequence"].insert(1, tail())
    br = [(("after", "deck_guard"), fast_deck()), (B, rev3(16000, aim=0) + ext4()), (G, rg + rc)]
    return build2(name, br)


def k5(name, bank=60, bank_rng=5000, hca=90, rng_in=3000):
    """y20 with the bank hand-over only inside bank_rng (a banked foe far out is just turning away to run)."""
    B = ("before", "def_break_lag")
    G = ("before", "gun_track")
    tail = lambda: NOT(C("is_head_on", hca_deg=hca))
    rg = rd_gun3(); rg[0]["sequence"].insert(1, tail())
    rc = [seq(C("behind_foe", aspect_deg=60), tail(), NOT(C("merged", range_ft=rng_in)),
              NOT({"sequence": [C("foe_banked", min_deg=bank), C("merged", range_ft=bank_rng)]}),
              action=dict(pursuit="rundown", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=1000, name="rd_chase"))]
    br = [(("after", "deck_guard"), fast_deck()), (B, rev3(16000, aim=0) + ext4()), (G, rg + rc)]
    return build2(name, br)


def k6(name, close_fps=250, close_rng=5000, hca=90, rng_in=3000):
    """rundown hand-over when closing fast at short range (the foe broke: AB would overshoot), not on bank."""
    B = ("before", "def_break_lag")
    G = ("before", "gun_track")
    tail = lambda: NOT(C("is_head_on", hca_deg=hca))
    rg = rd_gun3(); rg[0]["sequence"].insert(1, tail())
    rc = [seq(C("behind_foe", aspect_deg=60), tail(), NOT(C("merged", range_ft=rng_in)),
              NOT({"sequence": [C("closing", min_fps=close_fps), C("merged", range_ft=close_rng)]}),
              action=dict(pursuit="rundown", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=1000, name="rd_chase"))]
    br = [(("after", "deck_guard"), fast_deck()), (B, rev3(16000, aim=0) + ext4()), (G, rg + rc)]
    return build2(name, br)


def k7(name, close_fps=200, close_rng=5000, dive_fps=300, dive_rng=6000, hca=90, rng_in=3000):
    """y25 + hand-over when the foe dives hard nearby (split-S break; a runner only sinks 50-110 fps)."""
    B = ("before", "def_break_lag")
    G = ("before", "gun_track")
    tail = lambda: NOT(C("is_head_on", hca_deg=hca))
    rg = rd_gun3(); rg[0]["sequence"].insert(1, tail())
    rc = [seq(C("behind_foe", aspect_deg=60), tail(), NOT(C("merged", range_ft=rng_in)),
              NOT({"sequence": [C("closing", min_fps=close_fps), C("merged", range_ft=close_rng)]}),
              NOT({"sequence": [C("foe_diving", min_fps=dive_fps), C("merged", range_ft=dive_rng)]}),
              action=dict(pursuit="rundown", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=1000, name="rd_chase"))]
    br = [(("after", "deck_guard"), fast_deck()), (B, rev3(16000, aim=0) + ext4()), (G, rg + rc)]
    return build2(name, br)


def k8(name, close_fps=200, close_rng=5000, bank=45, dive_fps=300, dive_rng=6000, hca=90, rng_in=3000):
    """hand-over from AB rundown only for a BREAKING foe: (closing fast + banked, nearby) or (hard dive, nearby)."""
    B = ("before", "def_break_lag")
    G = ("before", "gun_track")
    tail = lambda: NOT(C("is_head_on", hca_deg=hca))
    rg = rd_gun3(); rg[0]["sequence"].insert(1, tail())
    rc = [seq(C("behind_foe", aspect_deg=60), tail(), NOT(C("merged", range_ft=rng_in)),
              NOT({"sequence": [C("closing", min_fps=close_fps), C("merged", range_ft=close_rng), C("foe_banked", min_deg=bank)]}),
              NOT({"sequence": [C("foe_diving", min_fps=dive_fps), C("merged", range_ft=dive_rng)]}),
              action=dict(pursuit="rundown", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=1000, name="rd_chase"))]
    br = [(("after", "deck_guard"), fast_deck()), (B, rev3(16000, aim=0) + ext4()), (G, rg + rc)]
    return build2(name, br)


def k9(name, dive_aim=-4000, dive_kcas=450, close_fps=200, close_rng=5000, bank=45, dive_fps=200, dive_rng=6000, hca=90, rng_in=3000):
    """y29 + AB dive at the start of the extension: extend with dive_aim until we pass dive_kcas, then aim +1000."""
    B = ("before", "def_break_lag")
    G = ("before", "gun_track")
    tail = lambda: NOT(C("is_head_on", hca_deg=hca))
    rg = rd_gun3(); rg[0]["sequence"].insert(1, tail())
    rc = [seq(C("behind_foe", aspect_deg=60), tail(), NOT(C("merged", range_ft=rng_in)),
              NOT({"sequence": [C("closing", min_fps=close_fps), C("merged", range_ft=close_rng), C("foe_banked", min_deg=bank)]}),
              NOT({"sequence": [C("foe_diving", min_fps=dive_fps), C("merged", range_ft=dive_rng)]}),
              action=dict(pursuit="rundown", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=1000, name="rd_chase"))]
    dive = ext4()
    dive[0]["sequence"].insert(0, NOT(C("above_fighting_speed", kcas=dive_kcas)))
    dive[0]["sequence"][-1]["action"].update(aim_above_ft=dive_aim, name="ext_dive")
    br = [(("after", "deck_guard"), fast_deck()), (B, rev3(16000, aim=0) + dive + ext4()), (G, rg + rc)]
    return build2(name, br)


def rev_low(r_out=16000, floor=9000, aim=3000, dur=8.0):
    """reversal when low: bias the turn upward (a lead reversal on a lower foe becomes a split-S into the deck)."""
    a = dict(pursuit="lead", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=aim, name="reverse_up")
    return [{"commit": {"name": "reverse_up", "duration_s": dur, "cooldown_s": 0.0, "child": seq(
        C("low_altitude", floor_ft=floor, lookahead_s=0.0),
        C("is_defensive", aspect_deg=120), C("nose_far", ata_deg=120), NOT(C("merged", range_ft=r_out)), action=a)}}]


def k10(name, dive_aim=None, dive_kcas=450, dive_floor=10000, low_floor=9000, low_aim=3000):
    B = ("before", "def_break_lag")
    G = ("before", "gun_track")
    tail = lambda: NOT(C("is_head_on", hca_deg=90))
    rg = rd_gun3(); rg[0]["sequence"].insert(1, tail())
    rc = [seq(C("behind_foe", aspect_deg=60), tail(), NOT(C("merged", range_ft=3000)),
              NOT({"sequence": [C("closing", min_fps=200), C("merged", range_ft=5000), C("foe_banked", min_deg=45)]}),
              NOT({"sequence": [C("foe_diving", min_fps=200), C("merged", range_ft=6000)]}),
              action=dict(pursuit="rundown", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=1000, name="rd_chase"))]
    dive = []
    if dive_aim is not None:
        dive = ext4()
        dive[0]["sequence"][:0] = [NOT(C("above_fighting_speed", kcas=dive_kcas)), NOT(C("low_altitude", floor_ft=dive_floor, lookahead_s=0.0))]
        dive[0]["sequence"][-1]["action"].update(aim_above_ft=dive_aim, name="ext_dive")
    br = [(("after", "deck_guard"), fast_deck()),
          (B, rev_low(16000, low_floor, low_aim) + rev3(16000, aim=0) + dive + ext4()), (G, rg + rc)]
    return build2(name, br)


def break_max(rng=4000, close_fps=150, pursuit="pure", aim=0, dur=4.0, lag=1500):
    """committed max-rate break when an attacker is still closing fast inside rng (an AB pursuer that our
    extension could not shake): turn rate beats a faster pursuer's achievable rate (9 G at higher speed)."""
    a = dict(pursuit=pursuit, g_burst=1.0, g_full_ata_deg=20, aim_above_ft=aim, name="break_max")
    if pursuit == "lag":
        a["lag_dist_ft"] = lag
    return [{"commit": {"name": "break_max", "duration_s": dur, "cooldown_s": 0.0, "child": seq(
        C("is_defensive", aspect_deg=120), C("nose_far", ata_deg=120), C("closing", min_fps=close_fps),
        C("merged", range_ft=rng), action=a)}}]


def y29plus(name, extra_def=()):
    """y29 (k8 dive_fps=200) with extra defensive branches inserted before the reversal/extension block."""
    B = ("before", "def_break_lag")
    G = ("before", "gun_track")
    tail = lambda: NOT(C("is_head_on", hca_deg=90))
    rg = rd_gun3(); rg[0]["sequence"].insert(1, tail())
    rc = [seq(C("behind_foe", aspect_deg=60), tail(), NOT(C("merged", range_ft=3000)),
              NOT({"sequence": [C("closing", min_fps=200), C("merged", range_ft=5000), C("foe_banked", min_deg=45)]}),
              NOT({"sequence": [C("foe_diving", min_fps=200), C("merged", range_ft=6000)]}),
              action=dict(pursuit="rundown", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=1000, name="rd_chase"))]
    br = [(("after", "deck_guard"), fast_deck()),
          (B, list(extra_def) + rev3(16000, aim=0) + ext4()), (G, rg + rc)]
    return build2(name, br)


def gen26():
    out = [y29plus("y29r")]
    for r in (3500, 4000, 4500):
        out.append(y29plus(f"bm{r // 100}", break_max(r)))
    out.append(y29plus("bl40", break_max(4000, pursuit="lag")))
    out.append(y29plus("bu40", break_max(4000, aim=2000)))
    return out


def gen_h():
    """head-on approach variants of y29 (approach_lead5 -> pure / pure stable / earlier gate / lead 0.2)."""
    base = yaml.safe_load(open(os.path.join(OUT, "y29.yaml"), encoding="utf-8"))
    out = []

    def act(t):
        i = idx(t, "approach_lead5")
        return t["selector"][i]["sequence"][-1]["action"], t["selector"][i]["sequence"]

    def h1(t):
        a, _ = act(t); a.pop("lead_time_s", None); a["pursuit"] = "pure"

    def h2(t):
        a, _ = act(t); a.clear(); a.update(pursuit="pure", mode="stable", g_burst=1.0, aim_above_ft=0, name="approach_lead5")

    def h3(t):
        h2(t)
        for c in act(t)[1]:
            if isinstance(c.get("condition"), dict) and c["condition"].get("name") == "merged"                     and c["condition"].get("range_ft") == 5000:
                c["condition"]["range_ft"] = 8000

    def h4(t):
        act(t)[0]["lead_time_s"] = 0.2

    from aircombat.engine.factory import load_policy
    for name, fn in (("h1", h1), ("h2", h2), ("h3", h3), ("h4", h4)):
        t = copy.deepcopy(base); fn(t); t["agent_name"] = "R4_" + name
        p = os.path.join(OUT, name + ".yaml")
        with open(p, "w", encoding="utf-8") as f:
            f.write(f"# head-on approach variant {name} of y29\n")
            yaml.safe_dump(t, f, sort_keys=False)
        load_policy(p)
        out.append(p)
    return out


def build_all():
    made = gen1() + more_def() + gen2() + gen3() + gen4() + gen5()
    made += [combo("x1", deck=None), combo("x2", deck=None, abort_ab=False)]
    made += gen6() + gen7() + gen8() + gen9() + gen10() + gen11() + [u("u_y8")] + gen12() + gen13()
    made += [k2("y16")] + gen14() + [k4("y20"), k4("y21", hca=60), k5("y22"), k5("y23", bank_rng=6000),
                                     k6("y24"), k6("y25", close_fps=200), k7("y26"), k7("y27", dive_fps=200),
                                     k8("y28"), k8("y29", dive_fps=200)]
    made += [k9("y29b", dive_aim=1000), k9("z1", dive_aim=-4000, dive_kcas=450), k9("z2", dive_aim=-2500, dive_kcas=450),
             k9("z3", dive_aim=-4000, dive_kcas=500)]
    made += [k10("y30"), k10("z4", dive_aim=-2500), k10("z5", dive_aim=-4000), k10("y31", low_floor=8000, low_aim=2000)]
    made += gen26() + gen_h() + gen28()
    return made



def ab_dive_break(dive_aim=-4000, dive_dur=3.0, brk=True, brk_aim=-1500, brk_gf=65, brk_dur=4.0, brk_rng=4500):
    """Only vs an AB pursuer (still closing >= 150 fps inside 5,500 ft once we pass 390 KCAS - the ext4 abort test):
    a short afterburner dive (gravity + AB widens the speed gap), then a nose-low hard break (oracle openings)."""
    ab = lambda: [C("is_defensive", aspect_deg=120), C("nose_far", ata_deg=120),
                  C("above_fighting_speed", kcas=390), C("closing", min_fps=150)]
    out = [{"commit": {"name": "ab_dive", "duration_s": dive_dur, "cooldown_s": 30.0, "child": seq(
        *ab(), C("merged", range_ft=5500), NOT(C("low_altitude", floor_ft=9000, lookahead_s=0.0)),
        action=dict(pursuit="extend", aim_above_ft=dive_aim, name="ab_dive"))}}]
    if brk:
        out.append({"commit": {"name": "ab_break", "duration_s": brk_dur, "cooldown_s": 30.0, "child": seq(
            *ab(), C("merged", range_ft=brk_rng),
            action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=brk_gf, aim_above_ft=brk_aim, name="ab_break"))}})
    return out


def gen28():
    return [y29plus("dv1", ab_dive_break()),
            y29plus("dv2", ab_dive_break(dive_aim=-3000, dive_dur=4.0, brk_aim=-800, brk_gf=72)),
            y29plus("dv3", ab_dive_break(dive_dur=2.0, brk=False))]

if __name__ == "__main__":
    if "--all" in sys.argv:
        for p in build_all():
            print(os.path.relpath(p, ROOT).replace("\\", "/"))
    else:
        print(__doc__)
