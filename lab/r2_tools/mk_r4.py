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


def write_tree(p, header, t):
    """write a candidate atomically (temp file + os.replace): chains that overlap both run `mk_r4.py --all`, and a
    league run must never load a half-written file."""
    tmp = f"{p}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(header)
        yaml.safe_dump(t, f, sort_keys=False)
    os.replace(tmp, p)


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
    write_tree(p, f"# round-2 candidate {name} (ApexV17 + branches) - scratchpad mk_r4.py\n", t)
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
        write_tree(p, f"# round-2 candidate {name} - scratchpad mk_r4.py\n", t)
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


def fast_deck(look=5.0, kcas=520, floor=3500):
    """Second deck guard for high-speed dives only (V17's 2.5 s lookahead is too short above ~600 kt)."""
    return [{"commit": {"name": "fast_deck_guard", "duration_s": 3.0, "cooldown_s": 0.0, "child": seq(
        C("low_altitude", floor_ft=floor, lookahead_s=look), C("above_fighting_speed", kcas=kcas),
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
        write_tree(p, f"# head-on approach variant {name} of y29\n", t)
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
    made += gen26() + gen_h() + gen28() + gen29() + gen_h2() + gen_g() + gen_hs() + gen_rv() + gen_dvh() + gen_rs() + gen_rs3()
    made += gen_v19a() + gen_v20a() + gen_v20b() + gen_v20c() + gen_v20d() + gen_v20e() + gen_v20f() + gen_v20g() + gen_v20h() + gen_v20i() + gen_v20j() + gen_v20k() + gen_v20l() + gen_v20m() + gen_v21a() + gen_v21b() + gen_v21c() + gen_v21d() + gen_v21e() + gen_v21f() + gen_v21g() + gen_v21h() + gen_v22a() + gen_v22b() + gen_v22c() + gen_v22d() + gen_r3a() + gen_r3b() + gen_r3o() + gen_bf1() + gen_bf2() + gen_bf3() + gen_bfrs() + gen_bfc1() + gen_bf4() + gen_bf5() + gen_bf6() + gen_bfc2() + gen_bfc3() + gen_bfc3b() + gen_bfc4() + gen_bfc4b() + gen_v23() + gen_bfc5()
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


def y29fd(name, kcas=450, look=5.0, floor=3500):
    """y29 with the fast-dive deck guard armed from `kcas` (520 missed a 516-kt lag-break dive from 5,500 ft)."""
    G = ("before", "gun_track")
    B = ("before", "def_break_lag")
    tail = lambda: NOT(C("is_head_on", hca_deg=90))
    rg = rd_gun3(); rg[0]["sequence"].insert(1, tail())
    rc = [seq(C("behind_foe", aspect_deg=60), tail(), NOT(C("merged", range_ft=3000)),
              NOT({"sequence": [C("closing", min_fps=200), C("merged", range_ft=5000), C("foe_banked", min_deg=45)]}),
              NOT({"sequence": [C("foe_diving", min_fps=200), C("merged", range_ft=6000)]}),
              action=dict(pursuit="rundown", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=1000, name="rd_chase"))]
    br = [(("after", "deck_guard"), fast_deck(look=look, kcas=kcas, floor=floor)), (B, rev3(16000, aim=0) + ext4()), (G, rg + rc)]
    return build2(name, br)


def gen29():
    return [y29fd("y29d", 450), y29fd("y29e", 420), y29fd("y29f", 450, 4.0),
            y29fd("y29g", 450, 8.0, 4000), y29fd("y29h", 420, 6.0, 4000)]


def gen_h2():
    """head-on approach lead-time sweep (g_full_ata_deg cannot go below 20)."""
    base = yaml.safe_load(open(os.path.join(OUT, "y29.yaml"), encoding="utf-8"))
    from aircombat.engine.factory import load_policy
    out = []
    for name, lead in (("h5", 1.0), ("h6", 1.5), ("h7", 0.8)):
        t = copy.deepcopy(base)
        t["selector"][idx(t, "approach_lead5")]["sequence"][-1]["action"]["lead_time_s"] = lead
        t["agent_name"] = "R4_" + name
        p = os.path.join(OUT, name + ".yaml")
        write_tree(p, "# head-on approach variant %s of y29 (approach lead %.1f s)\n" % (name, lead), t)
        load_policy(p)
        out.append(p)
    return out



def gen_g():
    """gunnery precision (damage uses ATA to the CURRENT target position, tiers <2/10/20/30 deg): small leads that
    cancel the guidance lag in the window (gun_track) and/or on the head-on approach (approach_lead5)."""
    base = yaml.safe_load(open(os.path.join(OUT, "y29.yaml"), encoding="utf-8"))
    from aircombat.engine.factory import load_policy
    out = []
    for name, gt_lead, ap in (("g1", 0.15, None), ("g2", 0.3, None), ("g3", 0.15, "pure"), ("g4", 0.15, 0.2),
                              ("g5", None, "pure"), ("g6", 0.1, "pure")):
        t = copy.deepcopy(base)
        if gt_lead is not None:
            a = t["selector"][idx(t, "gun_track")]["sequence"][-1]["action"]
            a["pursuit"] = "lead"; a["lead_time_s"] = gt_lead
        if ap is not None:
            a = t["selector"][idx(t, "approach_lead5")]["sequence"][-1]["action"]
            if ap == "pure":
                a.pop("lead_time_s", None); a["pursuit"] = "pure"
            else:
                a["lead_time_s"] = ap
        t["agent_name"] = "R4_" + name
        p = os.path.join(OUT, name + ".yaml")
        write_tree(p, "# gunnery variant %s of y29 (gun_track lead %s, approach %s)\n" % (name, gt_lead, ap), t)
        load_policy(p)
        out.append(p)
    return out


def gen_hs():
    """stable (regulator-free) pure tracking only on near-straight head-on passes (HCA >= hca): the training centre's
    red_rl wins those passes at ~1 deg window-entry ATA while our 0.5 s lead approach drifts to ~9 deg. Oblique
    neutral passes keep y29's lead approach (stable everywhere, h2, lost 61 of 310 neutral games)."""
    base = yaml.safe_load(open(os.path.join(OUT, "y29.yaml"), encoding="utf-8"))
    from aircombat.engine.factory import load_policy
    out = []
    for name, hca, gun in (("hs1", 165, False), ("hs2", 170, False), ("hs3", 160, False), ("hs4", 165, True)):
        t = copy.deepcopy(base)
        i = idx(t, "approach_lead5")
        t["selector"][i:i] = [seq(C("is_head_on", hca_deg=hca), C("merged", range_ft=8000),
                                  NOT(C("merged", range_ft=3000)), C("closing", min_fps=600),
                                  action=dict(pursuit="pure", mode="stable", g_burst=1.0, aim_above_ft=0,
                                              name="approach_stable"))]
        if gun:
            j = idx(t, "gun_track")
            t["selector"][j:j] = [seq(C("in_gun_envelope", range_ft=3000, ata_deg=30), C("is_head_on", hca_deg=hca),
                                      action=dict(pursuit="pure", mode="stable", g_burst=1.0, aim_above_ft=0,
                                                  name="gun_stable_ho"))]
        t["agent_name"] = "R4_" + name
        p = os.path.join(OUT, name + ".yaml")
        write_tree(p, "# straight-head-on stable variant %s of y29 (HCA >= %d%s)\n" % (name, hca, ", stable gun" if gun else ""), t)
        load_policy(p)
        out.append(p)
    return out


def rev_fast(kcas=600, rng=10000, dur=8.0):
    """reverse early when we are already fast (a 16 kft reversal at ~670 kt became a split-S to 3.4 kft - real
    tactician pd s127047882): same lead turn, triggered by our speed once outside rng."""
    a = dict(pursuit="lead", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=0, name="reverse_fast")
    return [{"commit": {"name": "reverse_fast", "duration_s": dur, "cooldown_s": 0.0, "child": seq(
        C("is_defensive", aspect_deg=120), C("nose_far", ata_deg=120), C("above_fighting_speed", kcas=kcas),
        NOT(C("merged", range_ft=rng)), action=a)}}]


def gen_rv():
    return [y29plus("rv1", rev_fast(600, 10000)), y29plus("rv2", rev_fast(560, 9000)),
            y29plus("rv3", ab_dive_break() + rev_fast(600, 10000))]


def gen_dvh():
    """dv3 + head-on approach without the 0.5 s lead (post-reversal defensive passes are straight head-on passes,
    where the lead drags the nose ~9 deg off the current target position - real red_rl head-on replays)."""
    base = yaml.safe_load(open(os.path.join(OUT, "dv3.yaml"), encoding="utf-8"))
    from aircombat.engine.factory import load_policy
    out = []
    for name, ap in (("dvh1", "pure"), ("dvh4", 0.2)):
        t = copy.deepcopy(base)
        a = t["selector"][idx(t, "approach_lead5")]["sequence"][-1]["action"]
        if ap == "pure":
            a.pop("lead_time_s", None); a["pursuit"] = "pure"
        else:
            a["lead_time_s"] = ap
        t["agent_name"] = "R4_" + name
        p = os.path.join(OUT, name + ".yaml")
        write_tree(p, "# dv3 + approach %s (%s)\n" % (ap, name), t)
        load_policy(p)
        out.append(p)
    return out


def ext5(r_in=4000, r_out=16000, aim=1000, close_fps=150, close_rng=5500, after_kcas=390):
    """ext4 with every threshold exposed (search space for gen_rs)."""
    return ext4(r_in=r_in, r_out=r_out, aim=aim, close_fps=close_fps, close_rng=close_rng, after_kcas=after_kcas)


def rs_cfg(rng):
    return dict(ext_aim=rng.choice([0, 500, 1000, 2000]), r_in=rng.choice([3200, 3600, 4000, 4500]),
                close_fps=rng.choice([100, 150, 200]), close_rng=rng.choice([5000, 5500, 6500]),
                after_kcas=rng.choice([360, 390, 420]), dive_dur=rng.choice([0, 2, 3]),
                dive_aim=rng.choice([-2000, -4000]), r_out=rng.choice([14000, 16000, 18000]))


def rs_build(name, c):
    """y29plus-style candidate from a search config (defense branches only; offense identical to y29/dv3)."""
    B = ("before", "def_break_lag")
    G = ("before", "gun_track")
    tail = lambda: NOT(C("is_head_on", hca_deg=90))
    rg = rd_gun3(); rg[0]["sequence"].insert(1, tail())
    rc = [seq(C("behind_foe", aspect_deg=60), tail(), NOT(C("merged", range_ft=3000)),
              NOT({"sequence": [C("closing", min_fps=200), C("merged", range_ft=5000), C("foe_banked", min_deg=45)]}),
              NOT({"sequence": [C("foe_diving", min_fps=200), C("merged", range_ft=6000)]}),
              action=dict(pursuit="rundown", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=1000, name="rd_chase"))]
    dive = []
    if c["dive_dur"]:
        dive = [{"commit": {"name": "ab_dive", "duration_s": float(c["dive_dur"]), "cooldown_s": 30.0, "child": seq(
            C("is_defensive", aspect_deg=120), C("nose_far", ata_deg=120), C("above_fighting_speed", kcas=c["after_kcas"]),
            C("closing", min_fps=c["close_fps"]), C("merged", range_ft=c["close_rng"]),
            NOT(C("low_altitude", floor_ft=9000, lookahead_s=0.0)),
            action=dict(pursuit="extend", aim_above_ft=c["dive_aim"], name="ab_dive"))}}]
    defb = dive + rev3(c["r_out"], aim=0) + ext5(r_in=c["r_in"], r_out=c["r_out"], aim=c["ext_aim"],
                                                   close_fps=c["close_fps"], close_rng=c["close_rng"],
                                                   after_kcas=c["after_kcas"])
    br = [(("after", "deck_guard"), fast_deck()), (B, defb), (G, rg + rc)]
    return build2(name, br)


def gen_rs(n=40, seed=20261007):
    """random search over the defensive parameters (fixed RNG -> reproducible); rs00 = dv3's settings."""
    import random as _r
    rng = _r.Random(seed)
    out = [rs_build("rs00", dict(ext_aim=1000, r_in=4000, close_fps=150, close_rng=5500, after_kcas=390,
                                 dive_dur=2, dive_aim=-4000, r_out=16000))]
    for i in range(1, n):
        out.append(rs_build(f"rs{i:02d}", rs_cfg(rng)))
    return out


RS26 = dict(ext_aim=1000, r_in=3600, close_fps=100, close_rng=5500, after_kcas=390, dive_dur=3, dive_aim=-2000,
            r_out=16000)


def gen_rs3():
    """stage 3: one-parameter neighbours of the stage-2 winner rs26."""
    nb = [("r_in", 3400), ("r_in", 3800), ("close_fps", 80), ("close_fps", 120), ("close_rng", 5000),
          ("close_rng", 6000), ("dive_dur", 2), ("dive_dur", 4), ("dive_aim", -1500), ("dive_aim", -2500),
          ("dive_aim", -3000), ("ext_aim", 500), ("ext_aim", 1500), ("after_kcas", 360), ("after_kcas", 420),
          ("r_out", 14000), ("r_out", 18000), ("dive_dur", 0)]
    out = []
    for i, (k, val) in enumerate(nb):
        c = dict(RS26); c[k] = val
        out.append(rs_build(f"rt{i:02d}", c))
    return out

# ---- V19 work (2026-10-07 night): transforms of the ApexV18 file itself ----
V18 = os.path.join(ROOT, "my_agents", "SUBMIT_apex_v18.yaml")


def find_action(node, name):
    """the action dict named `name` anywhere under node (None if absent)."""
    if isinstance(node, dict):
        a = node.get("action")
        if isinstance(a, dict) and a.get("name") == name:
            return a
        node = list(node.values())
    if isinstance(node, list):
        for v_ in node:
            r = find_action(v_, name)
            if r is not None:
                return r
    return None


def v18x(name, note, *fns):
    """ApexV18 + transforms (each fn edits the tree in place)."""
    t = yaml.safe_load(open(V18, encoding="utf-8"))
    for fn in fns:
        fn(t)
    t["agent_name"] = "R4_" + name
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name + ".yaml")
    write_tree(p, f"# ApexV18 variant {name}: {note}\n", t)
    from aircombat.engine.factory import load_policy
    load_policy(p)
    return p


def deck_rear(aim=3000):
    """V17's deck guards pure-pursue a point 4,000 ft above the FOE. With the foe in our rear hemisphere that point
    is behind us, and the controller's shortest rotation to it can run nose-DOWN through the vertical (FINAL3
    hard-deck losses: u_press_3__rundown s308373719, pitch -54 -> -81 deg under recover_fast_dive, crash at 63 s).
    Foe behind (ATA >= 90): recover with `extend` instead - horizontal aim away from the foe (= ahead of us),
    vertical aim `aim` ft above OUR altitude, full G."""
    def fn(t):
        for g, act_name in (("fast_deck_guard", "recover_fast_rear"), ("deck_guard", "recover_rear")):
            i = idx(t, g)
            n = copy.deepcopy(t["selector"][i])
            n["commit"]["name"] = g + "_rear"
            sq = n["commit"]["child"]["sequence"]
            sq.insert(1, C("nose_far", ata_deg=90))
            sq[-1] = {"action": dict(pursuit="extend", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=aim,
                                     name=act_name)}
            t["selector"].insert(i, n)
    return fn


def brk(aim=None, pursuit=None, lag=None):
    """def_break_lag settings (V18: lag 3,000 ft behind the attacker, aim -500 ft)."""
    def fn(t):
        a = find_action(t, "def_break_lag")
        if aim is not None:
            a["aim_above_ft"] = aim
        if pursuit is not None:
            a["pursuit"] = pursuit
            if pursuit != "lag":
                a.pop("lag_dist_ft", None)
        if lag is not None:
            a["lag_dist_ft"] = lag
    return fn


def doct(**kw):
    """doctrine overrides (ApexV18 runs on the defaults)."""
    def fn(t):
        t.setdefault("doctrine", {}).update(kw)
    return fn


def approach_pure_ho(hca=160):
    """approach_lead5 (lead 0.5 s, 3-5 kft) only on oblique passes: in a straight head-on (HCA >= hca) keep pure.
    V18 vs u_leadturn_2 s841091593: pure (press_always) had ATA 1.3 deg at 5.0 kft, the 0.5 s lead dragged it to
    12 deg at window entry and rolled us inverted, then gun_track (pure) rolled 170 deg back during the pass (ATA
    12 -> 28 deg; tier 0.75 -> 0.25) - the same drift as the real red_rl head-on losses (acmi14/15)."""
    def fn(t):
        sq = t["selector"][idx(t, "approach_lead5")]["sequence"]
        sq.insert(0, NOT(C("is_head_on", hca_deg=hca)))
    return fn


def gun_stable_ho(hca=160):
    """inside the gun window on a straight head-on pass (HCA >= hca) track with mode stable (signed pitch, level-
    priority roll): the pure regulator keeps re-rolling the lift vector onto the error while the target corkscrews
    around the nose (hp1 s841091593: roll 45 -> -115 deg through the pass at 0.2-1.1 G, ATA stuck at 7-10 deg)."""
    def fn(t):
        j = idx(t, "gun_track")
        t["selector"][j:j] = [seq(C("in_gun_envelope", range_ft=3000, ata_deg=30), C("is_head_on", hca_deg=hca),
                                  action=dict(pursuit="pure", mode="stable", g_burst=1.0, aim_above_ft=0,
                                              name="gun_stable_ho"))]
    return fn


def deck_floor(floor):
    """both deck guards' floor_ft (V18: 3,500). d1/bm15 (10-08) showed deck-area behaviour is worth +-5 % of defense
    wins - V18's dives also lure attackers into the ground - so probe the floor itself both ways."""
    def fn(t):
        for g in ("deck_guard", "fast_deck_guard"):
            t["selector"][idx(t, g)]["commit"]["child"]["sequence"][0]["condition"]["floor_ft"] = floor
    return fn


def deck_slow(floor, look=None):
    """only the normal deck guard (look 2.5 s) moves: dl25's fast-dive crash (FINAL4 offense u_leadturn_1__snip
    s3611282699: 696 kt at -78 deg, the >520 KCAS guard fired at 7.5 kft = 1.5 s later than with V18's 3,500 floor)
    shows the high-speed guard must keep 3,500 ft; the lure works in slower, shallower low fights."""
    def fn(t):
        c = t["selector"][idx(t, "deck_guard")]["commit"]["child"]["sequence"][0]["condition"]
        c["floor_ft"] = floor
        if look is not None:
            c["lookahead_s"] = look
    return fn


def low_break(floor=8000, aim=1000):
    """def_break_lag split-S's at low altitude: ds25 vs r2final2 u_yoyo_3__snip s3954046779 broke at 5.2 kft / 520 kt
    into pitch -70 deg and the deck guard could not pull out (V18 crashes there identically). Below `floor` the break
    aims `aim` ft ABOVE the attacker (level / nose-high break) instead of V18's -500."""
    def fn(t):
        i = idx(t, "def_break_lag")
        n = copy.deepcopy(t["selector"][i])
        sq = n["sequence"]
        sq.insert(0, C("low_altitude", floor_ft=floor, lookahead_s=0.0))
        sq[-1]["action"]["aim_above_ft"] = aim
        sq[-1]["action"]["name"] = "def_break_low"
        t["selector"].insert(i, n)
    return fn


def fast_rear(aim=3000):
    """d1's extend recovery for the >520 KCAS guard only (the slow guard keeps V18's pull toward the foe, which
    lures attackers into the deck): with the foe behind, recover_fast_dive pulls through the vertical."""
    def fn(t):
        i = idx(t, "fast_deck_guard")
        n = copy.deepcopy(t["selector"][i])
        n["commit"]["name"] = "fast_deck_guard_rear"
        sq = n["commit"]["child"]["sequence"]
        sq.insert(1, C("nose_far", ata_deg=90))
        sq[-1] = {"action": dict(pursuit="extend", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=aim,
                                 name="recover_fast_rear")}
        t["selector"].insert(i, n)
    return fn


V19 = os.path.join(ROOT, "my_agents", "SUBMIT_apex_v19.yaml")


def v19x(name, note, *fns):
    """ApexV19 + transforms (each fn edits the tree in place)."""
    t = yaml.safe_load(open(V19, encoding="utf-8"))
    for fn in fns:
        fn(t)
    t["agent_name"] = "R4_" + name
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name + ".yaml")
    write_tree(p, f"# ApexV19 variant {name}: {note}\n", t)
    from aircombat.engine.factory import load_policy
    load_policy(p)
    return p


def low_yoyo_turn(aim=-1500, close=50, rng=5000, kcas=350, bank=45):
    """low_yoyo only in a TURNING stalemate (foe banked >= `bank`, we below `kcas` KCAS): the ungated version lost
    43 of 719 offense wins (offA) - at the end of rundowns on runners/extenders closure stalls too, and diving below
    them lets them escape (no-contact)."""
    def fn(t):
        i = idx(t, "rd_chase")
        t["selector"][i:i] = [seq(C("behind_foe", aspect_deg=60), NOT(C("is_head_on", hca_deg=90)),
                                  C("merged", range_ft=rng), NOT(C("merged", range_ft=3000)),
                                  NOT(C("closing", min_fps=close)), C("foe_banked", min_deg=bank),
                                  C("below_fighting_speed", kcas=kcas),
                                  action=dict(pursuit="rundown", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=aim,
                                              name="rd_low_yoyo"))]
    return fn


def low_yoyo(aim=-1500, close=50, rng=5000):
    """offense stalemate breaker: behind the foe, 3,000-`rng` ft, not closing >= `close` fps -> rundown aimed BELOW
    the foe (low yo-yo: trade altitude for closure, cut inside). FINAL6 u_stablehead_1 s2400941846: 290 s of rd_chase
    (aim +1,000) at 240-290 kt vs a 310-330 kt lag-turning defender, 3.4-4.0 kft, never in range -> no-contact."""
    def fn(t):
        i = idx(t, "rd_chase")
        t["selector"][i:i] = [seq(C("behind_foe", aspect_deg=60), NOT(C("is_head_on", hca_deg=90)),
                                  C("merged", range_ft=rng), NOT(C("merged", range_ft=3000)),
                                  NOT(C("closing", min_fps=close)),
                                  action=dict(pursuit="rundown", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=aim,
                                              name="rd_low_yoyo"))]
    return fn


def gen_v19a():
    return [v18x("d1", "deck guard: extend recovery (+3,000 ft) when the foe is behind", deck_rear(3000)),
            v18x("d2", "deck guard: extend recovery (+5,000 ft) when the foe is behind", deck_rear(5000)),
            v18x("b0", "def_break_lag aim 0", brk(aim=0)),
            v18x("bm15", "def_break_lag aim -1,500", brk(aim=-1500)),
            v18x("bp10", "def_break_lag aim +1,000", brk(aim=1000)),
            v18x("bpu", "def break = pure on the attacker, aim -1,000", brk(aim=-1000, pursuit="pure")),
            v18x("eb8", "doctrine energy_backoff_floor 0.8 (less G cut below 325 KCAS)", doct(energy_backoff_floor=0.8)),
            v18x("eb3", "doctrine energy_backoff_floor 0.3", doct(energy_backoff_floor=0.3)),
            v18x("hp1", "approach_lead5 only when HCA < 160 (straight head-on stays pure)", approach_pure_ho(160)),
            v18x("hp2", "approach_lead5 only when HCA < 150", approach_pure_ho(150)),
            v18x("hp3", "approach_lead5 only when HCA < 170", approach_pure_ho(170)),
            v18x("hps", "hp1 + stable gun tracking on straight head-on passes (HCA >= 160)", approach_pure_ho(160),
                 gun_stable_ho(160)),
            v18x("gs", "stable gun tracking on straight head-on passes (HCA >= 160) only", gun_stable_ho(160)),
            v18x("dl30", "deck guards floor 3,000 ft (V18 3,500)", deck_floor(3000)),
            v18x("dl40", "deck guards floor 4,000 ft", deck_floor(4000)),
            v18x("dl25", "deck guards floor 2,500 ft", deck_floor(2500)),
            v18x("dl275", "deck guards floor 2,750 ft", deck_floor(2750)),
            v18x("ds25", "normal deck guard floor 2,500 ft (fast-dive guard stays 3,500)", deck_slow(2500)),
            v18x("ds30", "normal deck guard floor 3,000 ft (fast-dive guard stays 3,500)", deck_slow(3000)),
            v18x("ds25l", "normal deck guard floor 2,500 ft look 3.5 s (fast-dive guard stays 3,500)",
                 deck_slow(2500, 3.5)),
            v18x("ds225", "normal deck guard floor 2,250 ft (fast-dive guard stays 3,500)", deck_slow(2250)),
            v18x("ds20", "normal deck guard floor 2,000 ft (fast-dive guard stays 3,500)", deck_slow(2000)),
            v18x("dsb", "ds25 + level break below 8,000 ft (aim +1,000 over the attacker)", deck_slow(2500), low_break()),
            v18x("dsf", "ds25 + extend recovery for the fast-dive guard when the foe is behind", deck_slow(2500),
                 fast_rear()),
            v19x("ly15", "offense low yo-yo (rundown aim -1,500) when behind, 3-5 kft, not closing", low_yoyo(-1500)),
            v19x("ly30", "offense low yo-yo (rundown aim -3,000) when behind, 3-5 kft, not closing", low_yoyo(-3000)),
            v19x("ly0", "offense rundown aim 0 when behind, 3-5 kft, not closing", low_yoyo(0)),
            v19x("lt15", "low yo-yo -1,500 only in a turning stalemate (foe banked 45, we < 350 KCAS)",
                 low_yoyo_turn(-1500)),
            v19x("lt30", "low yo-yo -3,000 only in a turning stalemate (foe banked 45, we < 350 KCAS)",
                 low_yoyo_turn(-3000))]


# ---- V20 (2026-10-09, real ApexV19 training-centre replays acmi16) ----
def _ext_abort(t):
    """the ext_escape abort sub-gate [above_fighting_speed 390, closing 150 fps, merged 5,500] (inverter item)."""
    sq = t["selector"][idx(t, "ext_escape")]["sequence"]
    for i, c in enumerate(sq):
        inner = c.get("inverter", {}).get("sequence") if isinstance(c, dict) else None
        if inner and any(x.get("condition", {}).get("name") == "closing" for x in inner if isinstance(x, dict)):
            return sq, i, inner
    raise KeyError("ext_escape abort gate")


def abort_kcas(kcas):
    """ext_escape abort speed 390 -> `kcas`. The defensive break regulates to fighting_kts_hi (375 KCAS), so with
    390 an aborted extension re-arms as soon as the break slows us: ext_escape and def_break_lag alternate every
    0.3 s (dwell) from ~4.9 to ~3.6 kft - neither running nor turning (real red_rl pd s296029404 5.5-10.2 s, then
    -77 HP at 12.6-16.2 s; lab u_stablehead_2__early s4027091524 4.5-9.5 s, killed at 21 s). Below 375 the abort
    stays true through the break."""
    def fn(t):
        _, _, inner = _ext_abort(t)
        for x in inner:
            if x.get("condition", {}).get("name") == "above_fighting_speed":
                x["condition"]["kcas"] = kcas
    return fn


def abort_drop():
    """no fast-closure abort: extend until 4,000 ft (reference arm)."""
    def fn(t):
        sq, i, _ = _ext_abort(t)
        del sq[i]
    return fn


def abort_commit(dur=5.0):
    """when the extension is aborted (same gate as V19), commit to the break for `dur` s so it cannot chatter."""
    def fn(t):
        brk = copy.deepcopy(t["selector"][idx(t, "def_break_lag")]["sequence"][-1]["action"])
        brk["name"] = "brk_abort"
        node = {"commit": {"name": "brk_abort", "duration_s": dur, "cooldown_s": 0.0, "child": seq(
            C("is_defensive", aspect_deg=120), C("nose_far", ata_deg=120), NOT(C("merged", range_ft=4000)),
            C("merged", range_ft=5500), C("above_fighting_speed", kcas=390), C("closing", min_fps=150),
            action=brk)}}
        i = idx(t, "ext_escape")
        t["selector"][i:i] = [node]
    return fn


def ho_pure(hca=165, rng=6500, stable=False, **act):
    """straight head-on approach (HCA >= hca, 3,000-`rng` ft, closing 600 fps): keep PURE aim on the target's current
    position. Damage uses ATA to the current position (tiers <2/10/20/30 deg). Real V19 head-on first passes: our mean
    window ATA 3.8-11.2 deg (tier 0.75, 47-53 HP) in 10/10 games; red_rl 1.2-2.0 deg (65 HP). red_rl s2802846966:
    press_always ATA 0.1-0.4 deg at 6-7 kft, then one_circle_slow (aim +700) 4.5 deg at 5.2 kft and approach_lead5
    (lead 0.5 s) 10.6 deg at 4.3 kft, window 7.7 -> 6.8 deg."""
    def fn(t):
        a = dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=0, name="ho_pure")
        if stable:
            a = dict(pursuit="pure", mode="stable", g_burst=1.0, aim_above_ft=0, name="ho_pure")
        a.update(act)
        i = idx(t, "headon_stable_low")
        t["selector"][i:i] = [seq(C("is_head_on", hca_deg=hca), C("merged", range_ft=rng),
                                  NOT(C("merged", range_ft=3000)), C("closing", min_fps=600), action=a)]
    return fn


def gen_v20a():
    return [v19x("a360", "ext_escape abort speed 390 -> 360 KCAS (sticky abort)", abort_kcas(360)),
            v19x("a340", "ext_escape abort speed 390 -> 340 KCAS (early sticky abort)", abort_kcas(340)),
            v19x("a350", "ext_escape abort speed 390 -> 350 KCAS (sticky abort)", abort_kcas(350)),
            v19x("a370", "ext_escape abort speed 390 -> 370 KCAS (sticky abort, just below the break's 375)", abort_kcas(370)),
            v19x("ac5", "commit 5 s to the break when the extension aborts", abort_commit(5.0)),
            v19x("anb", "no fast-closure extension abort (extend to 4,000 ft)", abort_drop()),
            v19x("hp65", "straight head-on (HCA >= 165, 3-6.5 kft) pure, no lead / no one_circle aim", ho_pure()),
            v19x("hs65", "straight head-on (HCA >= 165, 3-6.5 kft) pure stable", ho_pure(stable=True)),
            v19x("hpg", "hp65 + stable gun tracking on straight head-on passes (HCA >= 165)", ho_pure(),
                 gun_stable_ho(165))]


def nose_on_pure(ata=8, hca=120, rng=6500):
    """head-on approach with the nose ALREADY on the target (ATA < `ata`): keep pure aim instead of switching to the
    0.5 s lead approach / one_circle aim +700 (both move the nose off the current position, which is what the gun
    damage uses). Lead stays for passes where the nose is still far (oblique neutral merges: stable-everywhere h2 lost
    61/310 neutral wins, plain pure h1 +3/-3). Real V19: adaptive headon s3630558635 2nd pass ATA 2.4 deg at 5.3 kft ->
    approach_lead5 18 -> 30 deg at window entry, took 44 HP for 0 dealt; red_rl headon s2802846966 0.1 -> 10.6 deg."""
    def fn(t):
        i = idx(t, "headon_stable_low")
        t["selector"][i:i] = [seq(C("is_head_on", hca_deg=hca), C("merged", range_ft=rng),
                                  NOT(C("merged", range_ft=3000)), C("closing", min_fps=600),
                                  NOT(C("nose_far", ata_deg=ata)),
                                  action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=0,
                                              name="ho_nose_on"))]
    return fn


def gen_v20b():
    return [v19x("np8", "nose-on head-on approach (ATA < 8, HCA >= 120, 3-6.5 kft) keeps pure aim", nose_on_pure(8)),
            v19x("np5", "nose-on head-on approach (ATA < 5, HCA >= 120, 3-6.5 kft) keeps pure aim", nose_on_pure(5)),
            v19x("np12", "nose-on head-on approach (ATA < 12, HCA >= 120, 3-6.5 kft) keeps pure aim", nose_on_pure(12))]


def nose_on_stable(ata=8, hca=120, rng=6500):
    """nose_on_pure with mode stable (signed pitch, level-priority roll): the regulator-free tracker that holds ~1 deg
    on a straight pass (hs65 vs ApexV19 mirror head-on 19-1, window-entry ATA 1.1 vs 7.3 deg). Gated on the nose
    already being on (ATA < `ata`) so oblique merges keep the lead turn (stable for every HCA >= 120, h2, lost 61/310
    neutral wins)."""
    def fn(t):
        i = idx(t, "headon_stable_low")
        t["selector"][i:i] = [seq(C("is_head_on", hca_deg=hca), C("merged", range_ft=rng),
                                  NOT(C("merged", range_ft=3000)), C("closing", min_fps=600),
                                  NOT(C("nose_far", ata_deg=ata)),
                                  action=dict(pursuit="pure", mode="stable", g_burst=1.0, aim_above_ft=0,
                                              name="ho_nose_on"))]
    return fn


def gen_v20c():
    return [v19x("ns8", "nose-on head-on approach (ATA < 8, HCA >= 120, 3-6.5 kft) pure stable", nose_on_stable(8)),
            v19x("ns5", "nose-on head-on approach (ATA < 5, HCA >= 120, 3-6.5 kft) pure stable", nose_on_stable(5)),
            v19x("hs60", "straight head-on (HCA >= 160, 3-6.5 kft) pure stable", ho_pure(hca=160, stable=True)),
            v19x("hs70", "straight head-on (HCA >= 170, 3-6.5 kft) pure stable", ho_pure(hca=170, stable=True)),
            v19x("hs65n", "straight head-on (HCA >= 165, 3-5 kft) pure stable", ho_pure(rng=5000, stable=True))]


def abort_zoom(dur=4.0, aim=4000):
    """when the extension aborts (V19 gate), commit `dur` s to an AB zoom (rundown aimed `aim` ft above the attacker)
    instead of the split-S lag break: red_rl's own defense vs our offense (perch_offense s3032637278/s3494223685) is
    an AB climbing turn (pitch +40-60 deg) that survived 23-26 s; our split-S at 375 KCAS died in 6.7 s (rl pd
    s1213749940)."""
    def fn(t):
        node = {"commit": {"name": "brk_zoom", "duration_s": dur, "cooldown_s": 0.0, "child": seq(
            C("is_defensive", aspect_deg=120), C("nose_far", ata_deg=120), NOT(C("merged", range_ft=4000)),
            C("merged", range_ft=5500), C("above_fighting_speed", kcas=390), C("closing", min_fps=150),
            action=dict(pursuit="rundown", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=aim, name="brk_zoom"))}}
        i = idx(t, "ext_escape")
        t["selector"][i:i] = [node]
    return fn


def gen_v20d():
    return [v19x("az4", "extension abort -> 4 s AB zoom (rundown aim +4,000 over the attacker)", abort_zoom()),
            v19x("az0", "extension abort -> 4 s AB break into the attacker (rundown aim 0)", abort_zoom(aim=0)),
            v19x("az15", "extension abort -> 4 s AB break (rundown aim +1,500)", abort_zoom(aim=1500))]


def gun_stable_on(ata=8):
    """inside the gun envelope with the nose already on (ATA < `ata`): track with mode stable. Kill time is a live-game
    key (faster won game); real V19 perch-offense first bursts sit at ATA 17-23 deg (tier 0.25-0.5) and most kills take
    a second pass (median 18.6 s, max 30.6 s)."""
    def fn(t):
        j = idx(t, "gun_track")
        t["selector"][j:j] = [seq(C("in_gun_envelope", range_ft=3000, ata_deg=30), NOT(C("nose_far", ata_deg=ata)),
                                  action=dict(pursuit="pure", mode="stable", g_burst=1.0, aim_above_ft=0,
                                              name="gun_stable"))]
    return fn


def gen_v20e():
    return [v19x("gs8", "gun envelope with ATA < 8: pure stable tracking", gun_stable_on(8)),
            v19x("gs4", "gun envelope with ATA < 4: pure stable tracking", gun_stable_on(4))]


def rd_keep_banked():
    """offense: drop rd_chase's hand-over when the foe breaks (closing 200 fps & < 5,000 ft & banked 45): stay on AB
    rundown to 3,000 ft. Kill time is live key 2; real V19 offense hands over at 2.9-5 s and press_always bleeds
    466 -> 424 kt before the first burst (adaptive s3439951172, rl s3032637278)."""
    def fn(t):
        sq = t["selector"][idx(t, "rd_chase")]["sequence"]
        sq[:] = [c for c in sq if not (isinstance(c, dict) and "inverter" in c and "sequence" in c["inverter"]
                                       and any(x.get("condition", {}).get("name") == "foe_banked"
                                               for x in c["inverter"]["sequence"]))]
    return fn


def rd_press(rng=7000):
    """offense: behind the foe outside gun range (3,000-`rng` ft, not head-on) keep max thrust (rundown, aim 0)
    instead of the speed-capped press_always - energy is spent on closure, not shed by the power schedule."""
    def fn(t):
        i = idx(t, "gun_track")
        t["selector"][i + 1:i + 1] = [seq(C("behind_foe", aspect_deg=60), NOT(C("is_head_on", hca_deg=90)),
                                          NOT(C("merged", range_ft=3000)), C("merged", range_ft=rng),
                                          action=dict(pursuit="rundown", g_burst=1.0, g_full_ata_deg=20,
                                                      aim_above_ft=0, name="rd_press"))]
    return fn


def gen_v20f():
    return [v19x("okeep", "offense: rd_chase keeps AB when the foe breaks (no banked hand-over)", rd_keep_banked()),
            v19x("orp", "offense: rundown (aim 0) behind the foe at 3-7 kft instead of capped press", rd_press())]


def gen_v20g():
    """defensive break geometry vs RL-grade AB attackers (V19's lag 3,000 ft / aim -500 = split-S at dead six, decel
    to 375 KCAS, killed at ATA 4-11 deg: real rl pd s1213749940, lab rlf_04/rlf_08). The earlier break-aim screens
    (b0/bm15/bp10/bpu, 10-08) used the V18 zoo, which has no precise AB attacker."""
    return [v19x("vbp10", "def_break_lag aim +1,000 (level / climbing break)", brk(aim=1000)),
            v19x("vbp25", "def_break_lag aim +2,500", brk(aim=2500)),
            v19x("vbpure", "def break = pure on the attacker, aim 0", brk(aim=0, pursuit="pure")),
            v19x("vblead", "def break = lead on the attacker, aim 0", brk(aim=0, pursuit="lead")),
            v19x("vbrd", "def break = rundown (max thrust) on the attacker, aim 0", brk(aim=0, pursuit="rundown"))]


def abort_gate(kcas=None, fps=None, rng=None):
    """ext_escape abort sub-gate parameters (V19: above 390 KCAS, closing 150 fps, inside 5,500 ft)."""
    def fn(t):
        _, _, inner = _ext_abort(t)
        for x in inner:
            c = x.get("condition", {})
            if c.get("name") == "above_fighting_speed" and kcas is not None:
                c["kcas"] = kcas
            elif c.get("name") == "closing" and fps is not None:
                c["min_fps"] = fps
            elif c.get("name") == "merged" and rng is not None:
                c["range_ft"] = rng
    return fn


def gen_v20h():
    """a360 neighbourhood in the other two abort parameters (RS stage 1 tuned them WITH the 390-KCAS chatter)."""
    return [v19x("a36r65", "abort 360 KCAS, inside 6,500 ft", abort_gate(360, rng=6500)),
            v19x("a36f100", "abort 360 KCAS, closing 100 fps", abort_gate(360, fps=100)),
            v19x("a36f200", "abort 360 KCAS, closing 200 fps", abort_gate(360, fps=200)),
            v19x("a36r45", "abort 360 KCAS, inside 4,500 ft", abort_gate(360, rng=4500)),
            v19x("a37f100", "abort 370 KCAS, closing 100 fps", abort_gate(370, fps=100)),
            v19x("a36f75", "abort 360 KCAS, closing 75 fps", abort_gate(360, fps=75)),
            v19x("a37f75", "abort 370 KCAS, closing 75 fps", abort_gate(370, fps=75)),
            v19x("a36f50", "abort 360 KCAS, closing 50 fps", abort_gate(360, fps=50))]


def gen_v20i():
    """break aim trend vs RL-grade attackers: +2,500 41 W / +1,000 54 W / V19 -500 146 W (of 240) -> test lower."""
    return [v19x("vbm15", "def_break_lag aim -1,500", brk(aim=-1500)),
            v19x("vbm30", "def_break_lag aim -3,000", brk(aim=-3000)),
            v19x("a36bm15", "a360 + def_break_lag aim -1,500", abort_kcas(360), brk(aim=-1500)),
            v19x("a36bm30", "a360 + def_break_lag aim -3,000", abort_kcas(360), brk(aim=-3000))]


def def_unload(aim=-1000, rng=3000, threat=150):
    """defensive but NOT threatened (attacker's nose 30-60 deg off us: is_defensive 120 but not `threat`), outside
    `rng`: unload and accelerate (extend, aim `aim`) instead of the lag break. a360 vs rlf_04 s1683300320: after the
    first attack the break keeps pulling at 31-56 s (pitch up to +56 deg) with the attacker at ATA 35-45 deg (no
    shot), bleeding 520 -> 200 KCAS; the AB attacker keeps its energy and kills us at 61.8 s with no damage dealt."""
    def fn(t):
        i = idx(t, "def_break_lag")
        t["selector"][i:i] = [seq(C("is_defensive", aspect_deg=120), C("nose_far", ata_deg=120),
                                  NOT(C("is_defensive", aspect_deg=threat)), NOT(C("merged", range_ft=rng)),
                                  action=dict(pursuit="extend", aim_above_ft=aim, name="def_unload"))]
    return fn


def gen_v20j():
    return [v19x("a36du10", "a360 + unload-extend (aim -1,000) when defensive but the attacker cannot shoot (> 3 kft)",
                 abort_kcas(360), def_unload(-1000)),
            v19x("a36du0", "a360 + unload-extend (aim 0) when defensive but the attacker cannot shoot (> 3 kft)",
                 abort_kcas(360), def_unload(0))]


def abort_fast_foe(ff=100, kcas=360, fps=100, rng=5500):
    """second, sticky extension abort for an attacker that stays much faster (foe_faster >= `ff` kt): above `kcas`,
    closing >= `fps`, inside `rng`. V19's own abort (390 KCAS / 150 fps) stays for everything else. Evidence: the
    plain early abort (a36f100: 360 KCAS, 100 fps) gains +0.388 pts/game vs the RL-grade AB family but loses three
    lab-battery perch defenses vs speed-capped attackers (prime x2, tactician; battery 108) - an afterburner attacker
    stays 100+ kt faster than our extension, a capped one (~465 KCAS) does not."""
    def fn(t):
        sq = t["selector"][idx(t, "ext_escape")]["sequence"]
        sq.insert(len(sq) - 1, NOT({"sequence": [C("above_fighting_speed", kcas=kcas), C("closing", min_fps=fps),
                                                 C("merged", range_ft=rng), C("foe_faster", min_kt=ff)]}))
    return fn


def gen_v20k():
    return [v19x("abf90", "V19 + sticky abort when the attacker is >= 90 kt faster (360 KCAS, 100 fps, 5.5 kft)", abort_fast_foe(90)),
            v19x("abf100", "V19 + sticky abort when the attacker is >= 100 kt faster", abort_fast_foe(100)),
            v19x("abf110", "V19 + sticky abort when the attacker is >= 110 kt faster", abort_fast_foe(110))]


def gen_v20l():
    """add-ons on the abf100 base (dual abort), each tested alone before combining."""
    return [v19x("abfbm15", "abf100 + def_break_lag aim -1,500", abort_fast_foe(100), brk(aim=-1500)),
            v19x("abfdu10", "abf100 + unload-extend (aim -1,000) when defensive but unthreatened (> 3 kft)",
                 abort_fast_foe(100), def_unload(-1000)),
            v19x("abfhs", "abf100 + straight head-on (HCA >= 165, 3-6.5 kft) pure stable", abort_fast_foe(100),
                 ho_pure(stable=True))]


def ext_cooldown(wait=20.0):
    """make the extension abort sticky WITHOUT moving V19's detection point (390 KCAS / 150 fps / 5.5 kft): wrap
    ext_escape in a cooldown, so once the extension ends (the abort fired, or the reversal took over) it cannot
    restart for `wait` s. The detection point is what separates attacker types - a speed-capped (~465 KCAS) attacker
    has fallen below 150 fps closure by the time we reach 390, an afterburner one has not (a36f100's early detection
    lost prime x2 / tactician on the lab battery) - while the 0.3 s chatter after the abort is the defect."""
    def fn(t):
        i = idx(t, "ext_escape")
        t["selector"][i] = {"cooldown": {"name": "ext_escape_cd", "wait_s": wait, "child": t["selector"][i]}}
    return fn


def gen_v20m():
    return [v19x("ecd10", "ext_escape cooldown 10 s (V19 abort point kept)", ext_cooldown(10.0)),
            v19x("ecd20", "ext_escape cooldown 20 s (V19 abort point kept)", ext_cooldown(20.0)),
            v19x("ecd30", "ext_escape cooldown 30 s (V19 abort point kept)", ext_cooldown(30.0)),
            v19x("abfcd20", "abf100 + ext_escape cooldown 20 s", abort_fast_foe(100), ext_cooldown(20.0))]


V20 = os.path.join(ROOT, "my_agents", "SUBMIT_apex_v20.yaml")


def v20x(name, note, *fns):
    """ApexV20 + transforms (each fn edits the tree in place)."""
    t = yaml.safe_load(open(V20, encoding="utf-8"))
    for fn in fns:
        fn(t)
    t["agent_name"] = "R4_" + name
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name + ".yaml")
    write_tree(p, f"# ApexV20 variant {name}: {note}\n", t)
    from aircombat.engine.factory import load_policy
    load_policy(p)
    return p


def gen_v21a():
    """V21 (finals league = neutral_duel) candidates on the ApexV20 base: precise straight head-on approach."""
    return [v20x("v21hs", "ApexV20 + straight head-on (HCA >= 165, 3-6.5 kft) pure stable", ho_pure(stable=True))]


def fast_low_break(ff=60, aim=-3000):
    """nose-low break only vs a much faster attacker (foe_faster >= `ff` kt): a copy of def_break_lag in front of it
    with aim `aim`. Real ApexV20 vs red_rl perch_defense s296029404 (acmi17, 10-10): the cooldown held the lag break,
    red_rl climbed with us at ATA 4-7 deg and the break went nose-high (+28 deg, 390 -> 271 kt) - dead at 14.4 s;
    V19's chatter had turned the same break nose-low (-60 deg, 375-390 kt, red ATA 10-12) and survived the attack.
    V19-base nose-low breaks (vbm15/vbm30) helped vs the RL family but were never tried with the held break."""
    def fn(t):
        i = idx(t, "def_break_lag")
        n = copy.deepcopy(t["selector"][i])
        sq = n["sequence"]
        sq.insert(len(sq) - 1, C("foe_faster", min_kt=ff))
        sq[-1]["action"]["aim_above_ft"] = aim
        sq[-1]["action"]["name"] = "def_break_fast"
        t["selector"].insert(i, n)
    return fn


def gen_v21b():
    """R2 candidates on the ApexV20 base: nose-low break (alone, and only vs a much faster attacker)."""
    return [v20x("w_bm15", "ApexV20 + def_break_lag aim -1,500", brk(aim=-1500)),
            v20x("w_bm30", "ApexV20 + def_break_lag aim -3,000", brk(aim=-3000)),
            v20x("w_ffbm15", "ApexV20 + nose-low break (aim -1,500) vs an attacker >= 60 kt faster", fast_low_break(60, -1500)),
            v20x("w_ffbm30", "ApexV20 + nose-low break (aim -3,000) vs an attacker >= 60 kt faster", fast_low_break(60, -3000))]


def tight_low_break(ata=8, ff=60, aim=-1500):
    """nose-low break only while a much faster attacker (foe_faster >= `ff`) holds its nose within `ata` deg of us
    (foe_threat aspect >= 180 - ata). gen_v21b split the proxies: vs the lazy-aim RL family (attacker ATA drifts to
    10-15 deg during our break) nose-low breaks lose (w_ffbm15 -0.042 pts/game, 720 games), vs the tight-tracking
    family they win (w_ffbm15 +0.338 [2-way +0.087, +0.637], 240 games); real red_rl held 4-7 deg through ApexV20's
    break (acmi17 s296029404). The attacker's live aim decides which break keeps us alive."""
    def fn(t):
        fast_low_break(ff, aim)(t)
        sq = t["selector"][idx(t, "def_break_fast")]["sequence"]
        sq.insert(len(sq) - 1, C("foe_threat", aspect_deg=180 - ata))
    return fn


def gen_v21d():
    return [v20x("w_tt6", "ApexV20 + nose-low break (-1,500) vs a >= 60 kt faster attacker aiming within 6 deg", tight_low_break(6)),
            v20x("w_tt8", "ApexV20 + nose-low break (-1,500) vs a >= 60 kt faster attacker aiming within 8 deg", tight_low_break(8)),
            v20x("w_tt10", "ApexV20 + nose-low break (-1,500) vs a >= 60 kt faster attacker aiming within 10 deg", tight_low_break(10))]


def ho_gun(**act):
    """head-on gun phase only: a gun node in front of gun_track for passes (is_head_on 120, in_gun_envelope 3000 ft
    / 30 deg) with the given pure-pursuit settings. FINAL7 defense trade losses (u_examplelike / u_yoyo / u_press:
    both jets damaged, dead at 72-82 s) are decided in the second head-on pass - u_press_1 s3507593345 pass 1 our
    window ATA 10.3 vs its 4.4 deg with plain pure (g_burst 0.6, track_ata 20) against our gun_track (g_burst 1.0,
    track_ata 30). The approach (approach_lead5) is untouched: dropping its lead lost two battery games (11.3)."""
    def fn(t):
        a = dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=0, track_rng_ft=3000, track_ata_deg=30)
        a.update(act)
        a = {k: v for k, v in a.items() if v is not None}      # None drops a default key
        a["name"] = "gun_headon"
        j = idx(t, "gun_track")
        t["selector"][j:j] = [seq(C("in_gun_envelope", range_ft=3000, ata_deg=30), C("is_head_on", hca_deg=120),
                                  action=a)]
    return fn


def gen_v21e():
    return [v20x("h_g6", "ApexV20 + head-on gun phase g_burst 0.6", ho_gun(g_burst=0.6)),
            v20x("h_ta20", "ApexV20 + head-on gun phase track_ata 20", ho_gun(track_ata_deg=20)),
            v20x("h_stab", "ApexV20 + head-on gun phase pure stable", ho_gun(mode="stable", g_full_ata_deg=None,
                                                                           track_rng_ft=None, track_ata_deg=None)),
            v20x("h_gf35", "ApexV20 + head-on gun phase g_full_ata 35", ho_gun(g_full_ata_deg=35))]


def bait(dur=4.0, cd=25.0, rng=6000, close=50, ff=-30, aim=None, kcas=None, floor=None):
    """break off a chase that cannot close: committed `extend` for `dur` s (re-entry blocked `cd` s) when we sit in
    the foe's rear hemisphere beyond `rng`, not closing at `close` fps, and the foe is at most `-ff` kt slower.
    FINAL8 defense no-contacts (84/800): 44 vs `bugout` attackers (extend while our nose is within 30-60 deg of them
    and range > 2.5-6 kft). ApexV20 vs u_leadturn_1__bugout s448587364: the reversal pass reaches 3.9 kft (ATA 20),
    the attacker runs, rd_chase sits 7-9 kft behind at an equal ~770 KCAS for 235 s -> double loss. Turning the nose
    away ends their bugout (their base tree turns back in) and gives the reversal another pass."""
    def fn(t):
        i = idx(t, "rd_chase")
        t["selector"].insert(i, {"commit": {"name": "bait_cmt", "duration_s": dur, "cooldown_s": cd, "child": seq(
            C("behind_foe", aspect_deg=60), NOT(C("merged", range_ft=rng)), NOT(C("closing", min_fps=close)),
            C("foe_faster", min_kt=ff), C("above_fighting_speed", **({} if kcas is None else {"kcas": kcas})),
            *([] if floor is None else [NOT(C("low_altitude", floor_ft=floor, lookahead_s=5.0))]),
            action=dict(pursuit="extend", name="bait_turn", **({} if aim is None else {"aim_above_ft": aim})))}})
    return fn


def gen_v21f():
    """R2 defense no-contacts vs bugout attackers: break off fruitless chases (ApexV20 base)."""
    return [v20x("bt3", "ApexV20 + bait turn (extend 3 s) off a fruitless chase", bait(3.0)),
            v20x("bt6", "ApexV20 + bait turn (extend 6 s) off a fruitless chase", bait(6.0)),
            v20x("bt10", "ApexV20 + bait turn (extend 10 s) off a fruitless chase", bait(10.0))]


def gen_v21h():
    """bt10's 11 losses on bugoutX8 were all our own hard-deck crashes at 73-84 s: the bait fired right after the
    reversal pass, low and slow (5.6 kft, 385 kt, the attacker pulling out of its deck guard faster than us), and the
    extend rolled nose-down through -81 deg. The chase it is meant for runs at 600-770 KCAS: gate on speed and on
    predicted altitude (5 s ahead above `floor`)."""
    return [v20x("bf10", "ApexV20 + bait turn (extend 10 s) off a fast fruitless chase (> 550 KCAS, 5 kft margin)",
                 bait(10.0, kcas=550, floor=5000)),
            v20x("bf15", "ApexV20 + bait turn (extend 15 s) off a fast fruitless chase (> 550 KCAS, 5 kft margin)",
                 bait(15.0, kcas=550, floor=5000)),
            v20x("bf10s", "ApexV20 + bait turn (extend 10 s) off a fast fruitless chase (> 600 KCAS, 5 kft margin)",
                 bait(10.0, kcas=600, floor=5000))]


def gen_v21g():
    """bt10's turn climbed +33 deg (5 kft, 700 -> 460 kt) and the re-chase closed too slowly (10 -> 3.1 kft by 300 s):
    hold the bait level / gently descending (extend's vertical origin is our own altitude) to keep the speed."""
    return [v20x("bl10", "ApexV20 + bait turn (extend 10 s, aim -1,000 ft) off a fruitless chase", bait(10.0, aim=-1000)),
            v20x("bz10", "ApexV20 + bait turn (extend 10 s, aim 0) off a fruitless chase", bait(10.0, aim=0))]


def lead_time(sec):
    """approach_lead5 lead time (V15-V20: 0.5 s)."""
    def fn(t):
        find_action(t, "approach_lead5")["lead_time_s"] = sec
    return fn


def gen_v21c():
    """R2 gunnery on the ApexV20 base. FINAL7 defense losses (83/800) cluster at 72-82 s in head-on gun passes after
    the reversal (u_examplelike_2 14/20 seeds): ecd20 vs u_examplelike_2 s1602878637 pass 2 - ATA 1.2 deg at 4.7 kft,
    approach_lead5 (0.5 s lead) drags it to 13 deg at window entry (damage uses ATA to the CURRENT position) while
    the plain-pure opponent holds 8-10 deg: 62.9 HP taken vs 44.4 dealt. Skipping the lead falls through to
    press_always (pure, g_full 20). v21hs (pure STABLE at HCA >= 165) lost u_yoyo 18 -> 9 W, so no stable mode here."""
    return [v20x("w_ap150", "ApexV20 + approach_lead5 only on oblique passes (HCA < 150)", approach_pure_ho(150)),
            v20x("w_ap135", "ApexV20 + approach_lead5 only on oblique passes (HCA < 135)", approach_pure_ho(135)),
            v20x("w_lead2", "ApexV20 + approach lead 0.2 s", lead_time(0.2)),
            v20x("w_nolead", "ApexV20 without approach_lead5 (pure press through the approach)",
                 lambda t: t["selector"].pop(idx(t, "approach_lead5")))]


# ---- V22: defense vs afterburner attackers (real R2 league, lab/results/real_r2_league.jsonl) ----
def _ext20(t):
    """ApexV20's ext_escape sequence (inside the ext_escape_cd cooldown)."""
    return t["selector"][idx(t, "ext_escape")]["cooldown"]["child"]["sequence"]


def ext_aim(aim):
    """ext_escape aim_above_ft (V20: +1000). Real defenders that survived our afterburner rundown longest ran with AB
    slightly nose-low (pitch -2..-15 deg, 600-670 KCAS at 30 s; ours reaches ~445 KCAS at 10 s near level)."""
    def fn(t):
        find_action(t, "ext_escape")["aim_above_ft"] = aim
    return fn


def ext_noabort():
    """drop the fast-closure abort (>390 KCAS & closing >= 150 fps & < 5,500 ft): extend until 4,000 ft. Real s4158868406
    (start 6.5 kft, +114 kt): the abort fired at ~4.5-5 s vs every afterburner attacker and 9 of them killed us."""
    def fn(t):
        sq = _ext20(t)
        for i, c in enumerate(sq):
            inner = c.get("inverter", {}).get("sequence") if isinstance(c, dict) else None
            if inner and any(x.get("condition", {}).get("name") == "closing" for x in inner if isinstance(x, dict)):
                del sq[i]
                return
        raise KeyError("ext abort")
    return fn


def brk_nose(ata):
    """def_break_lag stays on until our nose is within `ata` deg of the attacker (V20: 120). With 120 the break hands
    over to press_always (pure, aim 0) after ~60 deg of turn and the two alternate (real: 3-7 switches in the first
    60 s in 14 of 17 afterburner losses), the pure pursuit rolls nose-low (-40..-80 deg) at 305-375 KCAS."""
    def fn(t):
        for c in t["selector"][idx(t, "def_break_lag")]["sequence"]:
            if c.get("condition", {}).get("name") == "nose_far":
                c["condition"]["ata_deg"] = ata
    return fn


def gen_v22a():
    """first screen: extension shape / abort, and break hysteresis (ApexV20 base)."""
    return [v20x("x_dfe15", "ApexV20 + extension aim -1,500 ft (dive-extend)", ext_aim(-1500)),
            v20x("x_dfe0", "ApexV20 + extension aim 0", ext_aim(0)),
            v20x("x_noab", "ApexV20 without the fast-closure extension abort (extend to 4,000 ft)", ext_noabort()),
            v20x("x_nab_dfe", "ApexV20 without the fast-closure abort + extension aim -1,500 ft", ext_noabort(),
                 ext_aim(-1500)),
            v20x("x_bn90", "ApexV20 + break held until nose within 90 deg", brk_nose(90)),
            v20x("x_bn60", "ApexV20 + break held until nose within 60 deg", brk_nose(60))]


def brk_ab(aim=-500, gf=20):
    """def_break_lag flown as `rundown` (lead geometry, max thrust, no doctrine power schedule). The lag break is
    throttled back to fighting_kts_hi (375 KCAS) by the power schedule while an afterburner attacker holds 460-500
    (real R2 4158868406 losses, lab rf_02 s4158868406: our speed pinned at 375 from 9 s on)."""
    def fn(t):
        a = find_action(t, "def_break_lag")
        a.clear()
        a.update(pursuit="rundown", g_burst=1.0, g_full_ata_deg=gf, aim_above_ft=aim, name="def_break_lag")
    return fn


def press_ab(kt=60, aspect=60):
    """before press_always: when the foe is >= `kt` faster and we are not in its rear hemisphere, fight with max
    thrust (rundown, aim 0) instead of the power-scheduled pure pursuit."""
    def fn(t):
        i = idx(t, "press_always")
        t["selector"].insert(i, seq(C("foe_faster", min_kt=kt), NOT(C("behind_foe", aspect_deg=aspect)),
                                    action=dict(pursuit="rundown", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=0,
                                                name="press_ab")))
    return fn


def gen_v22b():
    """screen 2: keep energy in the defensive fight (ApexV20 base)."""
    return [v20x("x_brd", "ApexV20 + afterburner break (def_break_lag as rundown, aim -500)", brk_ab()),
            v20x("x_brd0", "ApexV20 + afterburner break (def_break_lag as rundown, aim 0)", brk_ab(aim=0)),
            v20x("x_pab60", "ApexV20 + max-thrust press when the foe is >= 60 kt faster and we are not behind it",
                 press_ab(60)),
            v20x("x_pab100", "ApexV20 + max-thrust press when the foe is >= 100 kt faster and we are not behind it",
                 press_ab(100))]


def ext_dive_if_fast(aim=-1500, close=100, kcas=420):
    """dive-extend only against an afterburner attacker: while extending, once we are above `kcas` KCAS and still
    closed at >= `close` fps (a ~465 KCAS-capped press attacker cannot close that fast on a 420+ KCAS extender), fly
    the extension at `aim` instead of +1,000. Screen 1: unconditional aim -1,500 won ab_cap +16 % but lost press -8 %."""
    def fn(t):
        node = t["selector"][idx(t, "ext_escape")]["cooldown"]
        normal = node["child"]
        dive = copy.deepcopy(normal)
        sq = dive["sequence"]
        sq.insert(len(sq) - 1, C("above_fighting_speed", kcas=kcas))
        sq.insert(len(sq) - 1, C("closing", min_fps=close))
        sq[-1]["action"]["aim_above_ft"] = aim
        sq[-1]["action"]["name"] = "ext_dive"
        node["child"] = {"selector": [dive, normal]}
    return fn


def gen_v22c():
    return [v20x("x_cdfe", "ApexV20 + dive-extend (aim -1,500) only while closed >= 100 fps above 420 KCAS",
                 ext_dive_if_fast()),
            v20x("x_cdfe25", "ApexV20 + dive-extend (aim -2,500) only while closed >= 100 fps above 420 KCAS",
                 ext_dive_if_fast(aim=-2500)),
            v20x("x_dfe5", "ApexV20 + extension aim +500", ext_aim(500)),
            v20x("x_dfem5", "ApexV20 + extension aim -500", ext_aim(-500)),
            v20x("x_dfe0c", "ApexV20 + extension aim 0, dive-extend (aim -1,500) only while closed >= 100 fps above "
                 "420 KCAS", ext_aim(0), ext_dive_if_fast())]


def foe_ab(min_kcas=470, steps=tuple(range(300, 470, 10))):
    """'the foe flies faster than ~`min_kcas` KCAS' - only afterburner pursuits get there (non-AB pursuits are capped
    near 465 KCAS by the doctrine power schedule). The DSL compares speeds only relatively (foe_faster) or our own
    (above_fighting_speed), so OR over our-speed steps K: we > K and foe >= us + (min_kcas - K) => foe > min_kcas
    (misses at most one 10-kt step above min_kcas). Real R2 press attackers never exceeded 466 KCAS in the first
    30 s (lab/results/real_r2_feat.jsonl kt_max30); afterburner attackers pass 470-480 at ~2-4 s."""
    return {"selector": [{"sequence": [C("above_fighting_speed", kcas=k), C("foe_faster", min_kt=min_kcas - k)]}
                         for k in steps if min_kcas - k > 0] +
                        [{"sequence": [NOT(C("above_fighting_speed", kcas=steps[0])),
                                       C("foe_faster", min_kt=min_kcas - steps[0])]}]}


def ext_aim_if_ab(aim=0, min_kcas=470):
    """extension at `aim` only against an afterburner attacker (foe_ab); otherwise V20's +1,000. Screen 1: every lower
    extension aim won 8-16 % vs capped-AB attackers, but changed the press fights by -0.8..-8 % (unconditional)."""
    def fn(t):
        node = t["selector"][idx(t, "ext_escape")]["cooldown"]
        normal = node["child"]
        ab = copy.deepcopy(normal)
        sq = ab["sequence"]
        sq.insert(len(sq) - 1, foe_ab(min_kcas))
        sq[-1]["action"]["aim_above_ft"] = aim
        sq[-1]["action"]["name"] = "ext_ab"
        node["child"] = {"selector": [ab, normal]}
    return fn


def gen_v22d():
    return [v20x("x_abx0", "ApexV20 + extension aim 0 only vs a foe faster than ~470 KCAS (afterburner)",
                 ext_aim_if_ab(0)),
            v20x("x_abx15", "ApexV20 + extension aim -1,500 only vs a foe faster than ~470 KCAS (afterburner)",
                 ext_aim_if_ab(-1500))]


# ---- R3 (provisional: neutral_duel, gun cone 10 deg 0-60 s / 20 deg 60-150 s / 30 deg after; lab/R3_PLAN.md) ----
def phased(t_end, *fns, tag="p1"):
    """time-gated subtree: a copy of the current tree, edited by `fns`, flies for t < `t_end` s; the unedited tree
    afterwards. The DSL has no clock condition, but a `commit` (duration t_end, cooldown 1,000 s) whose child is an
    action succeeds from its first tick for t_end s and fails for the rest of the 300 s game; inside a sequence its
    command is overwritten by the subtree's action (verified 2026-10-13: switch at exactly 60.0 s). Commit timers are
    per node instance and start at the node's first evaluation, so the gate sits at the TOP of the selector, where it
    is evaluated on the first tick."""
    def fn(t):
        early = copy.deepcopy(t)
        for f in fns:
            f(early)
        gate = {"commit": {"name": f"phase_{tag}", "duration_s": float(t_end), "cooldown_s": 1000.0,
                           "child": {"action": {"pursuit": "pure", "name": f"clock_{tag}"}}}}
        t["selector"] = [{"sequence": [gate, {"selector": early["selector"]}]}] + t["selector"]
    return fn


def gen_r3a():
    """R3 screen A: head-on precision (only ATA < 10 deg hurts in the first 60 s), whole game vs first 60 s only."""
    return [v20x("r3_hs", "ApexV20 + straight head-on approach pure stable (HCA >= 165)", ho_pure(stable=True)),
            v20x("r3_p1hs", "ApexV20 + straight head-on approach pure stable for t < 60 s",
                 phased(60, ho_pure(stable=True))),
            v20x("r3_p1hsg", "ApexV20 + straight head-on approach and gun window pure stable for t < 60 s",
                 phased(60, ho_pure(stable=True), gun_stable_ho(160))),
            v20x("r3_p1ap", "ApexV20 + no approach lead on near-straight passes (HCA >= 150) for t < 60 s",
                 phased(60, approach_pure_ho(150)))]


def set_act(name, **kw):
    """set keys on the action named `name` (None deletes a key)."""
    def fn(t):
        a = find_action(t, name)
        for k, v in kw.items():
            if v is None:
                a.pop(k, None)
            else:
                a[k] = v
    return fn


def drop_branch(name):
    def fn(t):
        t["selector"].pop(idx(t, name))
    return fn


def gen_r3b():
    """R3 screen B: add-ons to r3_p1hs (stable straight head-on approach for t < 60 s)."""
    hs = ho_pure(stable=True)
    return [v20x("r3_p1oc", "r3_p1hs + one_circle_slow aim 0 (V20 +700) for t < 60 s",
                 phased(60, hs, set_act("one_circle_slow", aim_above_ft=0))),
            v20x("r3_p1ld", "r3_p1hs + no level_descend dive-chase for t < 60 s",
                 phased(60, hs, drop_branch("level_descend"))),
            v20x("r3_p12hs", "ApexV20 + straight head-on approach pure stable for t < 150 s",
                 phased(150, hs))]


def gen_r3o():
    """R3 (official notice 2026-10-14: ATA limit 5/10/15 deg) - phase-agnostic candidates (the notice asks for trees
    that work in every phase; no commit timers). Baseline (lab/results/r3o_dev.jsonl): 700-39-197X of 936; in the
    no-contact games our best pass ATA is median 22 deg (10 % <= 12.8), 21 of 168 passes missed the limit by < 5 deg,
    33 % of the time is altitude recovery near the deck."""
    return [v20x("r3_ap", "ApexV20 + no approach lead on near-straight passes (HCA >= 150)", approach_pure_ho(150)),
            v20x("r3_hsap", "ApexV20 + straight head-on approach pure stable (HCA >= 165) + no approach lead (HCA >= 150)",
                 ho_pure(stable=True), approach_pure_ho(150)),
            v20x("r3_nold", "ApexV20 without level_descend (dive-chase of a lower foe)", drop_branch("level_descend")),
            v20x("r3_oc0", "ApexV20 + one_circle_slow aim 0 (V20 +700)", set_act("one_circle_slow", aim_above_ft=0)),
            # screen 1 (400 paired cells): oc0 +0.128 [+0.007,+0.255] +25/-8 (fewer no-contacts), hsap +0.113 +42/-27
            # (fewer losses); different nodes -> combine
            v20x("r3_c1", "ApexV20 + one_circle_slow aim 0 + straight head-on pure stable (HCA >= 165) + no approach "
                 "lead (HCA >= 150)", set_act("one_circle_slow", aim_above_ft=0), ho_pure(stable=True),
                 approach_pure_ho(150)),
            v20x("r3_c2", "ApexV20 + one_circle_slow aim 0 + no approach lead (HCA >= 150)",
                 set_act("one_circle_slow", aim_above_ft=0), approach_pure_ho(150))]


# ---- R3 official (2026-10-19): butterfly, gun tiers < 10 deg open from 0 s, < 20 from 60 s, < 30 from 180 s ----
def before(t_end, *fns, tag="e60"):
    """time-gated subtree with the v3.10.0 `elapsed` condition: a copy of the tree edited by `fns` flies until
    `t_end` s, the unedited tree afterwards (replaces the commit-timer trick of `phased`)."""
    def fn(t):
        early = copy.deepcopy(t)
        for f in fns:
            f(early)
        t["selector"] = [{"sequence": [NOT(C("elapsed", min_s=float(t_end))), {"selector": early["selector"]}]}]             + t["selector"]
    return fn


def gen_bf1():
    """butterfly screen 1 (lab/R3_BF_PLAN.md C1): the first head-on pass (~12 s, HCA ~160 deg, both 375 KCAS) decides
    82 % / 37 % of games (won / lost it); won passes = our min ATA 1.3 vs 6.5 deg, lost = 2.2 vs 1.0 deg (V20 baseline,
    lab/results/bf_dev.jsonl). V20's straight-pass gates (HCA >= 165) miss these passes -> HCA 150."""
    return [v20x("bf_hs150", "ApexV20 + head-on approach pure stable (HCA >= 150, 3-6.5 kft)",
                 ho_pure(hca=150, stable=True)),
            v20x("bf_hsap150", "ApexV20 + head-on approach pure stable (HCA >= 150) + no approach lead (HCA >= 150)",
                 ho_pure(hca=150, stable=True), approach_pure_ho(150)),
            v20x("bf_g150", "ApexV20 + gun window pure stable on head-on passes (HCA >= 150)", gun_stable_ho(150)),
            v20x("bf_e60hg", "ApexV20 + until 60 s: head-on approach and gun window pure stable (HCA >= 150)",
                 before(60, ho_pure(hca=150, stable=True), gun_stable_ho(150)))]


def doctrine(**kw):
    """set doctrine fields (V20 flies the defaults: no doctrine block). Global - every branch moves."""
    def fn(t):
        t.setdefault("doctrine", {}).update(kw)
    return fn


def turn_in(action, rng=6000, t_end=20.0, name="bf_turnin"):
    """butterfly opening: until the first merge comes inside `rng` ft (and at most `t_end` s) fly `action`; then the
    normal tree (head-on approach / gun nodes)."""
    def fn(t):
        i = idx(t, "stall_guard") + 1
        t["selector"][i:i] = [seq(NOT(C("elapsed", min_s=t_end)), NOT(C("merged", range_ft=rng)),
                                  action=dict(action, name=name))]
    return fn


def gen_bf2():
    """butterfly screen 2 (lab/R3_BF_PLAN.md C2): doctrine one-at-a-time (turn-in pull, speed band, lift vector,
    G floor) and the opening (max-thrust / low / high turn-in)."""
    return [v20x("bf_d_ipg8", "ApexV20 + doctrine initial_pull_g 8 (7)", doctrine(initial_pull_g=8)),
            v20x("bf_d_ipa150", "ApexV20 + doctrine initial_pull_aspect_deg 150 (120)", doctrine(initial_pull_aspect_deg=150)),
            v20x("bf_d_ipa90", "ApexV20 + doctrine initial_pull_aspect_deg 90 (120)", doctrine(initial_pull_aspect_deg=90)),
            v20x("bf_d_fk350", "ApexV20 + doctrine fighting band 325-350 KCAS (325-375)", doctrine(fighting_kts_hi=350)),
            v20x("bf_d_lv500", "ApexV20 + doctrine lv_above_ft 500 (750)", doctrine(lv_above_ft=500)),
            v20x("bf_d_lv1000", "ApexV20 + doctrine lv_above_ft 1000 (750)", doctrine(lv_above_ft=1000)),
            v20x("bf_d_gmin15", "ApexV20 + doctrine g_min 1.5 (1)", doctrine(g_min=1.5)),
            v20x("bf_d_ata35", "ApexV20 + doctrine ata_target 35/35 (35/50)", doctrine(ata_target_hi=35)),
            v20x("bf_t_ab", "ApexV20 + turn-in at max thrust (rundown, lead 0) until the first merge inside 6 kft",
                 turn_in(dict(pursuit="rundown", lead_time_s=0.0, g_burst=1.0, g_full_ata_deg=20, aim_above_ft=0))),
            v20x("bf_t_lo", "ApexV20 + turn-in aimed 1,500 ft below the foe until the first merge inside 6 kft",
                 turn_in(dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=-1500))),
            v20x("bf_t_hi", "ApexV20 + turn-in aimed 1,500 ft above the foe until the first merge inside 6 kft",
                 turn_in(dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=1500)))]


def before_node(node_name, branch):
    """insert `branch` right before the selector child holding `node_name`."""
    def fn(t):
        i = idx(t, node_name)
        t["selector"][i:i] = [branch]
    return fn


def energy_floor(kcas):
    """unload and descend toward the foe's level when slow and no shot is near (V20 stall_guard fires only at 190
    KCAS; butterfly trace rf_05 s2762119458: after winning pass 1 V20 followed a zoom to 175 kt and floated until the
    20 deg tier opened at 60 s)."""
    return before_node("headon_stable_low", seq(
        C("below_fighting_speed", kcas=kcas), NOT(C("in_gun_envelope", range_ft=4000, ata_deg=20)),
        action=dict(pursuit="lag", lag_dist_ft=1500, aim_above_ft=-1500, g_burst=0.0, g_full_ata_deg=90,
                    name="energy_floor")))


def no_climb(above_ft=2000, aim=-2000):
    """do not follow a climbing foe that is well above: stay below it with speed (no shot inside 10 deg near)."""
    return before_node("headon_stable_low", seq(
        C("foe_above", min_ft=above_ft), C("foe_climbing", min_fps=100),
        NOT(C("in_gun_envelope", range_ft=3000, ata_deg=10)),
        action=dict(pursuit="pure", g_burst=0.5, g_full_ata_deg=20, aim_above_ft=aim, name="no_climb")))


def gen_bf3():
    """butterfly screen 3 (kill speed / energy): V20 wins take median 57 s - after 2 damaging passes 82 vs 19 HP, then
    no hit until the 20 deg tier opens at 60 s (slow vertical fights, rd_gun aims with the default 1.5 s lead)."""
    return [v20x("bf_rdg0", "ApexV20 + rd_gun lead 0 (pure aim at max thrust)", set_act("rd_gun", lead_time_s=0.0)),
            v20x("bf_rdg05", "ApexV20 + rd_gun lead 0.5 s", set_act("rd_gun", lead_time_s=0.5)),
            v20x("bf_ef260", "ApexV20 + energy floor 260 KCAS (unload, aim -1,500) outside 4 kft / 20 deg", energy_floor(260)),
            v20x("bf_ef300", "ApexV20 + energy floor 300 KCAS (unload, aim -1,500) outside 4 kft / 20 deg", energy_floor(300)),
            v20x("bf_nc2000", "ApexV20 + no climb chase (foe > 2 kft above and climbing: stay 2 kft below)", no_climb())]


BFR0 = dict(ti=None, ti_aim=0, ti_rng=6000, ap_lead=0.5, hs=None, oc_aim=700, rdg_lead=None, ef=None, nc=False,
            fk_hi=375, ipa=120, lv=750)          # = ApexV20


def bfr_cfg(rng):
    return dict(ti=rng.choice([None, "ab", "ab", "pure"]), ti_aim=rng.choice([-2500, -1500, -750, 0, 500]),
                ti_rng=rng.choice([4000, 6000, 8000]), ap_lead=rng.choice([0.0, 0.25, 0.5]),
                hs=rng.choice([None, 150, 160]), oc_aim=rng.choice([0, 350, 700]), rdg_lead=rng.choice([None, 0.0, 0.5]),
                ef=rng.choice([None, 260, 300]), nc=rng.random() < 0.5, fk_hi=rng.choice([350, 375]),
                ipa=rng.choice([120, 135, 150]), lv=rng.choice([500, 750, 1000]))


def bfr_build(name, c):
    fns = []
    if c["ti"]:
        act = dict(pursuit="rundown" if c["ti"] == "ab" else "pure", g_burst=1.0, g_full_ata_deg=20,
                   aim_above_ft=c["ti_aim"])
        if c["ti"] == "ab":
            act["lead_time_s"] = 0.0
        fns.append(turn_in(act, rng=c["ti_rng"]))
    if c["ap_lead"] != 0.5:
        fns.append(set_act("approach_lead5", lead_time_s=c["ap_lead"]))
    if c["hs"]:
        fns.append(ho_pure(hca=c["hs"], stable=True))
    if c["oc_aim"] != 700:
        fns.append(set_act("one_circle_slow", aim_above_ft=c["oc_aim"]))
    if c["rdg_lead"] is not None:
        fns.append(set_act("rd_gun", lead_time_s=c["rdg_lead"]))
    if c["ef"]:
        fns.append(energy_floor(c["ef"]))
    if c["nc"]:
        fns.append(no_climb())
    doc = {k: v for k, v, d in (("fighting_kts_hi", c["fk_hi"], 375), ("initial_pull_aspect_deg", c["ipa"], 120),
                                ("lv_above_ft", c["lv"], 750)) if v != d}
    if doc:
        fns.append(doctrine(**doc))
    return v20x(name, "butterfly random search " + ", ".join(f"{k}={v}" for k, v in c.items()), *fns)


def gen_bfrs(n=32, seed=20261022):
    """butterfly random search (lab/R3_BF_PLAN.md): fixed RNG -> reproducible; bfr00 = ApexV20 (null check)."""
    import random as _r
    rng = _r.Random(seed)
    return [bfr_build("bfr00", BFR0)] + [bfr_build(f"bfr{i:02d}", bfr_cfg(rng)) for i in range(1, n)]


def gen_bfc1():
    """butterfly combos of the funnel leaders (bf_fun, 304 paired games each vs V20 245 W): r3_oc0 +0.128 (STRONG_P1
    6 -> 11 /12, TOP 1 -> 5), bf_t_ab +0.115 (delay / oblique / patient styles), bf_t_lo +0.072 (TOP 1 -> 9 but our
    STRONG lineage 27 -> 16 /32: their headon_stable_low fires on a lower foe), bf_hs150 +0.066 (HP +60)."""
    oc = set_act("one_circle_slow", aim_above_ft=0)
    ti = lambda aim, ab=False: turn_in(dict(pursuit="rundown" if ab else "pure", g_burst=1.0, g_full_ata_deg=20,
                                            aim_above_ft=aim, **({"lead_time_s": 0.0} if ab else {})))
    hs = ho_pure(hca=150, stable=True)
    return [v20x("bfc_oc_lo", "ApexV20 + one_circle_slow aim 0 + turn-in 1,500 ft low", oc, ti(-1500)),
            v20x("bfc_oc_lo750", "ApexV20 + one_circle_slow aim 0 + turn-in 750 ft low", oc, ti(-750)),
            v20x("bfc_oc_ab", "ApexV20 + one_circle_slow aim 0 + max-thrust turn-in", oc, ti(0, ab=True)),
            v20x("bfc_oc_ablo", "ApexV20 + one_circle_slow aim 0 + max-thrust turn-in 1,500 ft low", oc, ti(-1500, ab=True)),
            v20x("bfc_oc_hs", "ApexV20 + one_circle_slow aim 0 + head-on pure stable (HCA >= 150)", oc, hs),
            v20x("bfc_oc_lo_hs", "ApexV20 + one_circle_slow aim 0 + turn-in 1,500 ft low + head-on pure stable", oc,
                 ti(-1500), hs),
            v20x("bfc_oc_ab_hs", "ApexV20 + one_circle_slow aim 0 + max-thrust turn-in + head-on pure stable", oc,
                 ti(0, ab=True), hs),
            v20x("bfc_oc_ipa", "ApexV20 + one_circle_slow aim 0 + doctrine initial_pull_aspect_deg 150", oc,
                 doctrine(initial_pull_aspect_deg=150))]


def gen_bf4():
    """butterfly screen 4 (pass-2 turn-around): pass 1 is an even race (~70 HP each vs pure trackers), pass 2 decides.
    Trace V20 vs a4_press_a s1637115724: one_circle_slow (aim +700) climbs to 310 kt while the foe slices down at 375 KCAS;
    whoever settles the nose before 3 kft wins the last ~30 HP. Variants of the turn-around node (r3_oc0 = aim 0)."""
    oc = lambda **kw: set_act("one_circle_slow", **kw)
    return [v20x("bf_oc_m1000", "ApexV20 + one_circle_slow aim -1,000 (slice turn)", oc(aim_above_ft=-1000)),
            v20x("bf_oc_m2000", "ApexV20 + one_circle_slow aim -2,000 (slice turn)", oc(aim_above_ft=-2000)),
            v20x("bf_oc_lead1", "ApexV20 + one_circle_slow lead 1.0 s aim 0 (cut the circle)",
                 oc(pursuit="lead", lead_time_s=1.0, aim_above_ft=0)),
            v20x("bf_oc0_nold", "ApexV20 + one_circle_slow aim 0 + no level_descend", oc(aim_above_ft=0),
                 drop_branch("level_descend")),
            v20x("bf_oc0_ab", "ApexV20 + one_circle_slow aim 0 at max thrust (rundown lead 0)",
                 oc(pursuit="rundown", lead_time_s=0.0, aim_above_ft=0))]


def after_merge(*fns, rng=1500, tag="am"):
    """event gate: a copy of the tree edited by `fns` flies from the first merge inside `rng` ft to the end of the game.
    A commit latches when its child first succeeds and holds for duration_s (300 s = rest of the game); inside the
    sequence its command is overwritten by the edited subtree's action (same mechanism as `phased`)."""
    def fn(t):
        late = copy.deepcopy(t)
        for f in fns:
            f(late)
        latch = {"commit": {"name": f"latch_{tag}", "duration_s": 300.0, "cooldown_s": 0.0,
                            "child": seq(C("merged", range_ft=rng), action=dict(pursuit="pure", name=f"flag_{tag}"))}}
        t["selector"] = [{"sequence": [latch, {"selector": late["selector"]}]}] + t["selector"]
    return fn


def gen_bf5():
    """butterfly screen 5 (pass 2): trace V20 vs a1_noseon_b s1637115724 - pass 1 even (~69 HP each), both split-S,
    pass 2 at 23 s: V20 approach_lead5 (lead 0.5 s) vs the foe's pure rush, foe wins by 4.6 HP. r3_ap (no lead at
    HCA >= 150 all game) was -0.09, so change the approach only AFTER the first merge."""
    return [v20x("bf_am_ap0", "ApexV20 + after the first merge: approach_lead5 lead 0", after_merge(
                set_act("approach_lead5", lead_time_s=0.0))),
            v20x("bf_am_noap", "ApexV20 + after the first merge: no approach_lead5", after_merge(
                drop_branch("approach_lead5"))),
            v20x("bf_am_hs", "ApexV20 + after the first merge: head-on approach pure stable (HCA >= 150)", after_merge(
                ho_pure(hca=150, stable=True)))]


def keep_only(*names):
    """keep only the top-level selector children holding one of `names` (order unchanged)."""
    def fn(t):
        t["selector"] = [n for n in t["selector"] if any(f"name: {k}\n" in yaml.safe_dump(n) for k in names)]
    return fn


def gen_bf6():
    """butterfly LEAN trees: the 3-node pure trackers (a4_press_a/b, a1_noseon_b) beat ApexV20 10/12 each, so test
    stripping V20's head-on approach machinery instead of adding to it. V20 top level: deck_guard, fast_deck_guard,
    stall_guard, ot_gun_track, reverse_in, ext_escape_cd, def_break_lag, rd_gun, rd_chase, gun_track, headon_stable_low,
    approach_lead5, overshoot_control, one_circle_slow, level_descend, press_always."""
    core = ("deck_guard", "fast_deck_guard", "stall_guard", "gun_track", "press_always")
    dfn = ("reverse_in", "ext_escape_cd", "def_break_lag")
    off = ("rd_gun", "rd_chase", "overshoot_control")
    return [v20x("bf_core", "ApexV20 reduced to deck/fast-deck/stall guards + gun_track + press_always", keep_only(*core)),
            v20x("bf_core_def", "bf_core + V20 defensive branches (reverse_in, ext_escape, def_break_lag)",
                 keep_only(*core, *dfn)),
            v20x("bf_core_do", "bf_core + V20 defense + offense (rd_gun, rd_chase, overshoot_control)",
                 keep_only(*core, *dfn, *off)),
            v20x("bf_lean_v20", "ApexV20 without approach_lead5, headon_stable_low, level_descend; one_circle_slow aim 0",
                 drop_branch("approach_lead5"), drop_branch("headon_stable_low"), drop_branch("level_descend"),
                 set_act("one_circle_slow", aim_above_ft=0))]


def lo_hs(ti_aim=-1500, ti_rng=6000, hca=150, oc_aim=0):
    """cycle-1 leader bfc_oc_lo_hs: one_circle_slow aim 0 + pure turn-in aimed below the foe until the first merge
    inside ti_rng + head-on approach pure stable (HCA >= hca)."""
    fns = [turn_in(dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=ti_aim), rng=ti_rng),
           ho_pure(hca=hca, stable=True)]
    if oc_aim is not None:
        fns.insert(0, set_act("one_circle_slow", aim_above_ft=oc_aim))
    return fns


def gen_bfc2():
    """butterfly LOOP cycle 2: neighbourhood of bfc_oc_lo_hs (funnel 287-1-16 = 94.4 % W, HP +68.5, win median 36.8 s,
    paired +0.411 [+0.184,+0.632] vs V20; chosen post hoc among 13 combos -> robustness check) + the other positive
    single changes on top (no level_descend +0.188, initial_pull_aspect 150 +0.178 as combo)."""
    return [v20x("c2_ti1000", "bfc_oc_lo_hs with turn-in aim -1,000", *lo_hs(ti_aim=-1000)),
            v20x("c2_ti2000", "bfc_oc_lo_hs with turn-in aim -2,000", *lo_hs(ti_aim=-2000)),
            v20x("c2_ti2500", "bfc_oc_lo_hs with turn-in aim -2,500", *lo_hs(ti_aim=-2500)),
            v20x("c2_rng4k", "bfc_oc_lo_hs with turn-in until 4 kft", *lo_hs(ti_rng=4000)),
            v20x("c2_rng8k", "bfc_oc_lo_hs with turn-in until 8 kft", *lo_hs(ti_rng=8000)),
            v20x("c2_h140", "bfc_oc_lo_hs with head-on stable gate HCA >= 140", *lo_hs(hca=140)),
            v20x("c2_h160", "bfc_oc_lo_hs with head-on stable gate HCA >= 160", *lo_hs(hca=160)),
            v20x("c2_nooc", "bfc_oc_lo_hs without the one_circle_slow change (aim +700)", *lo_hs(oc_aim=None)),
            v20x("c2_nold", "bfc_oc_lo_hs + no level_descend", *lo_hs(), drop_branch("level_descend")),
            v20x("c2_ipa", "bfc_oc_lo_hs + doctrine initial_pull_aspect_deg 150", *lo_hs(),
                 doctrine(initial_pull_aspect_deg=150))]


def lo_hs_r(rng=6500, hca=150, **kw):
    """lo_hs with the head-on stable approach window starting at `rng` ft (lo_hs: 6,500)."""
    fns = lo_hs(**kw)
    fns[-1] = ho_pure(hca=hca, rng=rng, stable=True)
    return fns


def gen_bfc3():
    """butterfly LOOP cycle 3 (pass 2): stage 2 of bfc_oc_lo_hs (bf_scr x bf_dev6, 918 g, 91.2 % W) - the remaining
    losses vs the real-field families: pass 1 won on damage (our min ATA 0.1-2 vs 5-8 deg, deal 60-80 / take ~59), pass 2
    lost (ours 8-25 vs theirs 1-7 deg). Their stable head-on starts at 5-9 kft, ours at 6.5 kft -> settle the nose earlier."""
    return [v20x("c3_r8k", "bfc_oc_lo_hs with the head-on stable window from 8 kft", *lo_hs_r(8000)),
            v20x("c3_r9k", "bfc_oc_lo_hs with the head-on stable window from 9 kft", *lo_hs_r(9000)),
            v20x("c3_r11k", "bfc_oc_lo_hs with the head-on stable window from 11 kft", *lo_hs_r(11000)),
            v20x("c3_r9k_h140", "bfc_oc_lo_hs with the head-on stable window from 9 kft at HCA >= 140", *lo_hs_r(9000, hca=140)),
            v20x("c3_r9k_g", "bfc_oc_lo_hs window from 9 kft + gun window pure stable on head-on passes (HCA >= 150)",
                 *lo_hs_r(9000), gun_stable_ho(150))]


def gen_bfc3b():
    """turn-in end-range sensitivity around the leader (cycle 2: 4 kft -0.477, 8 kft -0.220 vs 6 kft) - is 6 kft a
    narrow peak (overfitting risk) or the middle of a plateau?"""
    return [v20x("c3_ti5k", "bfc_oc_lo_hs with turn-in until 5 kft", *lo_hs(ti_rng=5000)),
            v20x("c3_ti7k", "bfc_oc_lo_hs with turn-in until 7 kft", *lo_hs(ti_rng=7000))]


def turn_in_once(action, rng=6000, t_end=20.0, name="bf_turnin", merge_ft=1500):
    """turn_in() that can fire ONLY before the first merge: a commit latch (300 s) that starts when the range first
    drops inside `merge_ft` sits first in the sequence under an inverter, so after the merge the branch is dead for the
    rest of the game. Trace bfc_oc_lo_hs vs rf_02 s1637115724 (blue): plain turn_in re-fired at 20 s after the pass-1
    split-S (range > 6 kft again) and kept us 4,000 ft below the foe into a nose-high pass 2 (lost 46:27 lead)."""
    def fn(t):
        i = idx(t, "stall_guard") + 1
        latch = {"commit": {"name": f"{name}_done", "duration_s": 300.0, "cooldown_s": 0.0,
                            "child": seq(C("merged", range_ft=merge_ft), action=dict(pursuit="pure", name=f"{name}_flag"))}}
        t["selector"][i:i] = [{"sequence": [NOT(latch), NOT(C("elapsed", min_s=t_end)), NOT(C("merged", range_ft=rng)),
                                            {"action": dict(action, name=name)}]}]
    return fn


def lo_hs_once(ti_aim=-1500, ti_rng=6000, hca=150, ho_rng=6500):
    return [set_act("one_circle_slow", aim_above_ft=0),
            turn_in_once(dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=ti_aim), rng=ti_rng),
            ho_pure(hca=hca, rng=ho_rng, stable=True)]


def gen_bfc4():
    """butterfly LOOP cycle 4: the leader with the turn-in latched off after the first merge (fix of a re-fire found in
    the rf_02 trace), alone and with the cycle-2/3 ideas that need it."""
    return [v20x("c4_once", "bfc_oc_lo_hs with the turn-in latched off after the first merge", *lo_hs_once()),
            v20x("c4_once_h140", "c4_once with head-on stable gate HCA >= 140", *lo_hs_once(hca=140)),
            v20x("c4_once_r9k", "c4_once with the head-on stable window from 9 kft", *lo_hs_once(ho_rng=9000)),
            v20x("c4_once_nold", "c4_once + no level_descend", *lo_hs_once(), drop_branch("level_descend"))]


def turn_up(aim=2000, pursuit="pure", ata=90, rng=6000, merge_ft=1500, name="bf_turnup"):
    """after the first merge, turn around UPWARD: while the foe is more than `ata` deg off the nose and within `rng`
    ft, aim `aim` ft above it. The merge latch (commit 300 s) sits first in a node right after the guards, so it is
    evaluated every tick and catches the merge. Trace c4_once vs rf_02 s1637115724: after pass 1 (lead 46:27)
    press_always pulled toward a foe slightly below -> split-S 14.6k -> 10.3k ft while the foe turned UP, then dived on
    our nose-high 300 kt pass 2 (lost)."""
    def fn(t):
        i = idx(t, "stall_guard") + 1
        latch = {"commit": {"name": f"{name}_merged", "duration_s": 300.0, "cooldown_s": 0.0,
                            "child": seq(C("merged", range_ft=merge_ft), action=dict(pursuit="pure", name=f"{name}_flag"))}}
        act = dict(pursuit=pursuit, g_burst=1.0, g_full_ata_deg=20, aim_above_ft=aim, name=name)
        if pursuit == "rundown":
            act["lead_time_s"] = 0.0
        t["selector"][i:i] = [{"sequence": [latch, C("nose_far", ata_deg=ata), C("merged", range_ft=rng),
                                            {"action": act}]}]
    return fn


def gen_bfc4b():
    """cycle 4b: upward turn-around after the first merge, on top of c4_once (turn-in latched)."""
    return [v20x("c4_up2k", "c4_once + upward turn-around (aim +2,000) after the first merge", *lo_hs_once(), turn_up(2000)),
            v20x("c4_up3k", "c4_once + upward turn-around (aim +3,000) after the first merge", *lo_hs_once(), turn_up(3000)),
            v20x("c4_up2k_ab", "c4_once + upward turn-around at max thrust (rundown aim +2,000)", *lo_hs_once(),
                 turn_up(2000, pursuit="rundown")),
            v20x("c4_up2k_a120", "c4_once + upward turn-around (aim +2,000) only while the foe is > 120 deg off the nose",
                 *lo_hs_once(), turn_up(2000, ata=120))]


def bf_only(*fns, tag="bfly", ata=127, early_s=1.0):
    """scenario gate: a copy of the tree edited by `fns` flies ONLY in the butterfly scenario, the unedited tree
    everywhere else. No condition names the scenario, but the start geometry does: in butterfly both jets see the foe
    135 deg off the nose (every seed); every other scenario has at least one side at <= 120 deg (2,000 seeds each:
    headon / duel 0-30 both, neutral / neutral_duel 60-120 both, perch: one side 0-30). A commit latch evaluated on the
    first tick (elapsed < early_s) fires when our ATA > ata (nose_far) AND the foe's nose is off us by > ata (aspect =
    180 - foe ATA < 180 - ata, i.e. NOT foe_threat), then holds for the rest of the 300 s game."""
    def fn(t):
        bf = copy.deepcopy(t)
        for f in fns:
            f(bf)
        latch = {"commit": {"name": f"{tag}_mode", "duration_s": 300.0, "cooldown_s": 0.0,
                            "child": seq(NOT(C("elapsed", min_s=early_s)), C("nose_far", ata_deg=ata),
                                         NOT(C("foe_threat", aspect_deg=180 - ata)),
                                         action=dict(pursuit="pure", name=f"{tag}_flag"))}}
        t["selector"] = [{"sequence": [latch, {"selector": bf["selector"]}]}] + t["selector"]
    return fn


def gen_v23():
    """release candidate ApexV23: the gate-passed butterfly leader bfc_oc_lo_hs, active only in butterfly; ApexV20
    unchanged in every other scenario (bfc_oc_lo_hs alone lost -0.732 pts/game on standard-WEZ neutral_duel 620)."""
    return [v20x("v23", "ApexV20 + (butterfly only) one_circle_slow aim 0, turn-in 1,500 ft low, head-on pure stable",
                 bf_only(*lo_hs()))]


def ho_pure_at(anchor, hca=150, rng=6500):
    """ho_pure (straight head-on approach, pure stable) inserted before the selector child `anchor` (for trees that
    have no headon_stable_low, e.g. keep_only cores)."""
    def fn(t):
        i = idx(t, anchor)
        t["selector"][i:i] = [seq(C("is_head_on", hca_deg=hca), C("merged", range_ft=rng), NOT(C("merged", range_ft=3000)),
                                  C("closing", min_fps=600),
                                  action=dict(pursuit="pure", mode="stable", g_burst=1.0, aim_above_ft=0, name="ho_pure"))]
    return fn


def gen_bfc5():
    """butterfly LOOP cycle 5 (after ApexV23): its gate losses vs high-turn-in pure trackers (adv_23) and delayed AB
    attackers (bf_03) are both PASS 2 - pass 1 even, then the foe reaches pass 2 slower / tighter (adv_23 ~200 kt vs
    our ~313) or extends and comes back fast (bf_03), and gets its nose on first (theirs 0.1-7 vs ours 7-25 deg).
    Candidates change the post-merge turn-around on the bfc_oc_lo_hs tree (= ApexV23's butterfly branch)."""
    core = ("deck_guard", "fast_deck_guard", "stall_guard", "gun_track", "press_always")
    lo = turn_in(dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=-1500), rng=6000)
    return [v20x("c5_oclead", "bfc_oc_lo_hs + one_circle_slow lead 1.0 s (cut the circle)", *lo_hs(),
                 set_act("one_circle_slow", pursuit="lead", lead_time_s=1.0)),
            v20x("c5_fk350", "bfc_oc_lo_hs + doctrine fighting band 325-350 KCAS (tighter turn-around)", *lo_hs(),
                 doctrine(fighting_kts_hi=350)),
            v20x("c5_fk340", "bfc_oc_lo_hs + doctrine fighting band 325-340 KCAS", *lo_hs(), doctrine(fighting_kts_hi=340)),
            v20x("c5_amlead", "bfc_oc_lo_hs + after the first merge press_always lead 1.0 s", *lo_hs(),
                 after_merge(set_act("press_always", pursuit="lead", lead_time_s=1.0))),
            v20x("c5_core_lohs", "lean core (guards + gun_track + press_always) + turn-in 1,500 ft low + head-on pure stable",
                 keep_only(*core), lo, ho_pure_at("press_always")),
            v20x("c5_coredef_lohs", "lean core + V20 defense + turn-in low + head-on pure stable",
                 keep_only(*core, "reverse_in", "ext_escape_cd", "def_break_lag"), lo, ho_pure_at("press_always"))]


def deck_low(floor=2000, rec_aim=1500):
    """normal deck guard floor / recovery aim (V20: 2,500 ft, +4,000 ft above the foe). Scrim vs CITYHUNTER 10-25:
    the fight went to 2-4 kft and V23 spent 63-64 % of 300 s in recover_hard_deck, climbing to 4,000 ft above a low
    foe, which then hit it from below once the 30 deg cone opened (233 s, 250 s)."""
    def fn(t):
        node = t["selector"][idx(t, "deck_guard")]["commit"]["child"]["sequence"]
        node[0]["condition"]["floor_ft"] = floor
        node[-1]["action"]["aim_above_ft"] = rec_aim
    return fn


def gen_scrim():
    """scrim candidates (butterfly-only on ApexV20, like ApexV23); lab branches sc_* for regression checks, release
    files via bf_only in my_agents/SCRIM_*.yaml."""
    s1 = [*lo_hs(), deck_low(2000, 1500)]
    s2 = [*lo_hs(), set_act("one_circle_slow", pursuit="lead", lead_time_s=1.0)]
    return [v20x("sc_s1_deck", "bfc_oc_lo_hs + deck guard floor 2,000 ft, recovery aim +1,500 (V20 2,500 / +4,000)", *s1),
            v20x("sc_s2_oclead", "bfc_oc_lo_hs + one_circle_slow lead 1.0 s (cut the circle on pass 2)", *s2)]


def follow_down(aim=-3000, ata=90, below_ft=1000, dive_fps=100, merge_ft=1500, name="bf_follow_down"):
    """VERTICAL SPLIT fix (real scrims vs The_Chase 10-25, s777037865 / s3483118924): at the merge we are nose-up
    (low turn-in -> shooting up), the foe is nose-down; after the merge pure pursuit toward a foe 140 deg behind loops
    us UP and over (pitch +75, 18-21 kft, ~200 kt) while the foe split-S's DOWN at 7.5 G, climbs back and points first
    on pass 2. After the first merge, while the foe is behind (> ata deg), below by > below_ft and diving, aim
    `aim` ft below it so the turn goes down with it. Merge latch as in turn_up()."""
    def fn(t):
        i = idx(t, "stall_guard") + 1
        latch = {"commit": {"name": f"{name}_merged", "duration_s": 300.0, "cooldown_s": 0.0,
                            "child": seq(C("merged", range_ft=merge_ft), action=dict(pursuit="pure", name=f"{name}_flag"))}}
        t["selector"][i:i] = [{"sequence": [latch, C("nose_far", ata_deg=ata), C("foe_below", min_ft=below_ft),
                                            C("foe_diving", min_fps=dive_fps),
                                            {"action": dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20,
                                                            aim_above_ft=aim, name=name)}]}]
    return fn


def gen_scrim2():
    """S3 scrim candidates: turn-in latched at the first merge (c4_once) + follow the foe down in a vertical split."""
    return [v20x("sc_s3_fd3000", "bfc_oc_lo_hs + turn-in latched + follow-down (aim -3,000) in a vertical split",
                 *lo_hs_once(), follow_down(-3000)),
            v20x("sc_s3_fd1500", "bfc_oc_lo_hs + turn-in latched + follow-down (aim -1,500) in a vertical split",
                 *lo_hs_once(), follow_down(-1500))]


def deck_look(look=5.0, g_burst=None):
    """hard deck guard (2,500 ft) armed earlier: linear lookahead `look` s (V20 2.5). Real scrim CITYHUNTER s777037865
    10-26: a nose-low post-merge turn-around at ~4,000 ft, the guard fired at pitch -58 deg / 3,537 ft and the recovery
    still lost ~2,500 ft (hard deck at 49.8 s while ahead 100:58); with 5 s it fires ~1 s earlier at ~-33 deg."""
    def fn(t):
        node = t["selector"][idx(t, "deck_guard")]["commit"]["child"]["sequence"]
        node[0]["condition"]["lookahead_s"] = look
        if g_burst is not None:
            node[-1]["action"]["g_burst"] = g_burst
    return fn


def deck_level(floor=3000, look=6.0, alt=5000, before="stall_guard"):
    """soft deck layer: while the predicted altitude in `look` s is below `floor`, keep chasing the foe horizontally
    but aim at `alt` ft MSL (level the turn-around instead of pulling nose-low into the deck); the hard guard stays."""
    def fn(t):
        i = idx(t, before)
        t["selector"][i:i] = [seq(C("low_altitude", floor_ft=floor, lookahead_s=look),
                                  action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_alt_ft=alt,
                                              name="deck_level"))]
    return fn


def gen_deck():
    """deck-safety candidates on bfc_oc_lo_hs (= ApexV23's butterfly branch); stress test = scenario butterfly_low."""
    return [v20x("dk_la5", "bfc_oc_lo_hs + deck guard lookahead 5 s (V20 2.5)", *lo_hs(), deck_look(5.0)),
            v20x("dk_la4g", "bfc_oc_lo_hs + deck guard lookahead 4 s, recovery g_burst 1.0", *lo_hs(), deck_look(4.0, 1.0)),
            v20x("dk_soft", "bfc_oc_lo_hs + level-off layer (3,000 ft in 6 s -> aim 5,000 ft MSL) above every fight node",
                 *lo_hs(), deck_level()),
            v20x("dk_softg", "bfc_oc_lo_hs + level-off layer (3,000 ft in 6 s -> aim 5,000 ft MSL) below gun_track",
                 *lo_hs(), deck_level(before="ho_pure")),
            v20x("dk_soft_hi", "bfc_oc_lo_hs + level-off layer (3,500 ft in 8 s -> aim 6,000 ft MSL) above every fight node",
                 *lo_hs(), deck_level(3500, 8.0, 6000))]


def early_turn(rng=2000, aim=-300, dur=4.0, cd=15.0, hca=120, name="bf_early_turn"):
    """start the turn-around BEFORE the merge (real scrim The_Chase s225096538 10-26: equal speed 375 kt and equal G
    7.4, but the foe rolled inverted from ~2,100 ft while its nose stayed inside 10 deg, was pulling at the merge and led
    the whole split-S by ~0.5-1 s -> re-entry ATA 1.7 vs our 12 deg). Head-on and closing inside `rng` ft: aim `aim` ft
    off the foe for `dur` s (through the merge), so the lift vector is set before we pass; cooldown `cd` s (15 = every
    head-on pass, 300 = first pass only)."""
    def fn(t):
        k = idx(t, "stall_guard") + 1
        t["selector"].insert(k, {"commit": {"name": name, "duration_s": dur, "cooldown_s": cd,
                                            "child": seq(C("is_head_on", hca_deg=hca), C("merged", range_ft=rng),
                                                         C("closing", min_fps=600),
                                                         action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20,
                                                                     aim_above_ft=aim, name=name))}})
    return fn


def gen_et():
    """early-turn candidates on bfc_oc_lo_hs (= ApexV23's butterfly branch)."""
    v = [("et20_m300", 2000, -300, 15.0), ("et20_m600", 2000, -600, 15.0), ("et25_m300", 2500, -300, 15.0),
         ("et15_m600", 1500, -600, 15.0), ("et20_p300", 2000, 300, 15.0), ("et20_m300_once", 2000, -300, 300.0)]
    return [v20x(n, f"bfc_oc_lo_hs + early turn: head-on inside {r} ft aim {a:+d} ft for 4 s (cooldown {cd:.0f} s)",
                 *lo_hs(), early_turn(r, a, cd=cd)) for n, r, a, cd in v]


def gen_ti():
    """turn-in altitude sweep on bfc_oc_lo_hs (real scrim 10-26 window telemetry: below the foe we pull 2-4 G / AoA 5-9
    deg through the 3,000-500 ft window and hold ATA 2.7-3.6 deg; the foe above, nose falling at ~1 G, holds 1.0-1.4
    -> it stays in the < 2 deg tier (50 vs 37.5 HP/s)). V20-based bf_t_hi lost -0.155 on the funnel; untested on the
    V23 branch and on the strong-like re-entry winners."""
    v = [("ti_m750", -750, 6000), ("ti_0", 0, 6000), ("ti_p750", 750, 6000), ("ti_p1500", 1500, 6000),
         ("ti_r9k", -1500, 9000)]
    return [v20x(n, f"bfc_oc_lo_hs with turn-in aim {a:+d} ft until the first merge inside {r} ft", *lo_hs(ti_aim=a, ti_rng=r))
            for n, a, r in v]


def ext_rev(dur=6.0, cd=300.0, t_end=60.0, name="bf_ext_rev"):
    """extend-then-reverse after a pass (2026-10-27: the lab says V23 wins head-on trades but strong opponents win the
    re-entry TURN; real scrims: equal 375 kt / 7.4 G, the foe leads the turn by 0.5-1 s). Right after a merge (foe
    behind, inside 2,000 ft) and before `t_end` s: `dur` s of `extend` (max thrust, level, away from the foe - most foes
    hold the 375 kt doctrine cap), then the normal tree turns back into another head-on pass. cd 300 = first merge only."""
    def fn(t):
        k = idx(t, "stall_guard") + 1
        t["selector"].insert(k, {"commit": {"name": name, "duration_s": dur, "cooldown_s": cd,
                                            "child": seq(NOT(C("elapsed", min_s=t_end)), C("merged", range_ft=2000),
                                                         C("nose_far", ata_deg=90),
                                                         action=dict(pursuit="extend", aim_above_ft=0, name=name))}})
    return fn


def gen_xr():
    """extend-then-reverse candidates on bfc_oc_lo_hs (= ApexV23's butterfly branch)."""
    v = [("xr6", 6.0, 300.0), ("xr10", 10.0, 300.0), ("xr6_all", 6.0, 20.0), ("xr10_all", 10.0, 25.0)]
    return [v20x(n, f"bfc_oc_lo_hs + extend {d:.0f} s after a merge before 60 s (cooldown {cd:.0f} s), then reverse",
                 *lo_hs(), ext_rev(d, cd)) for n, d, cd in v]


def gen_rs():
    """RE-ENTRY tracking on bfc_oc_lo_hs, active only after the first merge (pass 1 stays ApexV23's). Hard-screen scan
    2026-10-27: vs strong-like foes V23's branch wins pass 1 in 194/228 games (66:37 HP) yet loses 44 of them - the
    re-entry is a head-on pass entered at ATA 18.9 vs the foe's 8.8 (wins: 9.3 vs 13.6). Trace bf_09 s3901614999:
    ho_pure (mode stable) had the nose at 4.5 deg at 5.4 kft, then commanded -0.5..+1.1 G while the ATA grew 7 -> 20
    deg (climbing at 300 kt toward a diving foe, LOS rotating); the foe pulled 4-5.5 G and held 7-9 deg."""
    nost = lambda **kw: [set_act("ho_pure", mode=None, g_full_ata_deg=kw.get("gf", 20), **kw.get("x", {})),
                         set_act("headon_stable_low", mode=None, g_full_ata_deg=kw.get("gf", 20), **kw.get("x", {}))]
    return [v20x("rs_pure", "bfc_oc_lo_hs + after the first merge head-on nodes pure (no stable mode), g_full_ata 20",
                 *lo_hs(), after_merge(*nost(), tag="rs")),
            v20x("rs_lead", "bfc_oc_lo_hs + after the first merge head-on nodes lead 0.5 s (no stable mode)",
                 *lo_hs(), after_merge(*nost(x=dict(pursuit="lead", lead_time_s=0.5)), tag="rs")),
            v20x("rs_drop", "bfc_oc_lo_hs + after the first merge no ho_pure / headon_stable_low (approach_lead5, gun_track)",
                 *lo_hs(), after_merge(drop_branch("ho_pure"), drop_branch("headon_stable_low"), tag="rs"))]


def gen_en():
    """ENERGY after the first merge on bfc_oc_lo_hs (trace bf_09 s3901614999, hard screen 2026-10-27: after pass 1 we
    split-S at the 375 kt doctrine cap with the throttle at 0.2-0.5 (power schedule decel) while the foe loops up on AB
    and stores the energy as altitude; at the re-entry it dives on us from 6 kft above, 271 -> 333 kt, and we climb at
    300 kt with the G backed off for energy -> ATA 2 -> 24 deg). `rundown` lead 0 = pure aim at max thrust (no power
    schedule); fighting_kts_hi raises the cap for the whole tree (doctrine is global)."""
    rd = lambda *names: [set_act(n, pursuit="rundown", lead_time_s=0.0) for n in names]
    return [v20x("en_rd", "bfc_oc_lo_hs + after the first merge press_always / one_circle_slow at max thrust (rundown lead 0)",
                 *lo_hs(), after_merge(*rd("press_always", "one_circle_slow"), tag="en")),
            v20x("en_rd_oc", "bfc_oc_lo_hs + after the first merge one_circle_slow at max thrust (rundown lead 0)",
                 *lo_hs(), after_merge(*rd("one_circle_slow"), tag="en")),
            v20x("en_rd_ld", "bfc_oc_lo_hs + after the first merge press_always / one_circle_slow / level_descend at max thrust",
                 *lo_hs(), after_merge(*rd("press_always", "one_circle_slow", "level_descend"), tag="en")),
            v20x("en_rd_l05", "bfc_oc_lo_hs + after the first merge press_always / one_circle_slow rundown lead 0.5 s",
                 *lo_hs(), after_merge(*[set_act(n, pursuit="rundown", lead_time_s=0.5)
                                         for n in ("press_always", "one_circle_slow")], tag="en"))]
    # doctrine fighting_kts_hi is capped at 375 by the engine (validated range 325-375)


def gen_gl():
    """GUN-WINDOW lead on bfc_oc_lo_hs (real scrim 10-26 pass-1 telemetry: inside 3,000 ft our nose trails the LOS by
    2.7-3.6 deg while pulling 2-4 G - the < 2 deg tier (50 vs 37.5 HP/s) is lost to tracking lag; never tuned: the
    evolution covered approach lead (3-5 kft) and the gun G gains only). gun_track aims lead_time_s ahead."""
    v = [("gl01", 0.1), ("gl02", 0.2), ("gl03", 0.3), ("gl05", 0.5)]
    return [v20x(n, f"bfc_oc_lo_hs + gun_track lead {x} s (pure)", *lo_hs(), set_act("gun_track", pursuit="lead", lead_time_s=x))
            for n, x in v]


def ho_fine(ata=10, g_burst=1.0, t_min=20.0):
    """RE-ENTRY hand-off (loss anatomy 2026-10-27, 16 replayed hard-pool losses): in 13 the stable head-on node (ho_pure /
    headon_stable_low) brought the nose within ~5 deg at 6.5-4 kft, then the foe drifted sideways and stable mode (level-
    priority roll, signed pitch only) never banked to follow -> ATA 12-24 deg at 3 kft (median 14.2 vs foe 6.2). After
    `t_min` s (pass 1 untouched) hand the closing head-on approach to the regulate law once ATA <= `ata` (stable still
    does the big pitch-plane correction, where regulate's initial pull overshoots - why rs_pure lost)."""
    return before_node("ho_pure", seq(C("elapsed", min_s=t_min), NOT(C("nose_far", ata_deg=ata)),
                                      C("is_head_on", hca_deg=120), C("merged", range_ft=6500),
                                      NOT(C("merged", range_ft=3000)), C("closing", min_fps=600),
                                      action=dict(pursuit="pure", g_burst=g_burst, g_full_ata_deg=20, aim_above_ft=0,
                                                  name="ho_fine")))


def gun_latch(ata=1.5, rng=4000, dur=1.8, cd=20.0):
    """PASS-1 window hand-off at the error minimum (gun-window study 2026-10-27: real pass-1 ATA at the fixed 3 kft
    hand-off <= 1.5 deg -> < 2 deg time 5/5, >= 2.1 deg -> 0/19; stable converges at ~3.85 kft then sideslip yaw opens
    the lateral error). Latch the gun_track law for `dur` s once ATA < `ata` inside `rng` ft head-on and closing."""
    return before_node("ho_pure", {"commit": {"name": "ho_gun_latch", "duration_s": dur, "cooldown_s": cd,
                                              "child": seq(C("is_head_on", hca_deg=150),
                                                           C("in_gun_envelope", range_ft=rng, ata_deg=ata),
                                                           C("closing", min_fps=600),
                                                           action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20,
                                                                       aim_above_ft=0, track_rng_ft=3000,
                                                                       track_ata_deg=30, name="gun_track_lock"))}})


def deck_stable(alt=12000):
    """deck recovery unload-roll-pull (DSL audit 2026-10-27): pure + aim 4,000 ft above the FOE pulls along the current
    lift vector while still inverted (-18..-20 deg/s earth nose-down at pitch -60 / roll 154) and tips the lift vector up
    to 79 deg off vertical; stable mode (signed pitch, level-priority roll) + an absolute aim altitude keeps it near
    vertical. Triggers unchanged (trigger changes were rejected)."""
    def fn(t):
        for n in ("recover_hard_deck", "recover_fast_dive"):
            set_act(n, aim_above_ft=None, aim_alt_ft=alt, mode="stable")(t)
    return fn


def dwell(sec):
    def fn(t):
        t["dwell_s"] = sec
    return fn


def gen_hf():
    """cycle 7 (2026-10-27 analyst workflow): re-entry hand-off, pass-1 latch, deck recovery, turn-around G, dwell, g_min."""
    ta = lambda gb: after_merge(*[set_act(n, g_burst=gb) for n in ("press_always", "one_circle_slow", "level_descend")],
                                tag="tb")
    return [v20x("hf10", "bfc_oc_lo_hs + re-entry ho_fine (after 20 s, ATA <= 10 deg -> regulate pure)", *lo_hs(), ho_fine()),
            v20x("hf10_gb0", "bfc_oc_lo_hs + re-entry ho_fine g_burst 0", *lo_hs(), ho_fine(g_burst=0.0)),
            v20x("hf12", "bfc_oc_lo_hs + re-entry ho_fine at ATA <= 12 deg", *lo_hs(), ho_fine(ata=12)),
            v20x("gl15", "bfc_oc_lo_hs + head-on gun latch (ATA < 1.5 inside 4 kft, 1.8 s)", *lo_hs(), gun_latch()),
            v20x("dkst12", "bfc_oc_lo_hs + deck recovery stable, aim 12,000 ft MSL", *lo_hs(), deck_stable(12000)),
            v20x("tb05", "bfc_oc_lo_hs + after the first merge turn-around g_burst 0.5", *lo_hs(), ta(0.5)),
            v20x("dw0", "bfc_oc_lo_hs + dwell_s 0 (default 0.3)", *lo_hs(), dwell(0.0)),
            v20x("gmin125", "bfc_oc_lo_hs + doctrine g_min 1.25", *lo_hs(), doctrine(g_min=1.25))]


def gen_hf2():
    """ho_fine threshold neighbours (hard screen 2026-10-27: ATA 10 +0.124 / gb0 +0.148, ATA 12 -0.008 -> slope check)."""
    return [v20x(f"hf{a}_gb0", f"bfc_oc_lo_hs + re-entry ho_fine at ATA <= {a} deg, g_burst 0", *lo_hs(), ho_fine(ata=a, g_burst=0.0))
            for a in (8, 9)]


def gen_v24():
    """release candidate ApexV24 (cycle 7): the validated butterfly branch hf10_gb0 (ApexV23's bfc_oc_lo_hs + re-entry
    ho_fine g_burst 0) behind the same butterfly-only latch; ApexV20 unchanged in every other scenario."""
    return [v20x("v24", "ApexV20 + (butterfly only) V23 package + re-entry ho_fine g_burst 0",
                 bf_only(*lo_hs(), ho_fine(g_burst=0.0)))]


# ---- R4 (notices 2026-11-01/02, SDK v3.11.0): back_to_back, four energy cells (seed % 4), extend cap 60 s / game ----

def b2b_only(*fns, ata=137, early_s=1.0):
    """R4 scenario gate on a PLAIN ApexV20 tree: back_to_back flies a copy of V20 edited by `fns`, every other
    scenario flies ApexV23 (V20 + bf_only(lo_hs())). The start geometry tells them apart: back_to_back ATA 139.4 deg
    both sides (growing while both fly apart), butterfly 135 exactly (constant on straight flight), others <= 120 on
    one side. The b2b latch sits BEFORE V23's butterfly latch (127 deg would fire at 139 too). Doctrine edits in `fns`
    are lost (only the selector is copied) - the doctrine block is global."""
    def fn(t):
        bb = copy.deepcopy(t)
        for f in fns:
            f(bb)
        bf_only(*lo_hs())(t)
        latch = {"commit": {"name": "b2b_mode", "duration_s": 300.0, "cooldown_s": 0.0,
                            "child": seq(NOT(C("elapsed", min_s=early_s)), C("nose_far", ata_deg=ata),
                                         NOT(C("foe_threat", aspect_deg=180 - ata)),
                                         action=dict(pursuit="pure", name="b2b_flag"))}}
        t["selector"] = [{"sequence": [latch, {"selector": bb["selector"]}]}] + t["selector"]
    return fn


def turn_in_if(cond, action, rng=6000, t_end=20.0, name="bb_turnin"):
    """turn_in with one extra gate condition (e.g. the low energy cells), inserted before any plain turn_in."""
    def fn(t):
        i = idx(t, "stall_guard") + 1
        t["selector"][i:i] = [seq(cond, NOT(C("elapsed", min_s=t_end)), NOT(C("merged", range_ft=rng)),
                                  action=dict(action, name=name))]
    return fn


def gen_bb1():
    """R4 screen 1 (lab/R4_PLAN.md): the turn-around from the back_to_back start, on ApexV23's butterfly package
    (which already flies in back_to_back through its 127-deg latch). bb_v23 = null check (must equal ApexV23)."""
    ti = lambda **kw: dict(dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=-1500), **kw)
    low = C("low_altitude", floor_ft=11000)
    return [v20x("bb_v23", "R4 null: b2b branch = V23 butterfly package", b2b_only(*lo_hs())),
            v20x("bb_ti0", "b2b: V23 package, turn-in aim 0", b2b_only(*lo_hs(ti_aim=0))),
            v20x("bb_tim3k", "b2b: V23 package, turn-in aim -3,000", b2b_only(*lo_hs(ti_aim=-3000))),
            v20x("bb_tip15", "b2b: V23 package, turn-in aim +1,500", b2b_only(*lo_hs(ti_aim=1500))),
            v20x("bb_tilead", "b2b: V23 package, turn-in lead 1.0 s", b2b_only(*lo_hs(),
                 turn_in(ti(pursuit="lead", lead_time_s=1.0), name="bb_turnin"))),
            v20x("bb_tiab", "b2b: V23 package, turn-in at max thrust (rundown lead 0)", b2b_only(*lo_hs(),
                 turn_in(ti(pursuit="rundown", lead_time_s=0.0), name="bb_turnin"))),
            v20x("bb_tisus", "b2b: V23 package, turn-in sustained (g_burst 0)", b2b_only(*lo_hs(),
                 turn_in(ti(g_burst=0.0), name="bb_turnin"))),
            v20x("bb_cell", "b2b: V23 package, low cells (< 11 kft) turn-in aim 0", b2b_only(*lo_hs(),
                 turn_in_if(low, ti(aim_above_ft=0)))),
            v20x("bb_noti", "b2b: V23 package without the turn-in node", b2b_only(lo_hs()[0], lo_hs()[2])),
            v20x("bb_v20", "R4 null: b2b branch = plain ApexV20", b2b_only())]


def gen_bb2():
    """R4 screen 2 (lab/R4_PLAN.md log 11-03): after the turn-around. V23 baseline losses = timeouts / no-contact vs
    patient trees (slow vertical loops, stall_guard at 20 kft, rd_chase cannot close an extending foe) and high-cell
    first passes at 13-25 deg ATA (no 10-deg shot). Energy kept / nose settled earlier, V23 package otherwise."""
    return [v20x("bb_ef260", "b2b: V23 package + energy floor 260 KCAS (unload, aim -1,500) outside 4 kft / 20 deg",
                 b2b_only(*lo_hs(), energy_floor(260))),
            v20x("bb_nc", "b2b: V23 package + no climb chase (foe > 2 kft above and climbing: stay 2 kft below)",
                 b2b_only(*lo_hs(), no_climb())),
            v20x("bb_pa05", "b2b: V23 package, press_always half burst (g_burst 0.5)",
                 b2b_only(*lo_hs(), set_act("press_always", g_burst=0.5))),
            v20x("bb_oc05", "b2b: V23 package, one_circle_slow half burst (g_burst 0.5)",
                 b2b_only(*lo_hs(), set_act("one_circle_slow", g_burst=0.5))),
            v20x("bb_hs9k", "b2b: V23 package, head-on stable window from 9 kft", b2b_only(*lo_hs_r(9000))),
            v20x("bb_h120", "b2b: V23 package, head-on stable gate HCA >= 120", b2b_only(*lo_hs(hca=120))),
            v20x("bb_gsho", "b2b: V23 package + gun window pure stable on head-on passes (HCA >= 150)",
                 b2b_only(*lo_hs(), gun_stable_ho(150)))]


def gen_bb3():
    """R4 screen 3 (lab/R4_PLAN.md log 11-03): the first head-on pass. Real Wild_Turkey scrims 11-02 (4 games, one per
    cell, all lost): ho_pure (mode stable = level-priority roll) rolls wings level and stops turning at 4-5 kft while
    the foe is still turning (bank -57..-61) -> the error goes lateral (RollOff -85..-92, Gtarget 0-1), gun_track
    then re-rolls 80 deg inside the 3 kft window -> our ATA 10-14 deg, foe's 5-7 deg -> we take 58-78 HP, deal 0-53."""
    lo = lo_hs()
    return [v20x("bb_horeg", "b2b: V23 package, head-on approach pure regulated (no stable mode)",
                 b2b_only(lo[0], lo[1], ho_pure(hca=150, stable=False))),
            v20x("bb_hold5", "b2b: V23 package, head-on approach lead 0.5 s regulated",
                 b2b_only(lo[0], lo[1], ho_pure(hca=150, stable=False),
                          set_act("ho_pure", pursuit="lead", lead_time_s=0.5))),
            v20x("bb_hooff", "b2b: V23 package without the head-on stable nodes (ho_pure, headon_stable_low)",
                 b2b_only(lo[0], lo[1], drop_branch("headon_stable_low")))]


def ho_ban(hca=150, rng=6500, bank=45, **act):
    """head-on approach regulated (lift vector rolled onto the error) while the foe is banked >= `bank`, before the
    stable ho_pure: stable mode stops turning against a foe that keeps turning (real scrims 11-02), the regulator
    corkscrews against a wings-level foe once ATA ~ 0 (probes vs V23, c3). Needs ho_pure in the tree."""
    def fn(t):
        a = dict(dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=0), **act, name="ho_ban")
        i = idx(t, "ho_pure")
        t["selector"][i:i] = [seq(C("is_head_on", hca_deg=hca), C("merged", range_ft=rng),
                                  NOT(C("merged", range_ft=3000)), C("closing", min_fps=600),
                                  C("foe_banked", min_deg=bank), action=a)]
    return fn


def gen_bb4():
    """R4 screen 3 with gen_bb3's bb_horeg (lab/R4_PLAN.md log 11-03): head-on mode by foe bank - regulated vs a turning foe, stable vs a
    wings-level one (the plain swaps of screen 3 / the probes fix one case and break the other)."""
    return [v20x("bb_hoban", "b2b: V23 package, head-on regulated while foe bank >= 45 (stable otherwise)",
                 b2b_only(*lo_hs(), ho_ban())),
            v20x("bb_hob30", "b2b: V23 package, head-on regulated while foe bank >= 30 (stable otherwise)",
                 b2b_only(*lo_hs(), ho_ban(bank=30))),
            v20x("bb_hobl", "b2b: V23 package, head-on lead 0.5 s regulated while foe bank >= 45 (stable otherwise)",
                 b2b_only(*lo_hs(), ho_ban(pursuit="lead", lead_time_s=0.5))),
            v20x("bb_t3ban", "b2b: bb_tim3k (turn-in aim -3,000) + head-on regulated while foe bank >= 45",
                 b2b_only(*lo_hs(ti_aim=-3000), ho_ban()))]


def gen_bb5():
    """R4 real-scrim set (user 11-04 "do not trust the lab results"): bb_tim3k's turn-in + bb_horeg's regulated head-on,
    the two changes aimed at the real 11-02 Wild_Turkey losses. Selection by real scrims, lab only as a no-regression floor."""
    lo = lo_hs(ti_aim=-3000)
    return [v20x("bb_t3reg", "b2b: bb_tim3k (turn-in aim -3,000) + head-on pure regulated (no stable mode)",
                 b2b_only(lo[0], lo[1], ho_pure(hca=150, stable=False)))]


def reg_ho(ti_aim=-1500, rng=6500, **act):
    """V23 b2b package with the head-on approach regulated (no stable mode) from `rng` ft; act overrides the action."""
    fns = lo_hs(ti_aim=ti_aim)
    fns[-1] = ho_pure(hca=150, rng=rng, stable=False)
    if act:
        fns.append(set_act("ho_pure", **act))
    return b2b_only(*fns)


def gen_r4c1():
    """R4 loop cycle 1 (lab/R4_PLAN.md 6): real V23 b2b = 1-7, pass 1 lost 8/8 (foe nose-on first: entry ATA 5-7 vs
    ours 8-11 at 3 kft, foe 500-1,000 ft higher). Levers: head-on regulated (keep turning onto the error), arrival
    altitude (turn-in aim), nose settled earlier (window from 9 kft), lead."""
    return [v20x("c1_reg", "b2b: head-on regulated (= bb_horeg)", reg_ho()),
            v20x("c1_reg_m3k", "b2b: turn-in aim -3,000 + head-on regulated (= bb_t3reg)", reg_ho(ti_aim=-3000)),
            v20x("c1_reg_ti0", "b2b: turn-in aim 0 + head-on regulated", reg_ho(ti_aim=0)),
            v20x("c1_reg_tip", "b2b: turn-in aim +1,500 + head-on regulated", reg_ho(ti_aim=1500)),
            v20x("c1_reg_r9k", "b2b: head-on regulated from 9 kft", reg_ho(rng=9000)),
            v20x("c1_reg_ti0_r9k", "b2b: turn-in aim 0 + head-on regulated from 9 kft", reg_ho(ti_aim=0, rng=9000))]


CELL_CONDS = {0: [NOT(C("low_altitude", floor_ft=12000)), NOT(C("below_fighting_speed", kcas=370))],
              1: [NOT(C("low_altitude", floor_ft=12000)), C("below_fighting_speed", kcas=370)],
              2: [C("low_altitude", floor_ft=12000), NOT(C("below_fighting_speed", kcas=370))],
              3: [C("low_altitude", floor_ft=12000), C("below_fighting_speed", kcas=370)]}


def b2b_cells(cell_fns, ata=137, early_s=1.0):
    """b2b_only with one branch per start energy cell, latched on the first tick (cells: alt 15-20k / 6-9k ft, speed
    420-450 / 280-320 KCAS -> split at 12,000 ft and 370 KCAS, >= 50 kt / 3,000 ft margin; read only before 1 s).
    cell_fns: {cell: [fns]} on plain V20; elsewhere ApexV23 exactly."""
    def fn(t):
        branches = []
        for cell in range(4):
            bb = copy.deepcopy(t)
            for f in cell_fns[cell]:
                f(bb)
            latch = {"commit": {"name": f"b2b_c{cell}", "duration_s": 300.0, "cooldown_s": 0.0,
                                "child": seq(NOT(C("elapsed", min_s=early_s)), C("nose_far", ata_deg=ata),
                                             NOT(C("foe_threat", aspect_deg=180 - ata)), *CELL_CONDS[cell],
                                             action=dict(pursuit="pure", name=f"b2b_flag_c{cell}"))}}
            branches.append({"sequence": [latch, {"selector": bb["selector"]}]})
        bf_only(*lo_hs())(t)
        t["selector"] = branches + t["selector"]
    return fn


def gen_r4c2():
    """R4 loop cycle 2 (lab/R4_PLAN.md 6, pass scan 11-05 tt_scan): pass 1 won-lost per cell (24 g) bb_tim3k c0 11-11,
    c1 19-3, c2 24-0, c3 3-20; bb_horeg c0 24-0, c1 3-5, c2 4-18, c3 16-4 -> each fix wins different cells; the
    combo t3reg loses in 3 cells. Cell-adaptive: regulated head-on in c0/c3, turn-in -3,000 in c1/c2."""
    reg = lambda: [*lo_hs()[:2], ho_pure(hca=150, stable=False)]
    m3k = lambda: list(lo_hs(ti_aim=-3000))
    return [v20x("c2_mix", "b2b by start cell: c0/c3 head-on regulated (bb_horeg), c1/c2 turn-in -3,000 (bb_tim3k)",
                 b2b_cells({0: reg(), 1: m3k(), 2: m3k(), 3: reg()})),
            v20x("c2_null", "b2b by start cell, all cells = V23 package (latch null check)",
                 b2b_cells({c: list(lo_hs()) for c in range(4)}))]


def pre_track(hand_ft=5000, hca=120):
    """end the stable head-on nodes (ho_pure, headon_stable_low) at `hand_ft` and fly a REGULATED pure approach from
    there to 3,000 ft. Real scrims 11-02/04 (lab/r2_tools/gunwin.py): stable mode rolls wings level with the error
    77-85 deg off the lift vector (Gtarget ~0.9) -> ATA 3 -> 10 deg by 3 kft, then gun_track must roll ~100 deg inside
    the window (1.1 s at 11-12.5 deg, just outside the 10-deg cone). Rolling onto the error before the window keeps the
    nose inside it."""
    def fn(t):
        for nm in ("ho_pure", "headon_stable_low"):
            node = t["selector"][idx(t, nm)]
            for c in node["sequence"]:
                inv = c.get("inverter", {}).get("condition", {})
                if inv.get("name") == "merged" and inv.get("range_ft") == 3000:
                    inv["range_ft"] = hand_ft
        i = idx(t, "headon_stable_low")
        t["selector"][i:i] = [seq(C("is_head_on", hca_deg=hca), C("merged", range_ft=hand_ft),
                                  NOT(C("merged", range_ft=3000)), C("closing", min_fps=600),
                                  action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=0,
                                              name="pre_track"))]
    return fn


def gen_r4c3():
    """R4 loop cycle 3 (lab/R4_PLAN.md 6): tracking continuity on the leader bb_tim3k. pre_track = regulated hand-off
    before the gun window; apure = approach_lead5 flown pure (damage is scored on ATA to the CURRENT position: lead
    0.5 s holds ATA 11-15 deg in the real passes 2-3 while only the 10-deg cone is open)."""
    lo = lambda: list(lo_hs(ti_aim=-3000))
    apure = set_act("approach_lead5", pursuit="pure", lead_time_s=None)
    return [v20x("c3_pre5", "bb_tim3k + regulated pre-track 5,000-3,000 ft", b2b_only(*lo(), pre_track(5000))),
            v20x("c3_pre4", "bb_tim3k + regulated pre-track 4,000-3,000 ft", b2b_only(*lo(), pre_track(4000))),
            v20x("c3_apure", "bb_tim3k + approach_lead5 flown pure", b2b_only(*lo(), apure)),
            v20x("c3_pre5_apure", "bb_tim3k + pre-track 5,000 ft + approach pure",
                 b2b_only(*lo(), pre_track(5000), apure))]


def ti_gate(cond):
    """add `cond` to the bf_turnin sequence (the low-aim turn-in then ends as soon as `cond` fails; press_always,
    pure aim 0, takes over)."""
    def fn(t):
        t["selector"][idx(t, "bf_turnin")]["sequence"].insert(0, cond)
    return fn


def gen_r4c4():
    """R4 loop cycle 4 (lab/R4_PLAN.md 6): turn-in aim-offset fix on bb_tim3k. Trace tim3k vs tt_evo1 tt_26/10/04
    s3437062131 (c3, 11 of tim3k's 35 tt_hard1 losses on that start): the turn-in aims 3,000 ft BELOW the foe, and at
    the short ranges of a slow tight turn (7-9 kft) that is a 20-25 deg angular offset -> ATA stalls at ~28 deg for 3 s
    with Gtarget falling to 1.7 while the foe pulls straight to ATA 0; then ho_pure (stable) rolls wings level with the
    error 80 deg off the lift vector and we enter the window at ATA 7-9 vs 0-1 (pass-1 kill on us). Fixes, both
    geometric (no seed/opponent fitting): end the low aim once the nose is within X deg (nose_far gate), or once the
    range is inside R (longer ti_rng: the offset angle atan(3000/R) stays <= 18-20 deg)."""
    lo = lambda **kw: list(lo_hs(ti_aim=-3000, **kw))
    nf = lambda a: ti_gate(C("nose_far", ata_deg=a))
    return [v20x("c4_nf25", "bb_tim3k + low turn-in only while ATA > 25", b2b_only(*lo(), nf(25))),
            v20x("c4_nf35", "bb_tim3k + low turn-in only while ATA > 35", b2b_only(*lo(), nf(35))),
            v20x("c4_r8k", "bb_tim3k + low turn-in until 8 kft", b2b_only(*lo(ti_rng=8000))),
            v20x("c4_r9k", "bb_tim3k + low turn-in until 9 kft", b2b_only(*lo(ti_rng=9000))),
            v20x("c4_nf35_pre4", "c4_nf35 + regulated pre-track 4,000-3,000 ft", b2b_only(*lo(), nf(35), pre_track(4000))),
            v20x("c4_r9k_pre4", "c4_r9k + regulated pre-track 4,000-3,000 ft", b2b_only(*lo(ti_rng=9000), pre_track(4000))),
            # NOTE: lo(...)[0] is set_act("one_circle_slow") - the three *_reg* candidates fly NO b2b turn-in (found
            # after the run; names kept so the result rows stay keyed). trace c4_r9k vs tt_26 s3437062131: ATA 3.6 deg at 5.4 kft, then ho_pure (stable) rolls -66 -> -8 deg with
            # the target in the turn plane (RollOff -67 -> -98, Gtarget -1) -> ATA 24 deg at 2.6 kft, 0 HP dealt in pass 1
            v20x("c4_r9k_reg", "NO b2b turn-in (lo_hs()[0] is the one_circle_slow edit) + head-on pure regulated (no stable mode)",
                 b2b_only(lo(ti_rng=9000)[0], ho_pure(hca=150, stable=False))),
            v20x("c4_r9k_reg_pre5", "c4_r9k_reg (no turn-in) + regulated pre-track 5,000-3,000 ft",
                 b2b_only(lo(ti_rng=9000)[0], ho_pure(hca=150, stable=False), pre_track(5000))),
            # trace c4_r9k_reg vs tt_26 s3437062131: ATA 0.8 deg at 5.4 kft, then the regulated pull keeps 6.5 g past the
            # target (RollOff flips to -176) -> overshoot, ATA 26 deg at 3.7 kft. Gentler gain (G saturates at 40 deg).
            v20x("c4_r9k_reg40", "c4_r9k_reg (no turn-in) with the head-on gain halved (g_full_ata_deg 40)",
                 b2b_only(lo(ti_rng=9000)[0], ho_pure(hca=150, stable=False), set_act("ho_pure", g_full_ata_deg=40))),
            v20x("c4_r9k_reg40_pre5", "c4_r9k_reg40 (no turn-in) + regulated pre-track 5,000-3,000 ft at g_full_ata_deg 40",
                 b2b_only(lo(ti_rng=9000)[0], ho_pure(hca=150, stable=False), set_act("ho_pure", g_full_ata_deg=40),
                          pre_track(5000), set_act("pre_track", g_full_ata_deg=40)))]


def gen_r4c5():
    """R4 loop cycle 5: start-cell split on bb_tim3k. c0 (15-20k ft, 420-450 KCAS) flies the c4_r9k_reg package (no
    b2b turn-in + regulated head-on): tt_hard1 c0 32/32 for all three *_reg* variants (+1.125 vs V23, pass-1 kills
    42-48 vs tim3k 25), tt_dev pass scan c0 bb_horeg 24-0; slow cells lose with it (c3 -1.31) -> c1/c2/c3 stay
    bb_tim3k. Tested on the fresh tt_evo2 pool (unseen when the split was chosen)."""
    reg = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False)]
    m3k = lambda: list(lo_hs(ti_aim=-3000))
    return [v20x("c5_c0reg", "b2b by start cell: c0 no turn-in + regulated head-on (c4_r9k_reg), c1-c3 bb_tim3k",
                 b2b_cells({0: reg(), 1: m3k(), 2: m3k(), 3: m3k()}))]


def gen_r4c6():
    """R4 loop cycle 6: slow-cell head-on hold. tt_evo2: c5_c0reg (= bb_tim3k in c1-c3) 87 % W, c1 2.20 / c3 2.39 pts/g;
    pass 1 is a near-pure head-on (HCA ~170) - tim3k trades ~55 / 55 HP (window ATA 7 vs foe 1.5). Trace c4_r9k_reg vs
    tt_26 s3437062131 (c3): at 5.9 kft Gtarget jumps 2.3 -> 6.5 in ANY node (ho_pure, press_always; mode
    control_zone, g_burst 0, g_full_ata_deg 40 identical) -> ATA 0.8 deg at 5.4 kft, then RollOff flips to +-178 and
    the 6.5 g pull goes on through the target (ATA 26 deg by 3.7 kft). The jump is the doctrine slant band
    (slant_ft_lo/hi, default 4,000-6,000 ft): lo = hi = 4,000 -> no jump, ATA creeps 9 -> 6.3 deg at 3 kft (tier 0.75);
    band 4,000-4,500 -> pull at 4.3 kft, ATA 0.4 deg at 3.7 kft, then proportional hold 0.6-1.2 deg through the window
    (foe 100 -> 1.2 HP in pass 1); band 4,000-5,000 -> overshoots again (ATA 0.7 at 4.3 kft, flip). Doctrine is GLOBAL
    (every branch, every phase) -> full-game test. Generic: one doctrine field, no opponent fitting."""
    reg = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False)]
    m3k = lambda: list(lo_hs(ti_aim=-3000))
    c5 = lambda: b2b_cells({0: reg(), 1: m3k(), 2: m3k(), 3: m3k()})
    allreg = lambda: b2b_cells({c: reg() for c in range(4)})
    return [v20x("c6_s45", "c5_c0reg + doctrine slant band 4,000-4,500 ft", c5(), doctrine(slant_ft_lo=4000, slant_ft_hi=4500)),
            v20x("c6_s4", "c5_c0reg + doctrine slant band 4,000-4,000 ft (no band)", c5(), doctrine(slant_ft_lo=4000, slant_ft_hi=4000)),
            v20x("c6_r45", "no turn-in + regulated head-on in all cells + slant band 4,000-4,500 ft", allreg(),
                 doctrine(slant_ft_lo=4000, slant_ft_hi=4500)),
            v20x("c6_r4", "no turn-in + regulated head-on in all cells + slant band 4,000-4,000 ft (no band)", allreg(),
                 doctrine(slant_ft_lo=4000, slant_ft_hi=4000))]


def gen_r4c7():
    """R4 loop cycle 7: slow-speed gun-track G. Replays of c5_c0reg losses (tt_evo2 tt_11 s422035165) and real scrims
    (the_chase / CITYHUNTER c3): later passes stall 14-17 deg off in gun_track at 2.5 -> 1.1 kft while Gtarget is
    only 3.2-4.4 g (Nz ~4). L2 shows gmode=energy_backoff: below fighting_kts_lo (325 KCAS) the backoff overrides every
    G state, the gun-track floor included (docs/ACMI_MESSAGES gmode). Doctrine energy_backoff_floor (default 0.5,
    open [0.3, 0.8]): probe on that seed 0.3 = default (identical game), 0.8 flips the loss to a win (51 HP).
    One game only -> batch on the fresh pool tt_evo4 x b2b_dev8b. Doctrine is GLOBAL (deck fight and defense also
    keep more G -> energy cost is the risk). Generic: one doctrine field, no opponent fitting."""
    reg = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False)]
    m3k = lambda: list(lo_hs(ti_aim=-3000))
    c5 = lambda: b2b_cells({0: reg(), 1: m3k(), 2: m3k(), 3: m3k()})
    allreg = lambda: b2b_cells({c: reg() for c in range(4)})
    s45 = dict(slant_ft_lo=4000, slant_ft_hi=4500)
    return [v20x("c7_f8", "c5_c0reg + energy_backoff_floor 0.8", c5(), doctrine(energy_backoff_floor=0.8)),
            v20x("c7_f65", "c5_c0reg + energy_backoff_floor 0.65", c5(), doctrine(energy_backoff_floor=0.65)),
            v20x("c7_s45f8", "c6_s45 + energy_backoff_floor 0.8", c5(), doctrine(energy_backoff_floor=0.8, **s45)),
            v20x("c7_r45f8", "c6_r45 + energy_backoff_floor 0.8", allreg(), doctrine(energy_backoff_floor=0.8, **s45)),
            v20x("c7_r4f8", "c6_r4 + energy_backoff_floor 0.8 (added 11-05: c6_r4 best on tt_evo2 + tt_hard1)", allreg(),
                 doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4000))]


def gen_r4c7b():
    """R4 loop cycle 7b: c1 pass-1 alignment of the no-turn-in variants. c6_r4 (best on tt_evo2 + tt_hard1) loses 14 of
    64 c1 games on tt_evo2, 13 of them the same way: pass-1 window ATA 8-10 vs foe 0-3 deg (we deal ~50, take ~65).
    Trace c6_r4 vs tt_evo2 tt_04 s422035165: level_descend (aim -2,000, energy_backoff 2 g) holds until 6 kft and the
    nose drifts 10 -> 18 deg off; ho_pure (regulated) from 6 kft closes to 9 deg by 4.4 kft and then PLATEAUS at 9.0 deg
    to 1 kft - regulate / track_lock at 2.8 g only matches the LOS rate, the residual error never closes. The foe's
    head-on starts at 8.25 kft and is at 3 deg by 4 kft. Floor 0.8 = identical game (not a backoff problem here).
    Fix candidates (generic: start the regulated head-on earlier / drop the low-aim descent): ho_pure from 9 kft,
    no level_descend, both. Probe (11-05): h9 = identical game (level_descend wins the selector first); no
    level_descend flips that loss (W 34 HP, pass-1 ATA 6.8) and 9 of 10 c6_r4 loss games (c1 x8, c3 x2). Loss games
    only -> regression to the mean; batch decides."""
    reg9 = lambda: [lo_hs()[0], ho_pure(hca=150, rng=9000, stable=False)]
    reg = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False)]
    s4 = doctrine(slant_ft_lo=4000, slant_ft_hi=4000)
    return [v20x("c7_r4h9", "c6_r4 with the regulated head-on from 9 kft", b2b_cells({c: reg9() for c in range(4)}), s4),
            v20x("c7_r4nl", "c6_r4 without level_descend (b2b cell branches)",
                 b2b_cells({c: reg() + [drop_branch("level_descend")] for c in range(4)}), s4),
            v20x("c7_r4h9nl", "c6_r4 with the head-on from 9 kft and without level_descend (b2b cell branches)",
                 b2b_cells({c: reg9() + [drop_branch("level_descend")] for c in range(4)}), s4),
            v20x("c7_r45nl", "c6_r45 without level_descend (b2b cell branches)",
                 b2b_cells({c: reg() + [drop_branch("level_descend")] for c in range(4)}),
                 doctrine(slant_ft_lo=4000, slant_ft_hi=4500)),
            v20x("c7_r4nlf8", "c7_r4nl + energy_backoff_floor 0.8",
                 b2b_cells({c: reg() + [drop_branch("level_descend")] for c in range(4)}),
                 doctrine(slant_ft_lo=4000, slant_ft_hi=4000, energy_backoff_floor=0.8))]


def gen_r4c7c():
    """R4 loop cycle 7c: deck crash after pass 1 in the low cells. c6_r4 vs tt_evo2 tt_08 s3437062131 (c3, 3 of its
    tt_evo2 c3 losses are this seed, condition hard_deck): even pass 1 (27 / 26 HP), then press_always at 2,950 ft
    pulls 6.4 g with the lift vector down (roll -151, pitch -9 -> -23); deck_guard (floor 2,500 ft, lookahead 2.5 s)
    fires at 2,870 ft with pitch -35 and roll -140, rolls out while still pulling: pitch -59, 440 ft/s sink, through
    1,000 ft. The 2.5 s lookahead is short for a 60 deg dive (docs/REFERENCE low_altitude: lookahead scales the
    trigger with the sink rate, level flight unchanged). Candidates: c7_r4nl (cycle-7b leader probe) + lookahead
    4 / 5 s inside the b2b cell branches. Generic: one condition parameter, no opponent fitting."""
    reg = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    s4 = doctrine(slant_ft_lo=4000, slant_ft_hi=4000)
    look = lambda la: (lambda t: set_deck(t, la))
    return [v20x("c7_r4nl_dl4", "c7_r4nl + deck_guard lookahead 4 s", b2b_cells({c: reg() + [look(4.0)] for c in range(4)}), s4),
            v20x("c7_r4nl_dl5", "c7_r4nl + deck_guard lookahead 5 s", b2b_cells({c: reg() + [look(5.0)] for c in range(4)}), s4)]


def gen_r4c8():
    """R4 loop cycle 8 PROBES: the regulated-approach plateau. c6_r4 / c7_r4nl pass-1 window ATA settles at a constant
    6.8-9 deg (tt_04 s422035165: 9.0 deg from 4.4 kft to 1 kft, regulate / track_lock 2.8 g) - a proportional law on the
    nose -> current-position error only matches the LOS rate, it never removes the lag. Lead pursuit aims at the
    future position (docs/REFERENCE: lead closes that gap). Candidates on c7_r4nl (b2b cell branches): head-on lead
    0.5 / 1.0 s, and head-on + gun_track lead 0.5 s. Generic pursuit choice, no opponent fitting."""
    def reg(ho_kw, gun_kw=None):
        f = [lo_hs()[0], ho_pure(hca=150, stable=False, **ho_kw), drop_branch("level_descend")]
        if gun_kw:
            f.append(set_act("gun_track", **gun_kw))
        return f
    s4 = doctrine(slant_ft_lo=4000, slant_ft_hi=4000)
    L = lambda x: dict(pursuit="lead", lead_time_s=x)
    return [v20x("c8_hl5", "c7_r4nl + head-on lead 0.5 s", b2b_cells({c: reg(L(0.5)) for c in range(4)}), s4),
            v20x("c8_hl10", "c7_r4nl + head-on lead 1.0 s", b2b_cells({c: reg(L(1.0)) for c in range(4)}), s4),
            v20x("c8_hgl5", "c7_r4nl + head-on and gun_track lead 0.5 s", b2b_cells({c: reg(L(0.5), L(0.5)) for c in range(4)}), s4)]


def low_yoyo(aim=-2500, ff=25, floor=5000, look=4.0):
    """low yo-yo before the default press_always: slower than the foe (foe_faster >= ff kt) AND below fighting speed AND
    nose far off (> 60 deg) -> pure pull aimed `aim` ft below the foe: lift vector below the horizon, gravity adds speed
    (energy_backoff releases above fighting_kts_lo) and turn rate. Not near the deck (low_altitude floor / lookahead
    inverted; the deck guards above stay first)."""
    def fn(t):
        last = t["selector"][-1]
        assert last.get("action", {}).get("name") == "press_always", "default press_always must be last"
        t["selector"].insert(len(t["selector"]) - 1, seq(
            C("below_fighting_speed"), C("foe_faster", min_kt=ff), C("nose_far", ata_deg=60),
            NOT(C("low_altitude", floor_ft=floor, lookahead_s=look)),
            action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=aim, name="low_yoyo")))
    return fn


def gen_r4c7d():
    """R4 loop cycle 7d: the pass-2 turn. Real scrims vs Wild_Turkey (11-05, r4_c5) c0 + c3: after pass 1 we are
    nose-high (pitch +37..+60) and slow (230-245 KCAS, foe 300-335); press_always / level_descend pull 2.0-3.7 g
    (energy_backoff below 325 KCAS) -> a slow 15 s loop over the top, foe arrives at pass 2 aligned (0.6-8.7 vs our
    18-23 deg). Textbook answer when slow vs a faster foe: low yo-yo (nose-low turn, gravity buys speed and rate);
    speed/energy first, no big climbs (agent design rules). Candidates on c7_r4nl: low yo-yo aim -2,500 / -4,000, and
    low yo-yo + energy_backoff_floor 0.8. Generic (relative conditions; deck floor is the only absolute), no fitting."""
    def reg(*extra):
        return [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend"), *extra]
    s4 = dict(slant_ft_lo=4000, slant_ft_hi=4000)
    return [v20x("c7_yo25", "c7_r4nl + low yo-yo aim -2,500", b2b_cells({c: reg(low_yoyo()) for c in range(4)}), doctrine(**s4)),
            v20x("c7_yo40", "c7_r4nl + low yo-yo aim -4,000", b2b_cells({c: reg(low_yoyo(aim=-4000)) for c in range(4)}), doctrine(**s4)),
            v20x("c7_yo25f8", "c7_r4nl + low yo-yo aim -2,500 + energy_backoff_floor 0.8",
                 b2b_cells({c: reg(low_yoyo()) for c in range(4)}), doctrine(energy_backoff_floor=0.8, **s4))]


def two_circle_rate(pursuit="pure", rng=6000):
    """two-circle (nose-to-tail, same turn direction) after the merge, outside the gun envelope: fly the BEST SUSTAINED
    turn (g_burst 0 = sustained envelope, Ps >= 0) instead of the default press_always full-G pure pull. BFM doctrine
    (user-supplied two-circle briefing 11-06): a two-circle fight is a RATE fight; pulling pure / lead pursuit early
    makes the range and aspect yo-yo with no shot. one_circle_slow (one_circle, 6 kft, >= 230 KCAS: pure full G =
    min radius) already matches the one-circle doctrine. Inserted just before press_always."""
    def fn(t):
        assert t["selector"][-1].get("action", {}).get("name") == "press_always"
        t["selector"].insert(len(t["selector"]) - 1, seq(
            C("two_circle"), C("merged", range_ft=rng), NOT(C("in_gun_envelope", range_ft=3000, ata_deg=30)),
            action=dict(pursuit=pursuit, g_burst=0.0, g_full_ata_deg=20, aim_above_ft=0, name="two_circle_rate")))
    return fn


def gen_r4c7e():
    """R4 loop cycle 7e: two-circle rate fight (doctrine from the user's BFM briefing, 11-06). c7_r4nl has no two-circle
    branch - press_always pulls pure full G. Candidates: sustained-turn pure / lag in two_circle within 6 kft."""
    def reg(*extra):
        return [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend"), *extra]
    s4 = doctrine(slant_ft_lo=4000, slant_ft_hi=4000)
    return [v20x("c7_2cp", "c7_r4nl + two-circle best sustained turn (pure, g_burst 0)",
                 b2b_cells({c: reg(two_circle_rate()) for c in range(4)}), s4),
            v20x("c7_2cl", "c7_r4nl + two-circle best sustained turn (lag, g_burst 0)",
                 b2b_cells({c: reg(two_circle_rate("lag")) for c in range(4)}), s4)]


def gen_r4c7f():
    """R4 loop cycle 7f: low yo-yo deck safety. tt_hard2 x dev4b probe (11-06): c7_yo25 c1 16/16 c2 16/16 (base 15 / 14)
    but c3 13/16 (base 16) - 2 hard_deck crashes at 35 s (tt_19, tt_04, red): the nose-low pull starts at 6-9 kft and
    the yo-yo floor 5,000 ft / 4 s plus deck_guard 2.5 s is too late. Candidates: yo-yo + deck_guard lookahead 4 s;
    yo-yo floor 7,000 ft / lookahead 6 s (deck margin only, still relative to the sink rate)."""
    def reg(*extra):
        return [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend"), *extra]
    s4 = doctrine(slant_ft_lo=4000, slant_ft_hi=4000)
    look = lambda la: (lambda t: set_deck(t, la))
    return [v20x("c7_yo25dl4", "c7_yo25 + deck_guard lookahead 4 s", b2b_cells({c: reg(low_yoyo(), look(4.0)) for c in range(4)}), s4),
            v20x("c7_yo25fl7", "c7_r4nl + low yo-yo aim -2,500, floor 7,000 ft / lookahead 6 s",
                 b2b_cells({c: reg(low_yoyo(floor=7000, look=6.0)) for c in range(4)}), s4)]


def deck_press(floor=4000, look=4.0, aim=1500):
    """press near the deck: below `floor` (lookahead scales with sink) the default press aims `aim` ft ABOVE the foe so
    the pull keeps the lift vector near the horizon instead of rolling inverted after a foe flying the deck. Inserted
    just before press_always; deck guards and gun_track stay ahead of it."""
    def fn(t):
        assert t["selector"][-1].get("action", {}).get("name") == "press_always"
        t["selector"].insert(len(t["selector"]) - 1, seq(
            C("low_altitude", floor_ft=floor, lookahead_s=look),
            action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=aim, name="deck_press")))
    return fn


def gen_r4c9():
    """R4 loop cycle 9: deck crash after a won pass 1 (the main c7_r4nlf8 loss: tt_evo2 14 L = 13 hard_deck at 36-38 s,
    10 of them c2 s2926707226 red; also c3 on tt_hard1 / tt_evo4). Trace vs tt_01: pass 1 won (foe 30 HP, us 100),
    the foe flies its deck guard at 1,700 ft; press_always at 3,450 ft / 310 KCAS pulls pure at the foe 1,700 ft below
    -> roll -137..-165, pitch +2 -> -50 in 2 s; deck_guard (2,500 ft / 2.5 s) fires at 2,890 ft pitch -72 inverted and
    the roll-out pull goes through 1,000 ft. Candidates on c7_r4nlf8: deck_press floor 4,000 / 4 s and 5,000 / 5 s, aim
    +1,500 ft. Deck margin is the only absolute (as the deck guards); no opponent fitting."""
    def reg(*extra):
        return [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend"), *extra]
    f8 = doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4000)
    return [v20x("c9_dp4", "c7_r4nlf8 + deck_press floor 4,000 ft / 4 s, aim +1,500",
                 b2b_cells({c: reg(deck_press()) for c in range(4)}), f8),
            v20x("c9_dp5", "c7_r4nlf8 + deck_press floor 5,000 ft / 5 s, aim +1,500",
                 b2b_cells({c: reg(deck_press(5000, 5.0)) for c in range(4)}), f8)]


def gen_r4c10():
    """R4 loop cycle 10 PROBES: later-pass alignment lag. c9_dp4 vs tt_evo2 tt_22 c3 s3437062131 blue: deck_press keeps us
    level at 4,000 ft, the foe turns back into a second head-on pass; ho_pure / gun_track hold ATA 8.5 -> 11.8 deg from
    4.2 kft to 1.2 kft at 2.9-4.5 g (332-339 KCAS: energy_backoff not active) while the foe reaches 7.7 deg and kills us
    (26 -> 11 -> 0 HP). Same regulated plateau as pass 1 (cycle 8): proportional G on the current-position error only
    matches the LOS rate (docs/REFERENCE: pure keeps the gap on a turning target; lead closes it). Candidates on
    c7_r4nlf8 and c9_dp4: gun_track lead 0.5 s; head-on + gun_track lead 0.5 s; doctrine g_min 1.5 (keeps pulling near
    the aim point). Generic pursuit / doctrine choices, no opponent fitting."""
    def reg(*extra, gun=None, ho=None):
        f = [lo_hs()[0], ho_pure(hca=150, stable=False, **(ho or {})), drop_branch("level_descend"), *extra]
        if gun:
            f.append(set_act("gun_track", **gun))
        return f
    L = dict(pursuit="lead", lead_time_s=0.5)
    f8 = dict(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4000)
    return [v20x("c10_gl5", "c7_r4nlf8 + gun_track lead 0.5 s", b2b_cells({c: reg(gun=L) for c in range(4)}), doctrine(**f8)),
            v20x("c10_hgl5", "c7_r4nlf8 + head-on and gun_track lead 0.5 s",
                 b2b_cells({c: reg(gun=L, ho=L) for c in range(4)}), doctrine(**f8)),
            v20x("c10_gm15", "c7_r4nlf8 + doctrine g_min 1.5", b2b_cells({c: reg() for c in range(4)}), doctrine(g_min=1.5, **f8)),
            v20x("c10_dpgl5", "c9_dp4 + gun_track lead 0.5 s",
                 b2b_cells({c: reg(deck_press(), gun=L) for c in range(4)}), doctrine(**f8))]


def gen_r4c12():
    """R4 loop cycle 12: head-on nose precision via the doctrine initial pull. Trace c7_r4nlf8 vs b2b_evo1 bb_24
    s2229329590 (hoprobe): from 10.5 to 2.8 kft our ATA sits at 7.0 -> 4.7 deg with Gtarget 1.4-2.3 g (regulate:
    Gtarget ~ 0.31 g per deg of error, RollOff ~0) - the proportional law only matches the LOS rate of the turning foe.
    The foe flies the DEFAULT doctrine: gmode initial_pull (aspect > 120, slant 4,000-6,000 ft) = 7 g from 5.96 to
    4.2 kft, ATA 17 -> 7.6, then releases at 4 kft and coasts in at 3.0-3.9 deg. Real the_chase / Wild_Turkey enter
    the window at 2-4 deg vs our 5-7 (gunwin, 11-06). Our slant 4,000-4,000 removed the band (cycle 6: the 4-6 kft band
    pulled through the target); the 4,000-4,500 band gave ATA 0.4 -> 0.6-1.2 deg through the window (1 trace) but
    c6_r45 collapsed in c3 vs tight-slant foes (doctrine is global: the band also fires in later non-head-on merges).
    Candidates on c7_r4nlf8: band 4,000-4,500 (= c7_r45nl + floor); + initial_pull_aspect_deg 150 (only near-head-on
    merges, the max of the open range); + initial_pull_g 6; band 4,000-5,000 with aspect 150 / 6 g. Generic doctrine
    fields, no opponent fitting."""
    reg = lambda: b2b_cells({c: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")] for c in range(4)})
    f8 = dict(energy_backoff_floor=0.8, slant_ft_lo=4000)
    return [v20x("c12_s45", "c7_r4nlf8 + slant band 4,000-4,500 ft", reg(), doctrine(slant_ft_hi=4500, **f8)),
            v20x("c12_s45a150", "c12_s45 + initial_pull_aspect_deg 150", reg(),
                 doctrine(slant_ft_hi=4500, initial_pull_aspect_deg=150, **f8)),
            v20x("c12_s45a150g6", "c12_s45a150 + initial_pull_g 6", reg(),
                 doctrine(slant_ft_hi=4500, initial_pull_aspect_deg=150, initial_pull_g=6, **f8)),
            v20x("c12_s5a150g6", "c7_r4nlf8 + slant band 4,000-5,000 ft, initial_pull_aspect_deg 150, initial_pull_g 6",
                 reg(), doctrine(slant_ft_hi=5000, initial_pull_aspect_deg=150, initial_pull_g=6, **f8))]


def all_acts(name, **kw):
    """set keys on EVERY action named `name` (all b2b cell copies + the outer tree); asserts at least one."""
    def fn(t):
        hit = []
        def walk(n):
            if isinstance(n, dict):
                if n.get("name") == name and "pursuit" in n:
                    n.update(kw); hit.append(n)
                for v in n.values():
                    walk(v)
            elif isinstance(n, list):
                for v in n:
                    walk(v)
        walk(t["selector"])
        assert hit, name
    return fn


def gen_r4c13():
    """R4 loop cycle 13: deck-recovery maneuver. Trace c12_s45 vs tt_evo3 tt_04 s3437062131 blue (c3; the c6_r45 c3
    'collapse' on tt_evo3 = 19 hard_deck at 35-38 s, mostly this start, after a WON pass 1: foe 1.7 HP): at 2,860 ft /
    316 KCAS gun_track / press_always pull inverted (roll -155) toward the foe 1,500 ft below; deck_guard fires at
    2,820 ft (lookahead 2.5 s) and its regulated pure pull (aim +4,000 above the foe) keeps 6.4-7 g while the roll
    comes round at ~40 deg/s -> pitch -17 -> -80 deg, through 1,000 ft. Probe same game (recover_hard_deck edits, all 6
    copies): mode stable (level-priority roll + signed pitch) -> survives, W timeout 29 : 1.7; aim_alt_ft 9,000 /
    lag / g_burst 0.3 -> still lose. Candidates: c7_r4nlf8 and c12_s45 + recover_hard_deck mode stable. Generic
    guide-mode choice of the safety branch, no opponent fitting."""
    reg = lambda: b2b_cells({c: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")] for c in range(4)})
    f8 = dict(energy_backoff_floor=0.8, slant_ft_lo=4000)
    ds = all_acts("recover_hard_deck", mode="stable")
    return [v20x("c13_ds", "c7_r4nlf8 + recover_hard_deck mode stable", reg(), doctrine(slant_ft_hi=4000, **f8), ds),
            v20x("c13_s45ds", "c12_s45 + recover_hard_deck mode stable", reg(), doctrine(slant_ft_hi=4500, **f8), ds)]


def deck_stab(dur, cool=6.0, foe_below_ft=None):
    """insert, before EVERY commit named deck_guard, a short commit of the same trigger flying recover_hard_deck in
    mode stable for `dur` s; its cooldown hands the rest of the recovery to the normal (turning) deck_guard."""
    import copy
    def fn(t):
        hit = []
        def walk(n):
            if isinstance(n, list):
                for i in range(len(n) - 1, -1, -1):
                    v = n[i]
                    if isinstance(v, dict) and isinstance(v.get("commit"), dict) and v["commit"].get("name") == "deck_guard":
                        c = copy.deepcopy(v)
                        c["commit"].update(name="deck_stab", duration_s=dur, cooldown_s=cool)
                        act = c["commit"]["child"]["sequence"][-1]["action"]
                        assert act["name"] == "recover_hard_deck"
                        act.update(name="recover_deck_stab", mode="stable")
                        if foe_below_ft is not None:
                            c["commit"]["child"]["sequence"].insert(1, {"condition": {"name": "foe_below", "min_ft": foe_below_ft}})
                        n.insert(i, c); hit.append(c)
                for v in n:
                    walk(v)
            elif isinstance(n, dict):
                for v in n.values():
                    walk(v)
        walk(t["selector"])
        assert hit
    return fn


def gen_r4c14():
    """R4 loop cycle 13 -> 14: the full-stable deck recovery (c13) fixes the c3 inverted-pull crash but costs the
    precise-head-on pool (hx1: c13_ds 13 W vs c7 20, c13_s45ds 26 vs c12_s45 47). Trace c13_ds vs c7_r4nlf8
    s32798083 red: deck_guard fires at 2,774 ft after pass 1; stable recovery climbs wings-level (ATA 104 -> 85 ->
    38 deg) while the turning (regulate) recovery of the foe comes out at ATA 6.6 -> we die at 44.7 s. Candidates:
    stable only for the first 1.0 / 1.5 s of the recovery (stops the inverted pull), then the normal turning
    deck_guard. On c12_s45 (band 4,000-4,500) and c7_r4nlf8."""
    reg = lambda: b2b_cells({c: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")] for c in range(4)})
    f8 = dict(energy_backoff_floor=0.8, slant_ft_lo=4000)
    return [v20x("c14_s45d10", "c12_s45 + 1.0 s stable deck recovery", reg(), doctrine(slant_ft_hi=4500, **f8), deck_stab(1.0)),
            v20x("c14_s45d15", "c12_s45 + 1.5 s stable deck recovery", reg(), doctrine(slant_ft_hi=4500, **f8), deck_stab(1.5)),
            v20x("c14_d10", "c7_r4nlf8 + 1.0 s stable deck recovery", reg(), doctrine(slant_ft_hi=4000, **f8), deck_stab(1.0)),
            # foe-below gate: pursuit toward a foe below drags the recovery into the deck; level/above foe -> turning recovery
            v20x("c14_s45fb10", "c12_s45 + stable deck recovery only with the foe >= 1,000 ft below", reg(),
                 doctrine(slant_ft_hi=4500, **f8), deck_stab(3.0, 0.0, 1000)),
            v20x("c14_s45fb5", "c12_s45 + stable deck recovery only with the foe >= 500 ft below", reg(),
                 doctrine(slant_ft_hi=4500, **f8), deck_stab(3.0, 0.0, 500))]


def gen_r4c15():
    """R4 loop cycle 15: pass-2 radius race. Trace c14_s45fb10 vs bb_16 s2611436028 (c0, hoprobe): pass 1 both
    nose-on (us 0.2-0.5, foe 2.4-6 deg), trade 83 dealt / 68 taken; pass 2 = one_circle (radius fight), we fly
    one_circle_slow at 375-399 KCAS / 7.5-8 g vs the foe 360-370 KCAS / 7.2 g -> foe radius smaller, its nose
    arrives first (ATA 8.8 in the 10-deg cone vs our 14.8) and kills us at 26.7 s. Our speed comes from the
    pass-1 dive (doctrine power schedule only cuts above fighting_kts_hi 375 = the max). Candidates on c14_s45fb10:
    fighting_kts_hi 350 / 360 (lower power-schedule ceiling -> smaller turn radius, longer pass-1 window that
    favours the better aim); corner_kcas_hi 400. Generic doctrine fields."""
    reg = lambda: b2b_cells({c: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")] for c in range(4)})
    f8 = dict(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    return [v20x("c15_fk350", "c14_s45fb10 + fighting_kts_hi 350", reg(), doctrine(fighting_kts_hi=350, **f8), fb()),
            v20x("c15_fk360", "c14_s45fb10 + fighting_kts_hi 360", reg(), doctrine(fighting_kts_hi=360, **f8), fb()),
            v20x("c15_ck400", "c14_s45fb10 + corner_kcas_hi 400", reg(), doctrine(corner_kcas_hi=400, **f8), fb())]


def gen_r4c16():
    """R4 loop cycle 16: conversion after a WON pass 1. Trace c14_s45fb10 vs bb_44 s3469185556 (c0, hoprobe): pass 1
    100 / 41 HP, then 130 s of repeated two-circle head-on passes every ~21 s at 9-14 kft; we fly press_always
    (pure, g_burst 1) 1-2 kft ABOVE the foe at 225-275 KCAS, often nose-high (pitch +20..+35 while slow), the foe
    300-320 KCAS lower; each pass its ATA 8-25 vs our 28-45 deg -> 24 HP per pass, we die at 152 s. Sustained-g
    variants are refuted (cycle 7e c7_2cp -31, R3 tb05 -0.65); the cycle-7d low yo-yo (slow AND foe >= 25 kt faster
    AND nose > 60 deg off -> pure aimed below the foe) matches the trace but was shelved for c3 deck crashes on easy
    panels. Re-test it gated HIGH (no low_altitude 8,000 ft / 6 s lookahead) on c14_s45fb10 and on the hard pools."""
    def reg(*extra):
        return b2b_cells({c: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend"), *extra]
                          for c in range(4)})
    d = lambda **k: doctrine(**{**dict(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500), **k})
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    return [v20x("c16_yo8", "c14_s45fb10 + low yo-yo aim -2,500 above 8,000 ft (6 s lookahead)",
                 reg(low_yoyo(floor=8000, look=6.0)), d(), fb()),
            v20x("c16_yo8a15", "c14_s45fb10 + low yo-yo aim -1,500 above 8,000 ft",
                 reg(low_yoyo(aim=-1500, floor=8000, look=6.0)), d(), fb()),
            v20x("c16_yo6", "c14_s45fb10 + low yo-yo aim -2,500 above 6,000 ft (6 s lookahead)",
                 reg(low_yoyo(floor=6000, look=6.0)), d(), fb()),
            v20x("c16_yo8fk", "c15_fk360 + low yo-yo aim -2,500 above 8,000 ft",
                 reg(low_yoyo(floor=8000, look=6.0)), d(fighting_kts_hi=360), fb())]


def deck_steep(floor=1500, look=5.0):
    """widen the deck_stab gate (foe_below) to: foe_below OR a steep descent (low_altitude `floor` ft at `look` s
    lookahead = predicted near the hard deck). Applies to every commit named deck_stab."""
    def fn(t):
        hit = []
        def walk(n):
            if isinstance(n, dict):
                c = n.get("commit")
                if isinstance(c, dict) and c.get("name") == "deck_stab":
                    sq = c["child"]["sequence"]
                    assert sq[1]["condition"]["name"] == "foe_below"
                    sq[1] = {"selector": [sq[1], {"condition": {"name": "low_altitude", "floor_ft": floor,
                                                                "lookahead_s": look}}]}
                    hit.append(c)
                for v in n.values():
                    walk(v)
            elif isinstance(n, list):
                for v in n:
                    walk(v)
        walk(t["selector"])
        assert hit
    return fn


def gen_r4c17():
    """R4 loop cycle 17: c2 deck crash after pass 1. Trace c14_s45fb10 vs mx_47 (MX_BB_HOREG) s3142676070 blue: merge
    at 16 s / 5,900 ft rolled -146 -> press_always pure pulls a split-S (pitch -33 -> -72, -2,000 ft in 3 s) while the
    foe pulls up; at 33 s again at 3,600 ft (roll -151, pitch -42); deck_guard fires at 3,342 ft pitch -64 and its pure
    recovery toward a point above the foe BEHIND us (ATA 105-116) keeps pulling through (pitch -78) -> hard_deck 38 s.
    deck_stab (stable = roll upright first) is gated foe_below 1,000; here the foe is above. Widen the gate with a
    steep-descent term only (c13 full-stable cost the precise head-on pool)."""
    def reg(*extra):
        return b2b_cells({c: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend"), *extra]
                          for c in range(4)})
    d = lambda **k: doctrine(**{**dict(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500), **k})
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    return [v20x("c17_st15", "c14_s45fb10 + stable deck recovery also when predicted < 1,500 ft in 5 s",
                 reg(), d(), fb(), deck_steep(1500, 5.0)),
            v20x("c17_st10", "c14_s45fb10 + stable deck recovery also when predicted < 1,000 ft in 4 s",
                 reg(), d(), fb(), deck_steep(1000, 4.0)),
            v20x("c17_st20", "c14_s45fb10 + stable deck recovery also when predicted < 2,000 ft in 5 s",
                 reg(), d(), fb(), deck_steep(2000, 5.0))]


def gen_r4c18():
    """R4 loop cycle 18: cell-restricted low yo-yo. Held-out chain172 (mx1t + tt_evo4t x ho8f): yo6 / yo8 lose in
    c1 / c3 (evo4t c3 -0.375 / -0.250, all-loss) but gain in c0 on every pool that separates (mx1t c0 +0.250 both,
    hx2 c0 +0.667 / +0.500, tt_hard3 c0 +0.125). c0 = high-fast start: after pass 1 the slow high two-circle fight
    of the cycle-16 trace. yo8 only in the b2b_c0 branch, c1-c3 = c14_s45fb10 exactly."""
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    d = doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    return [v20x("c18_yo8c0", "c14_s45fb10 + low yo-yo (aim -2,500, above 8,000 ft / 6 s) in start cell c0 only",
                 b2b_cells({0: [*base(), low_yoyo(floor=8000, look=6.0)], 1: base(), 2: base(), 3: base()}),
                 d, deck_stab(3.0, 0.0, 1000))]


def gen_r4c19():
    """R4 loop cycle 19: pass-1 head-on precision vs our own band family. mx2 (gen 3, mutate.py seed 1109) x c0f8:
    c14 pass-1 ATA min 1.96-2.0 deg (= the 2-deg tier edge) vs mx_01-12; the 16-0 killers reach 0.28-1.41 (taken
    76-86 vs dealt 71), the exact mirrors (mx_02 / mx_10) tie 1.96 / 1.96. Trace vs mx_08 s1591577988: its initial
    pull starts at its slant_ft_hi 4,700 (0.25 s before ours at 4,500 -> ATA 4.9 vs 6.5 at 17.0 s); after the pull
    our regulate command sits on the g_min floor 1.0 and the nose drifts 1.5 -> 2.2 deg, the foe holds 0.0 at g_min
    1.3. Killer genes: g_min 1.3-1.4 (mx_04 / 08 / 12) or slant_ft_hi 4,600-4,700 (mx_03 / 08). Doctrine only."""
    reg = lambda: b2b_cells({c: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")] for c in range(4)})
    d = lambda **k: doctrine(**{**dict(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500), **k})
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    return [v20x("c19_gm13", "c14_s45fb10 + g_min 1.3", reg(), d(g_min=1.3), fb()),
            v20x("c19_sh47", "c14_s45fb10 + slant_ft_hi 4,700", reg(), d(slant_ft_hi=4700), fb()),
            v20x("c19_sh47gm13", "c14_s45fb10 + slant_ft_hi 4,700 + g_min 1.3", reg(), d(slant_ft_hi=4700, g_min=1.3), fb()),
            v20x("c19_sh50", "c14_s45fb10 + slant_ft_hi 5,000", reg(), d(slant_ft_hi=5000), fb()),
            v20x("c19_sh46", "c14_s45fb10 + slant_ft_hi 4,600", reg(), d(slant_ft_hi=4600), fb()),
            v20x("c19_sh48", "c14_s45fb10 + slant_ft_hi 4,800", reg(), d(slant_ft_hi=4800), fb()),
            v20x("c19_ip8", "c14_s45fb10 + initial_pull_g 8 (pass-2 pull: 7 g inside 4,000-4,500 ft ends at ATA 15-18)",
                 reg(), d(initial_pull_g=8.0), fb())]


def gen_r4c20():
    """R4 loop cycle 20 (plateau audit 11-07): is c14's doctrine dominated? The mx2 c0 killers beat c14 in c0 16-0 AND
    overall on fresh all-cell seeds (lab/_chk/kx16.txt, c14 41 % W: c0 0/16, c1 7/13, c2 11/14, c3 6/15). Promote
    their evolved doctrine vectors onto the c14_s45fb10 tree (selector identical, doctrine only) and score them on the
    broad pools vs the fixed c14 baseline. mx_04 / mx_08 already ARE the c14 tree; mx_03 / mx_12 are c12_s45a150
    (no foe-below deck gate) -> doctrine transplanted. Generic doctrine fields inside the open bands."""
    reg = lambda: b2b_cells({c: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")] for c in range(4)})
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    K = {"k03": dict(slant_ft_lo=4000, slant_ft_hi=4600, initial_pull_aspect_deg=120, energy_backoff_floor=0.65,
                     fighting_kts_hi=365),
         "k04": dict(slant_ft_lo=4000, slant_ft_hi=4500, energy_backoff_floor=0.65, g_min=1.4, fighting_kts_hi=375,
                     initial_pull_aspect_deg=140),
         "k08": dict(slant_ft_lo=4000, slant_ft_hi=4700, energy_backoff_floor=0.8, g_min=1.3, fighting_kts_hi=345,
                     initial_pull_aspect_deg=110, initial_pull_g=7.0),
         "k12": dict(slant_ft_lo=4000, slant_ft_hi=4500, initial_pull_aspect_deg=130, energy_backoff_floor=0.6, g_min=1.3,
                     initial_pull_g=8.0)}
    return [v20x(f"c20_{k}", f"c14_s45fb10 tree + mx2 mx_{k[1:]} evolved doctrine {d}", reg(), doctrine(**d), fb())
            for k, d in K.items()]


def far_lead(ata, lead, gun_ata=None, lag=None):
    """pass-2 head-on catch-up (cycle 21): before EVERY ho_pure (and, with gun_ata, every gun_track) insert the same
    window gated on nose_far, flying lead `lead` s. The regulate command is proportional to the nose -> aim-point angle
    (g_full_ata_deg 20 = band minimum), so on pass 2 (enters 4,500 ft at ATA ~21) ho_pure unloads 7 -> 3.8 g at ATA
    16 -> 12 and gun_track's track_lock only follows the LOS rate: the nose stalls on the 10-deg cone edge (c14 vs
    mx_03 s3844842416: 10.5 out vs foe 9.7 in). A lead aim point ahead of the LOS keeps the error and the G up; pass 1
    enters at ATA ~6.5 (< ata) and keeps pure."""
    aimpt = dict(pursuit="lag", lag_dist_ft=lag) if lag else dict(pursuit="lead", lead_time_s=lead)

    def ins(sel):
        def last(n):
            return n["sequence"][-1].get("action", {}) if isinstance(n, dict) and "sequence" in n else {}
        out = []
        for n in sel:
            if last(n).get("name") == "ho_pure" and last(n).get("pursuit") == "pure":
                out.append(seq(C("is_head_on", hca_deg=150), C("merged", range_ft=6500), NOT(C("merged", range_ft=3000)),
                               C("closing", min_fps=600), C("nose_far", ata_deg=ata),
                               action=dict(**aimpt, g_burst=1.0, g_full_ata_deg=20,
                                           aim_above_ft=0, name="ho_far_lead")))
            if gun_ata is not None and last(n).get("name") == "gun_track":
                out.append(seq(C("in_gun_envelope", range_ft=3000, ata_deg=30), C("is_head_on", hca_deg=150),
                               C("nose_far", ata_deg=gun_ata),
                               action=dict(**aimpt, g_burst=1.0, g_full_ata_deg=20,
                                           aim_above_ft=0, track_rng_ft=3000, track_ata_deg=30, name="gun_far_lead")))
            out.append(n)
        return out

    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k == "selector" and isinstance(v, list):
                    for n in v:
                        walk(n)
                    x[k] = ins(v)
                else:
                    walk(v)
        elif isinstance(x, list):
            for n in x:
                walk(n)
    return walk


def gen_r4c21():
    """R4 loop cycle 21 (tree-level, after cycles 19 / 20 doctrine-only): pass-2 head-on cone race. c14 tree + c14
    doctrine + far_lead (see its docstring). Probe first on the killer seeds, then the validation pools."""
    reg = lambda: b2b_cells({c: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")] for c in range(4)})
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    V = {"c21_hl5a10": (10, 0.5, None), "c21_hl10a10": (10, 1.0, None), "c21_hl5a8": (8, 0.5, None),
         "c21_hl5a10g9": (10, 0.5, 9), "c21_hl10a10g9": (10, 1.0, 9)}
    # probe 11-07: lead 0.5 / 1.0 SHRINKS the pass-2 aim error (Gtarget 5.58 -> 5.30 at ATA 16): the foe's velocity
    # carries the lead point toward our nose -> the far side is a LAG point (behind the foe) -> lag variants
    L = {"c21_lg10a10": (10, 1000, None), "c21_lg20a10": (10, 2000, None), "c21_lg10a10g9": (10, 1000, 9),
         "c21_lg20a10g9": (10, 2000, 9)}
    return ([v20x(n, f"c14_s45fb10 + far_lead(ata {a}, lead {l}, gun_ata {g})", reg(), d(), fb(), far_lead(a, l, g))
             for n, (a, l, g) in V.items()] +
            [v20x(n, f"c14_s45fb10 + far_lead(ata {a}, lag {g_} ft, gun_ata {g})", reg(), d(), fb(), far_lead(a, 0, g, lag=g_))
             for n, (a, g_, g) in L.items()])


def delay_open(t_s, kcas=None, min_alt_ft=None, turn_gate=False):
    """b2b opening: extend (max thrust, away, level) for the first `t_s` s, then the normal tree (press_always turn).
    Inserted before stall_guard (deck guards keep priority). Uses t_s of the 60 s / game extend cap."""
    def fn(t):
        i = idx(t, "stall_guard")
        gate = [NOT(C("elapsed", min_s=t_s))] + ([C("below_fighting_speed", kcas=kcas)] if kcas else [])
        if min_alt_ft:  # c30: no extend-first opening below this start altitude (split-S -> hard deck, gen_r4c30)
            gate.append(NOT(C("low_altitude", floor_ft=min_alt_ft)))
        if turn_gate:  # c42: end the extend once the foe turns toward us (one-circle flow, gen_r4c42)
            gate.append(NOT(C("one_circle")))
        # one-shot latch: once the extend phase ends (time or speed reached) it never re-enters (no extend <-> turn
        # flip-flop when the turn bleeds speed back under the gate)
        t["selector"][i:i] = [{"cooldown": {"name": "b2b_delay_cd", "wait_s": 300.0,
                                            "child": seq(*gate, action=dict(pursuit="extend", aim_above_ft=0,
                                                                            name="b2b_delay"))}}]
    return fn


def turn_down(aim):
    """b2b nose-low turn-around (the bb_16 opening that beats c14 in c0 12 of 20): until the nose is within 45 deg of
    the foe (first 30 s), pure full-G with the aim point `aim` ft below the foe; inserted right after gun_track."""
    def fn(t):
        i = idx(t, "gun_track") + 1
        t["selector"][i:i] = [seq(NOT(C("elapsed", min_s=30)), C("nose_far", ata_deg=45),
                                  action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=aim,
                                              name="b2b_turn_down"))]
    return fn


def gen_r4c22():
    """R4 loop cycle 22 (user BFM notes 11-08: 'do not turn immediately, build separation, reach corner speed'). c14
    turns at full G from t = 0 (press_always): range opens 4,610 -> 12,200 ft (c0) / 10,300 ft (c1) during the
    turn-around anyway, but speed bleeds to ~317 KCAS (c0) / ~268 KCAS (c1) at pass 1 = below corner_kcas_lo 330
    (energy_backoff, Nz 4.4 in c1). Delay = extend first: more speed at the turn, foe pre-aligned (pass-1 risk).
    Tree is per cell (b2b_cN latch), so the delay can be cell-specific - a lever the global doctrine lacks."""
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    V = {"c22_dl2a": {0: 2.0, 1: 2.0, 2: 2.0, 3: 2.0}, "c22_dl4a": {0: 4.0, 1: 4.0, 2: 4.0, 3: 4.0},
         "c22_dl3s": {1: 3.0, 3: 3.0}, "c22_dl3f": {0: 3.0, 2: 3.0},
         # user F-16 notes 11-08: 'extend at full AB to ~430 kt before the first turn' -> speed-gated, slow cells
         "c22_sp400s": {1: (10.0, 400), 3: (10.0, 400)}, "c22_sp370s": {1: (10.0, 370), 3: (10.0, 370)}}
    out = []
    for n, cells in V.items():
        op = lambda v: delay_open(*v) if isinstance(v, tuple) else delay_open(v)
        reg = b2b_cells({c: base() + ([op(cells[c])] if c in cells else []) for c in range(4)})
        out.append(v20x(n, f"c14_s45fb10 + extend-first opening {cells} s", reg, d(), fb()))
    # user notes 11-08 (mirror F-16: nose ~5 deg low to keep speed) + pool evidence: c14 vs bb_16 (down opening, aim
    # -3,750) c0 8 W 12 L, c1-c3 12-0 -> down turn-around in c0 only
    # 8th paste: gentle 10-15 deg nose-low first turn (aim -1,500 = the V23 turn-in level) and the slow high start
    # (c1: gravity keeps speed, 317 -> 268 KCAS in c14)
    for n, aim, cells in (("c22_dn38c0", -3750, (0,)), ("c22_dn25c0", -2500, (0,)), ("c22_dn15c0", -1500, (0,)),
                          ("c22_dn25c01", -2500, (0, 1))):
        reg = b2b_cells({c: base() + ([turn_down(aim)] if c in cells else []) for c in range(4)})
        out.append(v20x(n, f"c14_s45fb10 + nose-low turn-around aim {aim} in cells {cells}", reg, d(), fb()))
    return out


def gen_r4c23():
    """R4 loop cycle 23: combinations of the cycle-22 screen leaders, validated on pools cycle 22 never saw. Screen
    (mx1h / hx2 / tt_hard3, paired vs c14): dl2a +0.750 / +0.861 / +0.125; dn25c0 (c0 only) +0.250 / +0.667 / +0.094,
    its c0 beats dl2a's c0 on all three. gdl2a = dl2a + the cycle-19 validation leader's doctrine (sh47gm13); dl2dn =
    dl2a with the c0 branch replaced by dn25c0's (turn-down, no delay)."""
    d = lambda **k: doctrine(**{**dict(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500), **k})
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    dl2 = b2b_cells({c: base() + [delay_open(2.0)] for c in range(4)})
    mix = b2b_cells({0: base() + [turn_down(-2500)], **{c: base() + [delay_open(2.0)] for c in (1, 2, 3)}})
    return [v20x("c23_gdl2a", "c22_dl2a + c19_sh47gm13 doctrine (slant_ft_hi 4,700, g_min 1.3)", dl2,
                 d(slant_ft_hi=4700, g_min=1.3), fb()),
            v20x("c23_dl2dn", "c22_dl2a with cell c0 = c22_dn25c0 (nose-low turn-around aim -2,500, no delay)", mix,
                 d(), fb())]


def deck_look(look):
    """every low_altitude condition at floor 2,500 ft (deck_guard + deck_stab) gets lookahead `look` s (was 2.5): the
    11-08 trace (c23_dl2dn vs tt_04 c2) shows the guard firing at 3,610 ft inverted 60 deg nose-down, 375 KCAS ->
    roll-out + 7.8 g pull-out needs > 2,600 ft -> hard deck at 26.8 s."""
    def fn(t):
        hit = []
        def walk(n):
            if isinstance(n, dict):
                c = n.get("condition")
                if isinstance(c, dict) and c.get("name") == "low_altitude" and c.get("floor_ft") == 2500:
                    c["lookahead_s"] = look; hit.append(c)
                for v in n.values():
                    walk(v)
            elif isinstance(n, list):
                for v in n:
                    walk(v)
        walk(t)
        assert hit, "no 2,500 ft deck guard found"
    return fn


def gen_r4c24():
    """R4 loop cycle 24 (11-08 loss audit of c23_dl2dn over the six validation pools, 764 g, W 86.1 %, L 102: later
    pass 57 %, pass-1 aim 23 %, deck 11 %, timeout 3 %; regressions vs c14 concentrate in c2 (tt_evo3 8 deck crashes,
    mx2k 5) and c3 (mx1t 9)). Trace: after the 2 s extend the foe sits at ATA ~166 (dead astern), the first turn rolls
    inverted and pulls a split-S (pitch -77, 8,776 -> 3,231 ft); in c2 the post-merge turn repeats it at 3,600 ft ->
    hard deck; in c3 the dive makes us the FASTER jet at pass 1 (~375 vs ~310 KCAS) -> pass-2 radius race lost.
    One change each on c23_dl2dn: c3nd (no delay in c3 = c14's c3), dl1lo (1 s delay in c2 / c3), dg5
    (2,500 ft deck guards look ahead 5 s instead of 2.5, all cells)."""
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]

    def cells(c2=None, c3=None):
        c2 = c2 or [delay_open(2.0)]
        c3 = [delay_open(2.0)] if c3 is None else c3
        return b2b_cells({0: base() + [turn_down(-2500)], 1: base() + [delay_open(2.0)], 2: base() + c2,
                          3: base() + c3})
    # c24_tu15 (aim +1,500 ft turn-around in c2 / c3) dropped after the trace: over-the-top climb 8,776 -> 13,139 ft,
    # 465 -> 278 KCAS (design rule: no big climbs), L vs tt_04
    return [v20x("c24_c3nd", "c23_dl2dn with no extend-first delay in c3 (c3 = c14_s45fb10)", cells(c3=[]), d(), fb()),
            v20x("c24_dl1lo", "c23_dl2dn with a 1 s delay (not 2 s) in c2 / c3", cells([delay_open(1.0)],
                 [delay_open(1.0)]), d(), fb()),
            v20x("c24_dg5", "c23_dl2dn + 2,500 ft deck guards look ahead 5 s (was 2.5)", cells(), d(), fb(),
                 deck_look(5.0))]


def jink(aim, ata=12.0, rng=4000, early_s=60.0, after_s=0.0):
    """head-on guns defense (user notes 11-08: jink before the pass-2 intercept). c23_dl2dn later-pass deaths (34):
    deciding pass = head-on, foe in the cone and we out 88 %, we 71 KCAS faster (median). When our nose is already
    out of the 10-deg cone (nose_far `ata`, first `early_s` s) and the foe's nose is on us (foe_threat 170), inside
    `rng` ft of a head-on: pull full G toward an aim point `aim` ft above the foe (out of plane) instead of chasing a
    shot we cannot get. Inserted before every gun_track / ho_pure sequence (every selector)."""
    def ins(sel):
        def last(n):
            return n["sequence"][-1].get("action", {}) if isinstance(n, dict) and "sequence" in n else {}
        out = []
        for n in sel:
            if last(n).get("name") in ("gun_track", "ho_pure"):
                out.append(seq(*([C("elapsed", min_s=after_s)] if after_s else []),  # c31: post-pass-1 only
                               C("is_head_on", hca_deg=150), C("merged", range_ft=rng), NOT(C("merged", range_ft=600)),
                               NOT(C("elapsed", min_s=early_s)), C("nose_far", ata_deg=ata),
                               C("foe_threat", aspect_deg=170),
                               action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=aim,
                                           name="ho_jink")))
            out.append(n)
        return out

    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k == "selector" and isinstance(v, list):
                    for n in v:
                        walk(n)
                    x[k] = ins(v)
                else:
                    walk(v)
        elif isinstance(x, list):
            for n in x:
                walk(n)
    return walk


def gen_r4c25():
    """R4 loop cycle 25: head-on guns-defense jink on c23_dl2dn (see jink). jkdn = out of plane downward (aim -3,000,
    keeps energy), jkup = upward (aim +3,000, also bleeds the excess speed of the 'high-speed trap')."""
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    cells = lambda: b2b_cells({0: base() + [turn_down(-2500)], **{c: base() + [delay_open(2.0)] for c in (1, 2, 3)}})
    return [v20x("c25_jkdn", "c23_dl2dn + head-on jink (aim -3,000 ft) when our nose is out of the cone, foe's on us",
                 cells(), d(), fb(), jink(-3000)),
            v20x("c25_jkup", "c23_dl2dn + head-on jink (aim +3,000 ft) when our nose is out of the cone, foe's on us",
                 cells(), d(), fb(), jink(3000))]


def pm_yoyo(aim, faster, kt=30, ata_lo=60, ata_hi=135, after_s=0.0):
    """post-merge speed-conditional yo-yo (user notes 11-08: foe slower at pass 1 -> high yo-yo, do not match its tight
    horizontal turn; foe faster -> low yo-yo, inside track). c23_dl2dn later-pass deaths: we 71 KCAS faster (median).
    faster=True: fires when WE are > kt faster (NOT foe_faster(-kt)); False: when the foe is > kt faster. Only mid-turn
    (nose ata_lo..ata_hi off: not at the degenerate ~170 deg turn start that looped c24_tu15), not head-on, first 60 s.
    Pure full G, aim point `aim` ft above the foe. Inserted before every press_always (the turn default)."""
    spd = NOT(C("foe_faster", min_kt=-kt)) if faster else C("foe_faster", min_kt=kt)
    node = seq(NOT(C("elapsed", min_s=60)), C("nose_far", ata_deg=ata_lo), NOT(C("nose_far", ata_deg=ata_hi)),
               NOT(C("is_head_on", hca_deg=150)), spd,
               action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=aim,
                           name="pm_high_yoyo" if aim > 0 else "pm_low_yoyo"))
    if after_s:  # c29: post-merge only (see gen_r4c29)
        node["sequence"].insert(0, C("elapsed", min_s=after_s))

    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k == "selector" and isinstance(v, list):
                    for n in v:
                        walk(n)
                    out = []
                    for n in v:
                        if isinstance(n, dict) and n.get("action", {}).get("name") == "press_always":
                            out.append(copy.deepcopy(node))
                        out.append(n)
                    x[k] = out
                else:
                    walk(v)
        elif isinstance(x, list):
            for n in x:
                walk(n)
    return walk


def gen_r4c26():
    """R4 loop cycle 26 (user notes 11-08, pass-2 approach by pass-1 speed): on c23_dl2dn, one change each. hyy = we
    > 30 kt faster -> high yo-yo (aim +1,500) mid-turn; lyy = foe > 30 kt faster -> low yo-yo (aim -1,500) mid-turn."""
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    cells = lambda: b2b_cells({0: base() + [turn_down(-2500)], **{c: base() + [delay_open(2.0)] for c in (1, 2, 3)}})
    return [v20x("c26_hyy", "c23_dl2dn + post-merge high yo-yo (aim +1,500) when we are > 30 kt faster", cells(), d(),
                 fb(), pm_yoyo(1500, True)),
            v20x("c26_lyy", "c23_dl2dn + post-merge low yo-yo (aim -1,500) when the foe is > 30 kt faster", cells(), d(),
                 fb(), pm_yoyo(-1500, False))]


def before_press(node):
    """insert a copy of `node` before every press_always (the turn default) in every selector."""
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k == "selector" and isinstance(v, list):
                    for n in v:
                        walk(n)
                    out = []
                    for n in v:
                        if isinstance(n, dict) and n.get("action", {}).get("name") == "press_always":
                            out.append(copy.deepcopy(node))
                        out.append(n)
                    x[k] = out
                else:
                    walk(v)
        elif isinstance(x, list):
            for n in x:
                walk(n)
    return walk


def press_burst(b):
    """press_always g_burst 1.0 -> b (0 = sustained envelope Ps >= 0, 1 = instantaneous)."""
    def fn(t):
        hit = []
        def walk(x):
            if isinstance(x, dict):
                a = x.get("action")
                if isinstance(a, dict) and a.get("name") == "press_always":
                    a["g_burst"] = b; hit.append(a)
                for v in x.values():
                    walk(v)
            elif isinstance(x, list):
                for v in x:
                    walk(v)
        walk(t)
        assert hit
    return fn


def slice_open(t_s):
    """b2b opening 'slice away' (user notes 11-08): the first `t_s` s a max-thrust sustained-envelope turn toward the
    foe (rundown, g_burst 0) instead of the straight extend; same one-shot latch / position as delay_open."""
    def fn(t):
        i = idx(t, "stall_guard")
        t["selector"][i:i] = [{"cooldown": {"name": "b2b_delay_cd", "wait_s": 300.0,
                                            "child": seq(NOT(C("elapsed", min_s=t_s)),
                                                         action=dict(pursuit="rundown", g_burst=0.0,
                                                                     name="b2b_slice"))}}]
    return fn


def gen_r4c27():
    """R4 loop cycle 27 (user answers 11-08), one change each on c23_dl2dn:
    otp   after a head-on, foe behind (nose > 135 deg off, not head-on), 300-430 KCAS, first 120 s: go OVER THE TOP
          (aim +2,500 ft above the foe) instead of the press_always plane (split-S -> hard deck in c2; user: under is
          suicidal at 5,000 ft, over the top wins at ~350 kt, level turn below 300, Immelmann above 430);
    slc   'slice away' opening in c1-c3: 2 s max-thrust sustained turn toward the foe (rundown, g_burst 0) instead of
          the straight extend (no dead-astern split-S geometry);
    gdl   + c19_sh47gm13 doctrine (initial pull starts at 4,700 ft = unload earlier before the WEZ; g_min 1.3 holds
          the nose): the pass-1 aim item (23 % of dl2dn losses);
    sus   press_always g_burst 1.0 -> 0.5 (smoother sustained turn, less energy bleed: user 'do not over-pull')."""
    d = lambda **k: doctrine(**{**dict(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500), **k})
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    cells = lambda op=delay_open: b2b_cells({0: base() + [turn_down(-2500)], **{c: base() + [op(2.0)] for c in (1, 2, 3)}})
    otp = seq(NOT(C("elapsed", min_s=120)), C("nose_far", ata_deg=135), NOT(C("is_head_on", hca_deg=150)),
              NOT(C("below_fighting_speed", kcas=300)), NOT(C("above_fighting_speed", kcas=430)),
              action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=2500, name="pm_over_top"))
    return [v20x("c27_otp", "c23_dl2dn + over-the-top post-merge turn (foe behind, 300-430 KCAS, aim +2,500)", cells(),
                 d(), fb(), before_press(otp)),
            v20x("c27_slc", "c23_dl2dn with a 2 s slice-away (rundown, sustained) opening in c1-c3 instead of extend",
                 cells(slice_open), d(), fb()),
            v20x("c27_gdl", "c23_dl2dn + c19_sh47gm13 doctrine (slant_ft_hi 4,700, g_min 1.3)", cells(),
                 d(slant_ft_hi=4700, g_min=1.3), fb()),
            v20x("c27_sus", "c23_dl2dn with press_always g_burst 0.5 (was 1.0)", cells(), d(), fb(), press_burst(0.5))]


def before_gun(node):
    """insert a copy of `node` before every gun_track / ho_pure sequence in every selector (the jink placement)."""
    def last(n):
        return n["sequence"][-1].get("action", {}) if isinstance(n, dict) and "sequence" in n else {}

    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k == "selector" and isinstance(v, list):
                    for n in v:
                        walk(n)
                    out = []
                    for n in v:
                        if last(n).get("name") in ("gun_track", "ho_pure"):
                            out.append(copy.deepcopy(node))
                        out.append(n)
                    x[k] = out
                else:
                    walk(v)
        elif isinstance(x, list):
            for n in x:
                walk(n)
    return walk


def gen_r4c28():
    """R4 loop cycle 28 (11-08 mx3 audit + user answers), one change each on c23_dl2dn:
    rfl / rfx  pass-2 head-on REFUSAL when we are >= 60 kt faster (c3 later-pass class: us ~326 vs foe ~210 kt, the
               slow climber wins the nose race 5 vs 13 deg). From 22 s (after pass 1), head-on inside 8,000 ft (not
               merged 600), first 120 s: rfl = lag pursuit 3,000 ft (user: lag turn away, deny the snapshot, take the
               pass-3 rear quarter); rfx = extend (turn away at max thrust, 60 s cap). Before every gun_track / ho_pure.
               (No lateral aim offset exists in the DSL: aim_above_ft is vertical, lag aims along the foe's track.)
    ip6        doctrine initial_pull_g 6 (the legal minimum; the default 7 g pulse at the 4,000-4,500 ft slant band is
               the only high-G event in our pass-1 window, which is otherwise pure pursuit at 1.8-4.2 g; user asked
               for 4.5-5 g, outside the [6, 8] band)."""
    d = lambda **k: doctrine(**{**dict(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500), **k})
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    cells = lambda: b2b_cells({0: base() + [turn_down(-2500)], **{c: base() + [delay_open(2.0)] for c in (1, 2, 3)}})
    rf = lambda kt=60, **a: seq(C("elapsed", min_s=22), NOT(C("elapsed", min_s=120)), C("is_head_on", hca_deg=150),
                                C("merged", range_ft=8000), NOT(C("merged", range_ft=600)),
                                NOT(C("foe_faster", min_kt=-kt)),
                                action=dict(g_burst=1.0, g_full_ata_deg=20, name="ho_refuse", **a))
    # probe 11-08 (6 mx3 loss games, in-sample): rfx flips 4 / 4 c3 pass-2 losses, rfl 0 / 4, ip6 1 / 4; c0 pass-1
    # losses unchanged by all -> chain185 screens rfx / rfx4 / ip6 (rfl dropped)
    return [v20x("c28_rfl", "c23_dl2dn + pass-2 head-on refusal by lag pursuit 3,000 ft when >= 60 kt faster", cells(),
                 d(), fb(), before_gun(rf(pursuit="lag", lag_dist_ft=3000))),
            v20x("c28_rfx", "c23_dl2dn + pass-2 head-on refusal by extend when >= 60 kt faster", cells(), d(), fb(),
                 before_gun(rf(pursuit="extend"))),
            v20x("c28_rfx4", "c23_dl2dn + pass-2 head-on refusal by extend when >= 40 kt faster", cells(), d(), fb(),
                 before_gun(rf(40, pursuit="extend"))),
            v20x("c28_ip6", "c23_dl2dn + doctrine initial_pull_g 6 (was default 7)", cells(), d(initial_pull_g=6.0),
                 fb())]


def gen_r4c29():
    """R4 loop cycle 29 = ideas reused from rejected / held candidates (11-08 cross-candidate audit,
    lab/r2_tools/xcand.py, 728 paired games on the cycle-24 pools). One change each on c23_dl2dn except jc3:
    otpm  c27_otp gated to elapsed >= 22 s. otp (meant post-merge) changed pass 1 in 50 % of games (every c1 / c3
          game: the foe-behind 300-430 KCAS gate also fires in the opening turn-around); its pass-1-same games net
          +0.025 pts/g, the pass-1-changed ones -0.029;
    hyym  c26_hyy gated the same way (pass 1 changed in 39 %; split +0.023 / -0.038);
    rfx3  c28_rfx in start cell c3 only (partial screen: c3 +0.26, c1 -0.48, c2 -0.35; c3 is the cell it was built for);
    jc3   c25_jkdn + c24_c3nd (the two held changes, non-overlapping: jkdn changes pass 1 in 1 %, c3nd only c3).
    Gate: dl2dn pass-1 closest approach <= 20.6 s in 95 % of games of every cell (max 22.0 outside a c0 tail).
    Validated only on fresh pools (vbroad x vb8, rej4 x rj8, sdk_ex) + the lab battery (chain189)."""
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    cells = lambda c3=None: b2b_cells({0: base() + [turn_down(-2500)], 1: base() + [delay_open(2.0)],
                                       2: base() + [delay_open(2.0)],
                                       3: base() + ([delay_open(2.0)] if c3 is None else c3)})
    otpm = seq(C("elapsed", min_s=22), NOT(C("elapsed", min_s=120)), C("nose_far", ata_deg=135),
               NOT(C("is_head_on", hca_deg=150)), NOT(C("below_fighting_speed", kcas=300)),
               NOT(C("above_fighting_speed", kcas=430)),
               action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=2500, name="pm_over_top"))
    rfx = seq(C("elapsed", min_s=22), NOT(C("elapsed", min_s=120)), C("is_head_on", hca_deg=150),
              C("merged", range_ft=8000), NOT(C("merged", range_ft=600)), NOT(C("foe_faster", min_kt=-60)),
              action=dict(g_burst=1.0, g_full_ata_deg=20, name="ho_refuse", pursuit="extend"))
    return [v20x("c29_otpm", "c27_otp gated to elapsed >= 22 s (post-merge only)", cells(), d(), fb(),
                 before_press(otpm)),
            v20x("c29_hyym", "c26_hyy gated to elapsed >= 22 s (post-merge only)", cells(), d(), fb(),
                 pm_yoyo(1500, True, after_s=22.0)),
            v20x("c29_rfx3", "c28_rfx in start cell c3 only", cells([delay_open(2.0), before_gun(rfx)]), d(), fb()),
            v20x("c29_jc3", "c25_jkdn + c24_c3nd (no extend-first delay in c3)", cells([]), d(), fb(), jink(-3000))]


def gen_r4c30():
    """R4 loop cycle 30 (11-09 sdk_ex sanity check): c23_dl2dn hits the hard deck at 11.8 s, before any pass, vs SIX
    different sample agents on one c2 seed (start 6,078 ft): 2 s extend, then the turn-around rolls inverted into a
    split-S (pitch -78 deg, -5,000 ft), deck guard too late. Opponent-independent. Sweep (64 fresh c2 / c3 seeds vs
    examples/starter): crashes at 6,010 / 6,078 / 6,106 ft (any speed), survives from 6,209 ft; c3 never; c14 (no
    delay) and dl1lo (1 s) never. Start altitude is uniform 6,000-9,000 ft in c2 -> ~5 % of c2 games (~1.3 % of all
    games) are a certain loss vs ANY opponent. None of the R4 screening / validation / test-2 seed sets samples a c2
    start below 6,669 ft (sx8 did by chance), so no pool could see it.
    c2lo: c23_dl2dn with the c2 extend-first delay skipped when the start altitude is below 6,500 ft (~350 ft margin
          over the highest crash; changes ~17 % of c2 starts, everything else identical by construction)."""
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    cells = b2b_cells({0: base() + [turn_down(-2500)], 1: base() + [delay_open(2.0)],
                       2: base() + [delay_open(2.0, min_alt_ft=6500)], 3: base() + [delay_open(2.0)]})
    return [v20x("c30_c2lo", "c23_dl2dn with no c2 extend-first delay below 6,500 ft start altitude", cells, d(), fb())]


def gen_r4c31():
    """R4 loop cycle 31 (11-09 vbroad audit of c25_jkdn: c0 / c1 +0.03, c2 -0.08 where the jink fired in pass 1 in 53
    games, early_s gate only) -> jk22 = c25_jkdn with the jink gated to elapsed >= 22 s (post-pass-1, as c29 otpm /
    hyym). Hypothesis derived FROM vbroad -> validated only on vbroad2 (second fresh pool), never on vbroad."""
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    cells = lambda: b2b_cells({0: base() + [turn_down(-2500)], **{c: base() + [delay_open(2.0)] for c in (1, 2, 3)}})
    return [v20x("c31_jk22", "c25_jkdn with the jink gated to elapsed >= 22 s (post-pass-1 only)", cells(), d(), fb(),
                 jink(-3000, after_s=22.0))]


def low_level(floor_ft=4500, alt_ft=4500, foe_ft=500, name="low_level"):
    """below `floor_ft` with the foe >= `foe_ft` ft below: turn toward it with the aim point at the ABSOLUTE altitude
    `alt_ft` (level-off) instead of the pure pull at the foe; inserted before one_circle_slow / press_always in
    every selector (gun_track, head-on and chase nodes keep priority)."""
    node = seq(C("low_altitude", floor_ft=floor_ft), C("foe_below", min_ft=foe_ft),
               action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_alt_ft=alt_ft, name=name))

    def aname(n):
        if isinstance(n, dict) and "action" in n:
            return n["action"].get("name")
        if isinstance(n, dict) and "sequence" in n:
            return n["sequence"][-1].get("action", {}).get("name")

    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k == "selector" and isinstance(v, list):
                    for n in v:
                        walk(n)
                    i = next((i for i, n in enumerate(v) if aname(n) in ("one_circle_slow", "press_always")), None)
                    if i is not None:
                        v.insert(i, copy.deepcopy(node))
                else:
                    walk(v)
        elif isinstance(x, list):
            for n in x:
                walk(n)
    return walk


def gen_r4c32():
    """R4 loop cycle 32 (11-09 deck-loss traces): 6 of 6 dl2dn hard-deck losses after the opening (vbroad 5, sdk_ex
    1; foe already at 5-47 HP in 5) start the same way: press_always / one_circle_slow rolls inverted (roll 135-165)
    and pulls toward a foe BELOW at 3,700-4,100 ft -> pitch -50..-66 within 2 s. Then neither recovery works from
    there: recover_deck_stab (stable, foe below) PUSHES -1.8..-2.6 g for its 3 s commit (4 of 6), the turning
    recover_hard_deck rolls while pulling (2 of 6; = the c12 crash). Root cause = the nose-low pull near the deck ->
    prevent it: below 4,500 / 4,000 ft with the foe >= 500 ft below, turn toward it level-ish (aim at an absolute
    4,500 / 4,000 ft). One change on c23_dl2dn."""
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    # b2b cell branches only (other scenarios stay == dl2dn); fb() after b2b_cells as in dl2dn
    cells = lambda ll: b2b_cells({0: base() + [turn_down(-2500), ll], **{c: base() + [delay_open(2.0), ll] for c in (1, 2, 3)}})
    return [v20x("c32_ll45", "c23_dl2dn + low level-off (below 4,500 ft, foe >= 500 ft below: aim at 4,500 ft)",
                 cells(low_level(4500, 4500)), d(), fb()),
            v20x("c32_ll40", "c23_dl2dn + low level-off (below 4,000 ft, foe >= 500 ft below: aim at 4,000 ft)",
                 cells(low_level(4000, 4000)), d(), fb())]


def turn_level(alt_ft):
    """turn_down() with the aim point at the ABSOLUTE altitude `alt_ft` instead of an offset below the foe: until the
    nose is within 45 deg of the foe (first 30 s), pure full-G toward the foe's position at `alt_ft`."""
    def fn(t):
        i = idx(t, "gun_track") + 1
        t["selector"][i:i] = [seq(NOT(C("elapsed", min_s=30)), C("nose_far", ata_deg=45),
                                  action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_alt_ft=alt_ft,
                                              name="b2b_turn_level"))]
    return fn


def gen_r4c33():
    """R4 loop cycle 33 (11-09 vbroad audit): after the 2 s extend-first delay (c1-c3) the foe sits dead astern (ATA
    ~166) and the turn-around plane follows the foe's altitude: a split-S vs most foes, an over-the-top vs climbers.
    In the LOW cells the split-S costs ~4,500 ft: dl2dn's median pass-1 altitude is 2,536 / 3,526 ft in c2 (starts
    6,993 / 8,476 ft) -> deck guards fire around pass 1 (c2 seed 1284918342: 18 of 112 non-mirror games lost, 14 on
    pass-1 aim, median entry ATA 12.9 vs 5.6 on the higher c2 seed), the c2 < 6,150 ft crash (c30), and the c3
    post-merge deck losses (cycle 32). One change each on c23_dl2dn: a level-ish turn-around (aim at an absolute
    7,500 ft = middle of the 6-9 kft low-cell start band) in c2 only / c3 only."""
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    cells = lambda c2=(), c3=(): b2b_cells({0: base() + [turn_down(-2500)], 1: base() + [delay_open(2.0)],
                                           2: base() + [delay_open(2.0), *c2], 3: base() + [delay_open(2.0), *c3]})
    return [v20x("c33_lv2", "c23_dl2dn + level-ish turn-around (aim 7,500 ft absolute) in start cell c2",
                 cells(c2=[turn_level(7500)]), d(), fb()),
            v20x("c33_lv3", "c23_dl2dn + level-ish turn-around (aim 7,500 ft absolute) in start cell c3",
                 cells(c3=[turn_level(7500)]), d(), fb())]


def gen_r4c34(pick):
    """R4 rule v2s bundle (lab/R4_PLAN.md 11-09 10:15): c23_dl2dn + c30's c2 gate (no extend-first delay below a
    6,500 ft start) + the cycle-32 low level-off picked on the vbroad screen (`pick` = 'll40' | 'll45')."""
    ft = {"ll40": 4000, "ll45": 4500}[pick]
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    ll = lambda: low_level(ft, ft)
    cells = b2b_cells({0: base() + [turn_down(-2500), ll()], 1: base() + [delay_open(2.0), ll()],
                       2: base() + [delay_open(2.0, min_alt_ft=6500), ll()], 3: base() + [delay_open(2.0), ll()]})
    return [v20x(f"c34_fix{ft // 100}", f"c23_dl2dn + c30 c2 gate (6,500 ft) + c32 low level-off ({ft:,} ft)",
                 cells, d(), fb())]


def gen_r4c35():
    """R4 loop cycle 35 (11-09 c30 slice, interim 276 g): with no extend-first delay below 6,500 ft c30 won 276 / 276
    vs dl2dn 252, and not only on the crash starts (6,105-6,156 ft) - on the non-crash starts 6,262-6,476 ft too
    (dl2dn ~88 % W, HP +20..+39 / g for c30). Same mechanism over the whole low cell: after the 2 s extend the foe is
    dead astern and the turn-around is a split-S that ends near the deck (dl2dn median pass-1 altitude 2,536 / 3,526
    ft on the vbroad c2 seeds); without the delay the turn starts at ATA 139 and stays near level (c14). c2nd =
    c23_dl2dn with NO delay in start cell c2 (c2 branch = c14's), no threshold to tune; other cells identical."""
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    cells = b2b_cells({0: base() + [turn_down(-2500)], 1: base() + [delay_open(2.0)], 2: base(),
                       3: base() + [delay_open(2.0)]})
    return [v20x("c35_c2nd", "c23_dl2dn with no extend-first delay in start cell c2", cells, d(), fb())]


def turn_down_once(aim, merge_ft=3000, name="b2b_turn_down"):
    """turn_down() that dies at the first merge: a 300 s commit latch whose child fires when the range first comes
    inside `merge_ft` sits under an inverter at the head of the node's sequence. The node is reached right after the
    pass (gun_track / head-on nodes no longer apply, the foe is behind) while the range is still < merge_ft, so the
    latch sets then; before the first merge the node is exactly turn_down (c0 range > 4,600 ft from t = 0)."""
    def fn(t):
        i = idx(t, "gun_track") + 1
        latch = {"commit": {"name": f"{name}_merged", "duration_s": 300.0, "cooldown_s": 0.0,
                            "child": seq(C("merged", range_ft=merge_ft), action=dict(pursuit="pure", name=f"{name}_flag"))}}
        t["selector"][i:i] = [{"sequence": [NOT(latch), NOT(C("elapsed", min_s=30)), C("nose_far", ata_deg=45),
                                            {"action": dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20,
                                                            aim_above_ft=aim, name=name)}]}]
    return fn


def gen_r4c36():
    """R4 loop cycle 36 (11-09 traces of 8 dl2dn c0 losses vs non-mirror vbroad foes): b2b_turn_down (aim 2,500 ft
    below the foe while nose_far 45, first 30 s) RE-FIRES after pass 1 in all 8 for 7.7-10.9 s and dives 3,000-4,400
    ft (13,300 -> 9,000-11,000 ft) -> we are the fast jet at pass 2 (the later-pass loss pattern: 71 KCAS faster);
    deaths at 29-35 s. The c0 opening was validated for the turn-around; the post-merge firing is a leak (L3). c0
    pass-1 window entry >= 13.8 s (1,577 games). tdo = c23_dl2dn with turn_down latched off at the first merge
    (range < 3,000 ft); c0 only, other cells identical."""
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    cells = b2b_cells({0: base() + [turn_down_once(-2500)], **{c: base() + [delay_open(2.0)] for c in (1, 2, 3)}})
    return [v20x("c36_tdo", "c23_dl2dn with the c0 nose-low turn-around latched off at the first merge", cells, d(), fb())]


def gen_r4c37():
    """R4 loop cycle 37 (lab/R4_PLAN.md 11-13 19:45, pre-registered as 'c36_hj', renamed: cycle 36 = c36_tdo already
    existed): c37_hj = c30_c2lo + c29_hyym (post-merge high yo-yo when we are > 30 kt faster, elapsed >= 22 s) +
    c31_jk22 (head-on jink when our nose is out of the cone and the foe's is on us, elapsed >= 22 s). Two small
    post-merge positives (vbroad +0.035 / vbroad2 +0.016, CIs just below 0) acting in disjoint situations (yo-yo:
    mid-turn, not head-on; jink: head-on). Validated on fresh vbroad3 only."""
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    cells = b2b_cells({0: base() + [turn_down(-2500)], 1: base() + [delay_open(2.0)],
                       2: base() + [delay_open(2.0, min_alt_ft=6500)], 3: base() + [delay_open(2.0)]})
    return [v20x("c37_hj", "c30_c2lo + c29_hyym post-merge high yo-yo + c31_jk22 post-pass-1 head-on jink", cells, d(),
                 fb(), pm_yoyo(1500, True, after_s=22.0), jink(-3000, after_s=22.0))]


def gen_r4c38():
    """R4 final-selection variants (lab/R4_PLAN.md 11-13 20:40, pre-registered before any cycle-36/37 row): the
    combinations the selection rule may name, generated in advance. c2lo = c30's 6,500 ft c2 gate; tdo = c36's c0
    turn_down latch; hj = c29_hyym + c31_jk22 (whole tree, post-merge only).
    c37n_hj  = c23_dl2dn + hj            (c37 without the c30 gate: identical to c37 on every c2 start >= 6,500 ft)
    c38_hjt  = c37_hj + tdo               (c30 gate + hj + tdo)
    c38n_hjt = c37n_hj + tdo              (hj + tdo, no c30 gate)
    c39_fx   = c30_c2lo + tdo             (the two fixes only)"""
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    c0 = lambda tdo: [turn_down_once(-2500)] if tdo else [turn_down(-2500)]
    c2 = lambda lo: [delay_open(2.0, min_alt_ft=6500)] if lo else [delay_open(2.0)]
    cells = lambda lo, tdo: b2b_cells({0: base() + c0(tdo), 1: base() + [delay_open(2.0)], 2: base() + c2(lo),
                                       3: base() + [delay_open(2.0)]})
    hj = lambda: [pm_yoyo(1500, True, after_s=22.0), jink(-3000, after_s=22.0)]
    return [v20x("c37n_hj", "c23_dl2dn + c29_hyym + c31_jk22 (= c37_hj without the c30 gate)", cells(False, False), d(),
                 fb(), *hj()),
            v20x("c38_hjt", "c37_hj + c36_tdo (c30 gate + hyym + jk22 + c0 turn_down latch)", cells(True, True), d(),
                 fb(), *hj()),
            v20x("c38n_hjt", "c37n_hj + c36_tdo (hyym + jk22 + c0 turn_down latch, no c30 gate)", cells(False, True),
                 d(), fb(), *hj()),
            v20x("c39_fx", "c30_c2lo + c36_tdo (the two fixes only)", cells(True, True), d(), fb())]


def turn_down_pm(aim, kt=30, name="b2b_turn_down_pm", hp=None):
    """post-merge turn_down only while we are NOT the faster jet by >= kt (foe_faster(-kt): foe - own > -kt KCAS).
    Inserted right after the turn_down_once node: before the first merge that node fires whenever this one could
    (same conditions + one), so the opening is unchanged; after the merge latch this is the only turn_down."""
    def fn(t):
        i = idx(t, "b2b_turn_down") + 1
        pre = ([C("foe_faster", min_kt=-kt)] if kt is not None else []) + ([NOT(C("low_health", hp=hp))] if hp else [])
        t["selector"][i:i] = [seq(*pre, NOT(C("elapsed", min_s=30)), C("nose_far", ata_deg=45),
                                  action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=aim,
                                              name=name))]
    return fn


def gen_r4c40():
    """R4 loop cycle 40 (lab/R4_PLAN.md 11-13 23:50; traces of dl2dn c0 games in vbroad3 x vb3c0_12): the post-merge
    turn_down re-fire WINS when we leave the merge slower than the foe (rf_35 1888007888: 335 vs 383 kt, foe climbs
    and slows, we turn inside it; rf_06 2520938644: 340 vs 375 kt) and LOSES when we are already far faster
    (mx_03 2520938644: 478 vs 347 kt, dives to 6,000 ft at 480 kt, wide turn, foe nose-on first). c36_tdo removed the
    re-fire everywhere: +0.620 vs mx6 but rf5_v -0.113 (rf_35 10 of 12 seeds lost). tdv = tdo + the re-fire kept
    while we are less than 30 kt faster (pm_yoyo's 30 kt, not tuned). Variants for the selection rule:
    c40_tdv = c23_dl2dn + tdv; c41_hjv = c37_hj + tdv; c41n_hjv = c37n_hj + tdv; c41_fxv = c30_c2lo + tdv."""
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    c0 = lambda: [turn_down_once(-2500), turn_down_pm(-2500)]
    c2 = lambda lo: [delay_open(2.0, min_alt_ft=6500)] if lo else [delay_open(2.0)]
    cells = lambda lo: b2b_cells({0: base() + c0(), 1: base() + [delay_open(2.0)], 2: base() + c2(lo),
                                  3: base() + [delay_open(2.0)]})
    hj = lambda: [pm_yoyo(1500, True, after_s=22.0), jink(-3000, after_s=22.0)]
    return [v20x("c40_tdv", "c23_dl2dn with the c0 post-merge turn_down kept only while we are < 30 kt faster",
                 cells(False), d(), fb()),
            v20x("c41_hjv", "c37_hj + c40 tdv (c30 gate + hyym + jk22 + speed-gated post-merge turn_down)", cells(True),
                 d(), fb(), *hj()),
            v20x("c41n_hjv", "c37n_hj + c40 tdv (hyym + jk22 + speed-gated post-merge turn_down, no c30 gate)",
                 cells(False), d(), fb(), *hj()),
            v20x("c41_fxv", "c30_c2lo + c40 tdv (the two fixes, speed-gated variant)", cells(True), d(), fb())]


def gen_r4c42():
    """R4 loop cycle 42 (lab/R4_PLAN.md 11-14 15:40; workflow traces, v3.13, in-sample): in c2 (low-fast) a foe that
    turns in at t = 0 reaches our six during the 2 s extend-first delay; press_always then rolls a split-S and the
    deck guard (aim 4,000 ft above the foe) holds through pass 1 -> one-sided kill ~26 s or hard deck 23-24 s.
    c42 = the c2 delay also ends once one_circle holds (the foe turns toward us; one-shot through the existing latch).
    Against foes that also extend (two-circle) the tree is unchanged. One variant per possible final pick (c2 only):
    c42_dl = c23_dl2dn, c42_lo = c30_c2lo, c42_tdo = c36_tdo, c42_fx = c39_fx, c42_tdv = c40_tdv, c42_fxv = c41_fxv,
    each + the gate."""
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    c0 = {"td": lambda: [turn_down(-2500)], "tdo": lambda: [turn_down_once(-2500)],
          "tdv": lambda: [turn_down_once(-2500), turn_down_pm(-2500)]}
    cells = lambda c0k, lo: b2b_cells({0: base() + c0[c0k](), 1: base() + [delay_open(2.0)],
                                       2: base() + [delay_open(2.0, min_alt_ft=6500 if lo else None, turn_gate=True)],
                                       3: base() + [delay_open(2.0)]})
    spec = [("c42_dl", "c23_dl2dn", "td", False), ("c42_lo", "c30_c2lo", "td", True), ("c42_tdo", "c36_tdo", "tdo", False),
            ("c42_fx", "c39_fx", "tdo", True), ("c42_tdv", "c40_tdv", "tdv", False), ("c42_fxv", "c41_fxv", "tdv", True)]
    return [v20x(n, f"{src} + c2 extend-first delay ends when the foe turns toward us (one_circle)", cells(k, lo), d(), fb())
            for n, src, k, lo in spec]


def gen_r4c43():
    """R4 loop cycle 43 (lab/R4_PLAN.md 11-14 19:00; smoke 11-14 18:25, in-sample): c36_tdo's latch removed the c0
    post-merge turn_down everywhere; dl2dn's re-fire wins when we leave the merge slower (rf_35 / rf_06), c40_tdv's
    foe_faster(-30) gate is also true in equal-speed mirrors. tdf = tdo + the re-fire kept only while the FOE is
    >= 20 kt faster (foe_faster(20); one value, not tuned). One twin per tdo / tdv-family final pick, c0 only:
    c43_tdo <- c36_tdo / c40_tdv, c43_fx <- c39_fx / c41_fxv, c43_2tdo <- c42_tdo / c42_tdv, c43_2fx <- c42_fx / c42_fxv."""
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    cells = lambda lo, gate: b2b_cells({0: base() + [turn_down_once(-2500), turn_down_pm(-2500, kt=-20)],
                                        1: base() + [delay_open(2.0)],
                                        2: base() + [delay_open(2.0, min_alt_ft=6500 if lo else None, turn_gate=gate)],
                                        3: base() + [delay_open(2.0)]})
    spec = [("c43_tdo", "c36_tdo", False, False), ("c43_fx", "c39_fx", True, False),
            ("c43_2tdo", "c42_tdo", False, True), ("c43_2fx", "c42_fx", True, True)]
    return [v20x(n, f"{src} + c0 post-merge turn_down kept while the foe is >= 20 kt faster", cells(lo, g), d(), fb())
            for n, src, lo, g in spec]


def gen_r4c44():
    """R4 loop cycle 44 (lab/R4_PLAN.md 11-14 20:10; A result 11-14 20:03): c30's no-delay gate below 6,500 ft gained
    at c2 starts < ~6,200 ft (d +0.55..+1.05, the split-S -> hard-deck class) and lost at 6,200-6,500 ft (the delay
    helps there) -> A FAIL. c44 = the c2 extend-first delay skipped only below 6,200 ft start altitude (in-sample
    choice). One twin per possible final pick (A failed, so no c30-family pick), c2 only; each equals its c30-family
    counterpart with 6,500 -> 6,200: c44_dl <- c23_dl2dn, c44_tdo <- c36_tdo, c44_tdv <- c40_tdv, c44_tdf <- c43_tdo,
    c44_2dl <- c42_dl, c44_2tdo <- c42_tdo, c44_2tdv <- c42_tdv, c44_2tdf <- c43_2tdo."""
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    c0 = {"td": lambda: [turn_down(-2500)], "tdo": lambda: [turn_down_once(-2500)],
          "tdv": lambda: [turn_down_once(-2500), turn_down_pm(-2500)],
          "tdf": lambda: [turn_down_once(-2500), turn_down_pm(-2500, kt=-20)]}
    cells = lambda k, g: b2b_cells({0: base() + c0[k](), 1: base() + [delay_open(2.0)],
                                    2: base() + [delay_open(2.0, min_alt_ft=6200, turn_gate=g)],
                                    3: base() + [delay_open(2.0)]})
    spec = [("c44_dl", "c23_dl2dn", "td", False), ("c44_tdo", "c36_tdo", "tdo", False), ("c44_tdv", "c40_tdv", "tdv", False),
            ("c44_tdf", "c43_tdo", "tdf", False), ("c44_2dl", "c42_dl", "td", True), ("c44_2tdo", "c42_tdo", "tdo", True),
            ("c44_2tdv", "c42_tdv", "tdv", True), ("c44_2tdf", "c43_2tdo", "tdf", True)]
    return [v20x(n, f"{src} + no c2 extend-first delay below 6,200 ft start altitude", cells(k, g), d(), fb())
            for n, src, k, g in spec]


def aim_up(gun=None, ho=None, far=None, foe_ft=300, far_rng=12000, until_s=22.0):
    """Head-on pass from BELOW the foe: the commanded G is proportional to the nose -> aim-point angle, so pure pursuit
    lags a line of sight that rotates upward as we pass under the foe (trace 11-15: nose 4-7 deg low through the whole
    gun window, foe 0.4-1.9 deg). Feed-forward: copies of the head-on nodes with the aim point `gun` / `ho` / `far` ft
    ABOVE the foe, only while the foe is >= foe_ft above us (relative gate) and before `until_s` (pass 1; None = any
    time). gun -> before gun_track (window 3,000 ft / 30 deg, head-on 150); ho -> before ho_pure (same gates as
    ho_pure); far -> before ho_pure, 6,500 ft .. far_rng, head-on 120."""
    def fn(t):
        pre = [C("foe_above", min_ft=foe_ft)] + ([NOT(C("elapsed", min_s=until_s))] if until_s else [])
        act = lambda name, ft, **k: dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=ft, name=name, **k)
        if ho is not None or far is not None:
            i = idx(t, "ho_pure")
            new = []
            if far is not None:
                new.append(seq(*pre, C("is_head_on", hca_deg=120), C("merged", range_ft=far_rng),
                               NOT(C("merged", range_ft=6500)), C("closing", min_fps=600), action=act("ho_far_up", far)))
            if ho is not None:
                new.append(seq(*pre, C("is_head_on", hca_deg=150), C("merged", range_ft=6500),
                               NOT(C("merged", range_ft=3000)), C("closing", min_fps=600), action=act("ho_pure_up", ho)))
            t["selector"][i:i] = new
        if gun is not None:
            i = idx(t, "gun_track")
            t["selector"][i:i] = [seq(*pre, C("is_head_on", hca_deg=150), C("in_gun_envelope", range_ft=3000, ata_deg=30),
                                      action=act("gun_track_up", gun, track_rng_ft=3000, track_ata_deg=30))]
    return fn


def gen_r4c46(grid=None):
    """R4 loop cycle 46 (user 11-15 "fix weakness 1 and 2, pass-1 head-on geometry"): c23_dl2dn + aim_up in cells
    c0 / c1 only (c2 / c3 branches = c23_dl2dn exactly, so the c42 / c44 twins compose). grid: {name: aim_up kwargs}."""
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    grid = grid or {"c46_g1": dict(gun=130), "c46_h3": dict(ho=300), "c46_h3g1": dict(ho=300, gun=130),
                    "c46_f5h3g1": dict(far=500, ho=300, gun=130), "c46_h2g1": dict(ho=200, gun=130),
                    "c46_h4g15": dict(ho=400, gun=150), "c46_g2": dict(gun=200)}
    out = []
    for n, kw in grid.items():
        cells = b2b_cells({0: base() + [turn_down(-2500), aim_up(**kw)], 1: base() + [delay_open(2.0), aim_up(**kw)],
                           2: base() + [delay_open(2.0)], 3: base() + [delay_open(2.0)]})
        out.append(v20x(n, f"c23_dl2dn + head-on aim-up feed-forward in c0 / c1 ({kw})", cells, d(), fb()))
    return out


def gen_r4c46s():
    """Cycle 46 screen arms (lab/R4_PLAN.md 11-15 12:50; aim_up rejected on the paired probe). One change each on
    c23_dl2dn: gm15 = doctrine g_min 1.5 (the G floor of the proportional pull; global), dn10 = c0 nose-low
    turn-around aim -1,000 ft instead of -2,500 (c0 branch only), gm15dn10 = both."""
    d = lambda **k: doctrine(**{**dict(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500), **k})
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    cells = lambda aim: b2b_cells({0: base() + [turn_down(aim)], **{c: base() + [delay_open(2.0)] for c in (1, 2, 3)}})
    return [v20x("c46_gm15", "c23_dl2dn + doctrine g_min 1.5", cells(-2500), d(g_min=1.5), fb()),
            v20x("c46_dn10", "c23_dl2dn with the c0 nose-low turn-around aim -1,000 ft (was -2,500)", cells(-1000), d(), fb()),
            v20x("c46_gm15dn10", "c23_dl2dn + doctrine g_min 1.5 + c0 turn-around aim -1,000 ft", cells(-1000),
                 d(g_min=1.5), fb())]


def gen_r4c48():
    """R4 loop cycle 48 (lab/R4_PLAN.md 11-15 18:02; real scrim vs horse_power 11-15 + cross-fitted re-read of vbroad3 /
    vbroad4 c0 rows): removing the c0 post-merge turn_down re-fire (c36_tdo) gains 25-60 pp against opponents we beat
    < 75 % of the time (both lineages) and loses ~4 pp against opponents we always beat. In-game proxy for a strong
    foe = it damaged us in pass 1 (hp= our HP after the merge; enemy HP is not observable). turn_down_pm(hp=) keeps the
    re-fire only while our HP is still >= hp; kt adds c40_tdv's speed gate (None = no speed gate). c0 only."""
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    cells = lambda kt, hp, gate: b2b_cells({0: base() + [turn_down_once(-2500), turn_down_pm(-2500, kt=kt, hp=hp)],
                                            1: base() + [delay_open(2.0)],
                                            2: base() + [delay_open(2.0, turn_gate=gate)], 3: base() + [delay_open(2.0)]})
    spec = [("c48_tdh70", None, 70, False), ("c48_tdvh70", 30, 70, False), ("c48_tdvh100", 30, 100, False),
            ("c48_2tdh70", None, 70, True), ("c48_2tdvh70", 30, 70, True), ("c48_2tdvh100", 30, 100, True)]
    return [v20x(n, f"c23_dl2dn{' + c42 c2 gate' if g else ''} with the c0 post-merge turn_down kept only while our HP >= {hp}"
                    f"{' and we are < 30 kt faster' if kt else ''}", cells(kt, hp, g), d(), fb()) for n, kt, hp, g in spec]


def ho_stable_below(below=800, rng=6500, hca=150, name="ho_stable_below", **act):
    """Head-on approach from ABOVE a climbing foe (scrim 11-15 c2 + lab scan: we come over the top inverted, pure
    proportional pursuit pulls the nose down onto the target, the nose keeps falling while the LOS rises, RollOff flips
    ~180 deg and the roll takes the whole gun window; 3 of 8 inverted approaches, 0 of 41 upright). While the foe is
    >= `below` ft below us on a head-on approach, use mode stable (upright stable nose-on tracking) from `rng` ft, i.e.
    headon_stable_low's action ahead of ho_pure. No own-bank condition exists, foe_below is the proxy."""
    def fn(t):
        a = dict(pursuit="pure", mode="stable", g_burst=1.0, aim_above_ft=0, name=name)
        a.update(act)
        i = idx(t, "ho_pure")
        t["selector"][i:i] = [seq(C("foe_below", min_ft=below), C("is_head_on", hca_deg=hca), C("merged", range_ft=rng),
                                  NOT(C("merged", range_ft=3000)), C("closing", min_fps=600), action=a)]
    return fn


def gen_r4c49():
    """R4 loop cycle 49 (lab/R4_PLAN.md 11-15 18:50): c23_dl2dn + ho_stable_below in every cell (whole tree).
    c49_hsb = from 6,500 ft (ho_pure's window); c49_hsb9 = from 9,000 ft (more time to roll upright)."""
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    cells = lambda r: b2b_cells({0: base() + [turn_down(-2500), ho_stable_below(rng=r)],
                                 **{c: base() + [delay_open(2.0), ho_stable_below(rng=r)] for c in (1, 2, 3)}})
    return [v20x("c49_hsb", "c23_dl2dn + stable head-on approach while the foe is >= 800 ft below (from 6,500 ft)",
                 cells(6500), d(), fb()),
            v20x("c49_hsb9", "c23_dl2dn + stable head-on approach while the foe is >= 800 ft below (from 9,000 ft)",
                 cells(9000), d(), fb())]


def gen_r4c50():
    """R4 loop cycle 50 (lab/R4_PLAN.md 11-15 20:55; 12 real scrim games vs horse_power / Wild_Turkey / The_Chase, all
    of which turn at t = 0): in the cells that open with the 2 s extend-first delay we lose the pass-1 exchange (1 won,
    2 even, 5 lost of 8), in the no-delay openings we win it (3 of 4). Cycle 42's gate (the delay ends once the foe
    turns toward us, one_circle) passed its c2 screen on every pool. c50 = the same gate in c1 and c3 too; against foes
    that also extend the tree is unchanged. c50_g123 = c42_dl + gate in c1 / c3 (differs from c23_dl2dn in c1 / c2 / c3,
    from c42_dl in c1 / c3 only); c50_g13 = c23_dl2dn + gate in c1 / c3 only (pairs with dl2dn rows on every c2 key)."""
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    cells = lambda g2: b2b_cells({0: base() + [turn_down(-2500)], 1: base() + [delay_open(2.0, turn_gate=True)],
                                  2: base() + [delay_open(2.0, turn_gate=g2)], 3: base() + [delay_open(2.0, turn_gate=True)]})
    return [v20x("c50_g123", "c42_dl + the extend-first delay also ends on a foe turn-in in c1 and c3", cells(True), d(), fb()),
            v20x("c50_g13", "c23_dl2dn + the extend-first delay ends on a foe turn-in in c1 and c3", cells(False), d(), fb())]


def rd_gate(rng=9000, climb=None, after_s=None, hit=False):
    """Chasing a foe that disengages (scrim 11-15 + run1 pool traces): rd_chase runs it down in afterburner to 600-690
    kt while the range still OPENS (same aircraft, it left first), then it turns back and we meet it far above corner
    speed with the nose 12-13 deg behind a rising line of sight. rd_gate: no rundown while the range is opening and
    already beyond `rng` ft - the tree falls through to its normal pursuit (speed regulated to the fighting band).
    climb: instead trail in pure pursuit aimed `climb` ft above the foe (bank altitude for its return)."""
    def fn(t):
        i = idx(t, "rd_chase")
        far = [NOT(C("closing", min_fps=0)), NOT(C("merged", range_ft=rng))]
        if after_s:  # T51 11-16: without it the gate also replaces the 1-2 s opening rundown (t = 4-8 s, range
            far.insert(0, C("elapsed", min_s=float(after_s)))  # 12-14 kft opening) -> 13 % of standard games change, -1 HP
        if hit:  # T53 11-16: the whole HP cost vs standard foes sits in games we fly undamaged (we cannot be behind
            far.insert(0, C("low_health", hp=100))  # there: the rundown is safe); every runner-pool gain follows a hit
        node = t["selector"][i]["sequence"]
        node.insert(len(node) - 1, NOT({"sequence": far}))
        if climb is not None:
            t["selector"][i:i] = [seq(C("behind_foe", aspect_deg=60), NOT(C("is_head_on", hca_deg=90)), *far,
                                      action=dict(pursuit="pure", g_burst=0.0, g_full_ata_deg=20, aim_above_ft=climb,
                                                  name="trail_high"))]
    return fn


def gen_r4c51():
    """R4 loop cycle 51 (lab/R4_PLAN.md 11-15 22:10): c23_dl2dn + rd_gate in every cell. c51_rdg = no rundown while the
    range opens beyond 9,000 ft; c51_rdgh = the same + trail aimed 3,000 ft above the foe."""
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")]
    cells = lambda c, g2=False, **c2: b2b_cells({0: base() + [turn_down(-2500), rd_gate(climb=c)],
                                                 1: base() + [delay_open(2.0), rd_gate(climb=c)],
                                                 2: base() + [delay_open(2.0, turn_gate=g2, **c2), rd_gate(climb=c)],
                                                 3: base() + [delay_open(2.0), rd_gate(climb=c)]})
    return [v20x("c51_rdg", "c23_dl2dn + no rundown while the range opens beyond 9,000 ft", cells(None), d(), fb()),
            v20x("c51_rdgh", "c23_dl2dn + no rundown while the range opens beyond 9,000 ft, trail aimed 3,000 ft high",
                 cells(3000), d(), fb()),
            v20x("c51_2rdgh", "c42_dl (c2 turn gate) + no rundown while the range opens beyond 9,000 ft, trail aimed 3,000 ft high",
                 cells(3000, True), d(), fb()),
            v20x("c51_4rdgh", "c44_dl (no c2 delay below 6,200 ft) + no rundown while the range opens beyond 9,000 ft, trail aimed 3,000 ft high",
                 cells(3000, min_alt_ft=6200), d(), fb())]


def ho_gun(name="ho_gun", **act):
    """head-on gun phase (HCA >= 150, inside the 3,000 ft / 30 deg gun envelope, closing): its own action directly before
    gun_track, so the tail-chase gun_track is untouched. Real scrims 11-16 08:31: in the head-on WEZ our ATA drifts
    1.1 -> 4.8 deg from 2,850 to 400 ft (gun_track, G target ~1.0) while the foe holds ~1 deg."""
    def fn(t):
        a = dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=0, track_rng_ft=3000, track_ata_deg=30, name=name)
        a.update(act)
        a = {k: v for k, v in a.items() if v is not None}
        i = idx(t, "gun_track")
        t["selector"][i:i] = [seq(C("is_head_on", hca_deg=150), C("in_gun_envelope", range_ft=3000, ata_deg=30),
                                  C("closing", min_fps=600), action=a)]
    return fn


def ho_hold(ata=3.5, hi=5000, lo=3000, name="ho_hold"):
    """head-on approach with the nose ALREADY on (ATA <= `ata` deg) between `hi` and `lo` ft: hold it in mode stable.
    Stable guidance has no doctrine initial pull (tick trace 11-16 09:50: gmode stable_track, ATA 0.6-1.1 deg from
    5,000 to 2,500 ft, where the regulate path gets the 7 g pull at 4,500 ft and sits at 4-6 deg through the window).
    With a larger error the node fails and ho_pure keeps the pull, which is what nulls a 5-7 deg approach error
    (cycles 6 / 12). lo=None: the hold also covers the gun window (inserted before gun_track)."""
    def fn(t):
        c = [C("is_head_on", hca_deg=150), C("merged", range_ft=hi)] + ([NOT(C("merged", range_ft=lo))] if lo else []) +             [C("closing", min_fps=600), NOT(C("nose_far", ata_deg=ata))]
        a = dict(pursuit="pure", mode="stable", g_burst=1.0, aim_above_ft=0, name=name)
        i = idx(t, "ho_pure" if lo else "gun_track")
        t["selector"][i:i] = [seq(*c, action=a)]
    return fn


def ho_skip(ata=3.5, lo=3950, gate=4520, hi=4800, name="ho_skip"):
    """skip the doctrine initial pull ONLY when the nose is already on at band entry. Paired table 11-16 10:15 (72 keys,
    hh35 vs c42_dl): where the base pull overshoots (base window ATA 4-7+ deg) a stable hold gains (dealt 58.8 -> 57.8,
    35.0 -> 47.4; single games 35 -> 76, 48 -> 92), but where the pull WORKED (base ATA < 2 deg, dealt 75.3) a hold that
    takes over after the pull loses (63.2). So: latch (commit) the stable action only if ATA <= `ata` while still above
    the band (`gate`..`hi` ft, head-on, closing); the outer conditions cut the latch below `lo` ft. Not aligned at band
    entry -> never latched -> the tree is exactly the base (pull + regulate). lo=3950: back to ho_pure / gun_track after
    the band; lo=600: stable through the gun window."""
    def fn(t):
        a = dict(pursuit="pure", mode="stable", g_burst=1.0, aim_above_ft=0, name=name)
        latch = {"commit": {"name": name + "_latch", "duration_s": 3.0, "cooldown_s": 0.0,
                            "child": seq(NOT(C("merged", range_ft=gate)), NOT(C("nose_far", ata_deg=ata)), action=a)}}
        i = idx(t, "gun_track")
        t["selector"][i:i] = [{"sequence": [C("is_head_on", hca_deg=150), C("closing", min_fps=600), C("merged", range_ft=hi),
                                            NOT(C("merged", range_ft=lo)), latch]}]
    return fn


def gen_r4c52():
    """R4 loop cycle 52 (lab/R4_PLAN.md 11-16 09:00, user order "Make our first-pass aim tier better"): c42_dl with ONE
    head-on aim change each, same in every cell. gts = head-on gun phase in mode stable; gtl2 / gtl4 = head-on gun phase
    with lead 0.2 / 0.4 s; hos = stable head-on approach (6,500-3,000 ft); hr8 = the approach window from 8,000 ft;
    hosgts = hos + gts; sh48 = doctrine slant_ft_hi 4,800."""
    d = lambda hi=4500, lo=4000: doctrine(energy_backoff_floor=0.8, slant_ft_lo=lo, slant_ft_hi=hi)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    def cells(ho=dict(stable=False), gun=None, hold=None, skip=None):
        base = lambda: [lo_hs()[0], ho_pure(hca=150, **ho), drop_branch("level_descend")] + ([ho_gun(**gun)] if gun is not None else []) +             ([ho_hold(**hold)] if hold is not None else []) + ([ho_skip(**k) for k in (skip if isinstance(skip, list) else [skip])] if skip is not None else [])
        return b2b_cells({0: base() + [turn_down(-2500)], 1: base() + [delay_open(2.0)],
                          2: base() + [delay_open(2.0, turn_gate=True)], 3: base() + [delay_open(2.0)]})
    stab = dict(mode="stable", g_full_ata_deg=None)
    spec = [("c52_gts", "head-on gun phase in mode stable", cells(gun=stab), d()),
            ("c52_gtl2", "head-on gun phase with lead 0.2 s", cells(gun=dict(pursuit="lead", lead_time_s=0.2)), d()),
            ("c52_gtl4", "head-on gun phase with lead 0.4 s", cells(gun=dict(pursuit="lead", lead_time_s=0.4)), d()),
            ("c52_hos", "stable head-on approach", cells(ho=dict(stable=True)), d()),
            ("c52_hr8", "head-on approach window from 8,000 ft", cells(ho=dict(stable=False, rng=8000)), d()),
            ("c52_hosgts", "stable head-on approach + stable head-on gun phase", cells(ho=dict(stable=True), gun=stab), d()),
            ("c52_sh48", "doctrine slant_ft_hi 4,800", cells(), d(4800)),
            # 11-16 09:50 mechanism (tick trace): the doctrine initial pull (7 g between slant_ft_hi and slant_ft_lo) fires at
            # 4,500 ft with the nose already on (ATA 0.1 deg) and throws it to 4-6 deg for the whole gun window.
            # lo = hi -> zero-width band, no initial pull; 5,500-6,000 -> the pull is over 2,500 ft before the window.
            ("c52_s40", "doctrine slant_ft_lo = slant_ft_hi = 4,000 (no initial pull)", cells(), d(4000)),
            ("c52_s40gts", "no initial pull + stable head-on gun phase", cells(gun=stab), d(4000)),
            ("c52_s5560", "doctrine slant band 5,500-6,000 (early initial pull)", cells(), d(6000, 5500)),
            ("c52_s5560gts", "early initial pull + stable head-on gun phase", cells(gun=stab), d(6000, 5500)),
            # conditional: skip the pull only when the nose is already on at the band (stable hold 5,000-3,000 ft)
            ("c52_hh2", "stable hold 5,000-3,000 ft while ATA <= 2 deg", cells(hold=dict(ata=2)), d()),
            ("c52_hh35", "stable hold 5,000-3,000 ft while ATA <= 3.5 deg", cells(hold=dict(ata=3.5)), d()),
            ("c52_hh5", "stable hold 5,000-3,000 ft while ATA <= 5 deg", cells(hold=dict(ata=5)), d()),
            ("c52_hh35g", "stable hold from 5,000 ft through the gun window while ATA <= 3.5 deg", cells(hold=dict(ata=3.5, lo=None)), d()),
            ("c52_hh2g", "stable hold from 5,000 ft through the gun window while ATA <= 2 deg", cells(hold=dict(ata=2, lo=None)), d()),
            ("c52_hh5g", "stable hold from 5,000 ft through the gun window while ATA <= 5 deg", cells(hold=dict(ata=5, lo=None)), d()),
            ("c52_hh35g65", "stable hold from 6,500 ft through the gun window while ATA <= 3.5 deg", cells(hold=dict(ata=3.5, lo=None, hi=6500)), d()),
            # latched: decided once, above the band; base behaviour whenever the nose is not on there
            ("c52_sk2", "initial pull skipped (stable through the band) if ATA <= 2 deg at band entry", cells(skip=dict(ata=2)), d()),
            ("c52_sk35", "initial pull skipped (stable through the band) if ATA <= 3.5 deg at band entry", cells(skip=dict(ata=3.5)), d()),
            ("c52_sk5", "initial pull skipped (stable through the band) if ATA <= 5 deg at band entry", cells(skip=dict(ata=5)), d()),
            ("c52_sk35g", "initial pull skipped if ATA <= 3.5 deg at band entry, stable down to 600 ft", cells(skip=dict(ata=3.5, lo=600)), d()),
            # gun-window latch: stable from window entry (3,300-3,050 ft) down to 600 ft only if the nose is on there
            ("c52_gw15", "stable through the gun window if ATA <= 1.5 deg at window entry",
             cells(skip=dict(ata=1.5, lo=600, gate=3050, hi=3300, name="ho_gw")), d()),
            ("c52_sk35gw15", "sk35 + stable through the gun window if ATA <= 1.5 deg at window entry",
             cells(skip=[dict(ata=3.5), dict(ata=1.5, lo=600, gate=3050, hi=3300, name="ho_gw")]), d())]
    return [v20x(n, f"c42_dl + {txt}", c, dd, fb()) for n, txt, c, dd in spec]


def gen_r4c53():
    """R4 loop cycle 53 (lab/R4_PLAN.md 11-16 10:35): final-stack candidates on c42_dl.
    rg12 = the cycle 51 anti-runner change (no rundown + trail 3,000 ft high while the range opens beyond 9 kft) armed
    only after 12 s, i.e. never in the opening turn-around (first merge is at 13-21 s in every cell);
    sk35 = cycle 52 latched skip of the doctrine initial pull when the nose is on at band entry."""
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    def cells(skip=None, rg=True, hit=False):
        base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend")] +             ([ho_skip(**skip)] if skip is not None else []) + ([rd_gate(climb=3000, after_s=12, hit=hit)] if rg else [])
        return b2b_cells({0: base() + [turn_down(-2500)], 1: base() + [delay_open(2.0)],
                          2: base() + [delay_open(2.0, turn_gate=True)], 3: base() + [delay_open(2.0)]})
    spec = [("c53_rg12", "anti-runner gate armed after 12 s", cells()),
            ("c53_sk35rg12", "initial pull skipped when the nose is on at band entry (ATA <= 3.5) + anti-runner gate after 12 s",
             cells(skip=dict(ata=3.5))),
            ("c53_sk2rg12", "initial pull skipped when the nose is on at band entry (ATA <= 2) + anti-runner gate after 12 s",
             cells(skip=dict(ata=2))),
            ("c53_sk5rg12", "initial pull skipped when the nose is on at band entry (ATA <= 5) + anti-runner gate after 12 s",
             cells(skip=dict(ata=5))),
            ("c54_sk35rgh", "initial pull skipped when the nose is on at band entry (ATA <= 3.5) + anti-runner gate after 12 s, "
             "armed only once we have been hit (my HP < 100)", cells(skip=dict(ata=3.5), hit=True))]
    return [v20x(n, f"c42_dl + {txt}", c, d(), fb()) for n, txt, c in spec]


def ho_up(h=150, app=True, gun=True, above=300, fresh=False, hi=6500):
    """Head-on from BELOW (foe >= `above` ft higher, HCA >= 150, closing): aim `h` ft above the foe in the approach
    (6,500-3,000 ft) and / or the gun window. Real scrim 11-16 15:25 vs WhoAmI (c0 lost by 9.4 HP, c1 won 32 HP) + lab
    (306 head-on first passes of c52_sk35): the commanded G is proportional to the nose -> aim-point angle with a 1 g
    floor, so within ~3 deg of the aim point only 1 g is flown; a climbing jet then falls behind a rising line of
    sight (3.5 -> 5-7 deg through the window, all vertical) and reaches the < 2 deg tier in 22-37 % of passes from
    below vs 50-56 % co-altitude / above. The offset turns that lag into commanded error (docs: G follows the angle to
    the aim point, not the ATA to the foe)."""
    def fn(t):
        i = idx(t, "gun_track")
        new = []
        # fresh (screen 11-16 15:51): games whose pass 1 is untouched still lost 2 wins of 34 -> later passes; arm it
        # only while we are undamaged (the first exchange)
        fr = [NOT(C("low_health", hp=100))] if fresh else []
        if app:
            # hi (real scrim 11-16 18:42): with the offset on during the 7 g initial pull (4,500-4,000 ft) the pull lands
            # on the offset point, 2-3 deg above the foe, in steep climbs -> hi=3950 arms it only AFTER the pull
            new.append(seq(C("is_head_on", hca_deg=150), C("closing", min_fps=600), C("merged", range_ft=hi),
                           NOT(C("merged", range_ft=3000)), C("foe_above", min_ft=above), *fr,
                           action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=h, name="ho_up")))
        if gun:
            new.append(seq(C("is_head_on", hca_deg=150), C("in_gun_envelope", range_ft=3000, ata_deg=30),
                           C("closing", min_fps=600), C("foe_above", min_ft=above), *fr,
                           action=dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=h, track_rng_ft=3000,
                                       track_ata_deg=30, name="ho_up_gun")))
        t["selector"][i:i] = new
    return fn


def gen_r4c55():
    """R4 loop cycle 55 (lab/R4_PLAN.md 11-16 15:45): aim above the foe when we merge from below. Screen / confirmation
    arms on c52_sk35 (base rows exist on the c52_x / c52_v keys); *_rgh = the same lever on the final c54_sk35rgh."""
    d = lambda: doctrine(energy_backoff_floor=0.8, slant_ft_lo=4000, slant_ft_hi=4500)
    fb = lambda: deck_stab(3.0, 0.0, 1000)
    def cells(up, rg=False):
        base = lambda: [lo_hs()[0], ho_pure(hca=150, stable=False), drop_branch("level_descend"), ho_skip(ata=3.5),
                        ho_up(**up)] + ([rd_gate(climb=3000, after_s=12, hit=True)] if rg else [])
        return b2b_cells({0: base() + [turn_down(-2500)], 1: base() + [delay_open(2.0)],
                          2: base() + [delay_open(2.0, turn_gate=True)], 3: base() + [delay_open(2.0)]})
    arms = [("u100", "aim 100 ft above the foe (approach + gun window) when head-on from below", dict(h=100)),
            ("u200", "aim 200 ft above the foe (approach + gun window) when head-on from below", dict(h=200)),
            ("ua200", "aim 200 ft above the foe in the approach only (6,500-3,000 ft) when head-on from below",
             dict(h=200, gun=False)),
            ("ua200u", "aim 200 ft above the foe in the approach only when head-on from below, while undamaged",
             dict(h=200, gun=False, fresh=True)),
            ("ua300u", "aim 300 ft above the foe in the approach only when head-on from below, while undamaged",
             dict(h=300, gun=False, fresh=True)),
            ("p300", "aim 300 ft above the foe only after the initial pull (3,950-3,000 ft) when head-on from below, while undamaged",
             dict(h=300, gun=False, fresh=True, hi=3950)),
            ("p500", "aim 500 ft above the foe only after the initial pull (3,950-3,000 ft) when head-on from below, while undamaged",
             dict(h=500, gun=False, fresh=True, hi=3950))]
    out = []
    for n, txt, up in arms:
        out.append(v20x(f"c55_{n}", f"c42_dl + sk35 + {txt}", cells(up), d(), fb()))
        out.append(v20x(f"c55_{n}rgh", f"c54_sk35rgh + {txt}", cells(up, rg=True), d(), fb()))
    return out


if __name__ == "__main__":
    if "--r4c55" in sys.argv:
        for p in gen_r4c55():
            print(p)
        sys.exit(0)
    if "--r4c53" in sys.argv:
        for p in gen_r4c53():
            print(p)
        sys.exit(0)
    if "--r4c52" in sys.argv:
        for p in gen_r4c52():
            print(p)
        sys.exit(0)
    if "--r4c51" in sys.argv:
        for p in gen_r4c51():
            print(p)
        sys.exit(0)
    if "--r4c50" in sys.argv:
        for p in gen_r4c50():
            print(p)
        sys.exit(0)
    if "--r4c49" in sys.argv:
        for p in gen_r4c49():
            print(p)
        sys.exit(0)
    if "--r4c48" in sys.argv:
        for p in gen_r4c48():
            print(p)
        sys.exit(0)
    if "--r4c46s" in sys.argv:
        for p in gen_r4c46s():
            print(p)
        sys.exit(0)
    if "--r4c46" in sys.argv:
        for p in gen_r4c46():
            print(p)
        sys.exit(0)
    if "--r4c44" in sys.argv:
        for p in gen_r4c44():
            print(p)
        sys.exit(0)
    if "--r4c43" in sys.argv:
        for p in gen_r4c43():
            print(p)
        sys.exit(0)
    if "--r4c42" in sys.argv:
        for p in gen_r4c42():
            print(p)
        sys.exit(0)
    if "--r4c40" in sys.argv:
        for p in gen_r4c40():
            print(p)
        sys.exit(0)
    if "--r4c38" in sys.argv:
        for p in gen_r4c38():
            print(p)
        sys.exit(0)
    if "--r4c37" in sys.argv:
        for p in gen_r4c37():
            print(p)
        sys.exit(0)
    if "--r4c36" in sys.argv:
        for p in gen_r4c36():
            print(p)
        sys.exit(0)
    if "--r4c35" in sys.argv:
        for p in gen_r4c35():
            print(p)
        sys.exit(0)
    if "--r4c34" in sys.argv:
        for p in gen_r4c34(sys.argv[sys.argv.index("--r4c34") + 1]):
            print(p)
        sys.exit(0)
    if "--r4c33" in sys.argv:
        for p in gen_r4c33():
            print(p)
        sys.exit(0)
    if "--r4c32" in sys.argv:
        for p in gen_r4c32():
            print(p)
        sys.exit(0)
    if "--r4c31" in sys.argv:
        for p in gen_r4c31():
            print(p)
        sys.exit(0)
    if "--r4c30" in sys.argv:
        for p in gen_r4c30():
            print(p)
        sys.exit(0)
    if "--r4c29" in sys.argv:
        for p in gen_r4c29():
            print(p)
        sys.exit(0)
    if "--r4c28" in sys.argv:
        for p in gen_r4c28():
            print(p)
        sys.exit(0)
    if "--r4c27" in sys.argv:
        for p in gen_r4c27():
            print(p)
        sys.exit(0)
    if "--r4c26" in sys.argv:
        for p in gen_r4c26():
            print(p)
        sys.exit(0)
    if "--r4c25" in sys.argv:
        for p in gen_r4c25():
            print(p)
        sys.exit(0)
    if "--r4c24" in sys.argv:
        for p in gen_r4c24():
            print(p)
        sys.exit(0)
    if "--r4c23" in sys.argv:
        for p in gen_r4c23():
            print(p)
        sys.exit(0)
    if "--r4c22" in sys.argv:
        for p in gen_r4c22():
            print(p)
        sys.exit(0)
    if "--r4c21" in sys.argv:
        for p in gen_r4c21():
            print(p)
        sys.exit(0)
    if "--r4c20" in sys.argv:
        for p in gen_r4c20():
            print(p)
        sys.exit(0)
    if "--r4c19" in sys.argv:
        for p in gen_r4c19():
            print(p)
        sys.exit(0)
    if "--r4c18" in sys.argv:
        for p in gen_r4c18():
            print(p)
        sys.exit(0)
    if "--r4c17" in sys.argv:
        for p in gen_r4c17():
            print(p)
        sys.exit(0)
    if "--r4c16" in sys.argv:
        for p in gen_r4c16():
            print(p)
        sys.exit(0)
    if "--r4c15" in sys.argv:
        for p in gen_r4c15():
            print(p)
        sys.exit(0)
    if "--r4c14" in sys.argv:
        for p in gen_r4c14():
            print(p)
        sys.exit(0)
    if "--r4c13" in sys.argv:
        for p in gen_r4c13():
            print(p)
        sys.exit(0)
    if "--r4c12" in sys.argv:
        for p in gen_r4c12():
            print(p)
        sys.exit(0)
    if "--r4c10" in sys.argv:
        for p in gen_r4c10():
            print(p)
        sys.exit(0)
    if "--r4c9" in sys.argv:
        for p in gen_r4c9():
            print(p)
        sys.exit(0)
    if "--r4c7f" in sys.argv:
        for p in gen_r4c7f():
            print(p)
        sys.exit(0)
    if "--r4c7e" in sys.argv:
        for p in gen_r4c7e():
            print(p)
        sys.exit(0)
    if "--r4c7d" in sys.argv:
        for p in gen_r4c7d():
            print(p)
        sys.exit(0)
    if "--r4c8" in sys.argv:
        for p in gen_r4c8():
            print(p)
        sys.exit(0)
    if "--r4c7c" in sys.argv:
        for p in gen_r4c7c():
            print(p)
        sys.exit(0)
    if "--r4c7b" in sys.argv:
        for p in gen_r4c7b():
            print(p)
        sys.exit(0)
    if "--r4c7" in sys.argv:
        for p in gen_r4c7():
            print(p)
        sys.exit(0)
    if "--r4c6" in sys.argv:
        for p in gen_r4c6():
            print(p)
        sys.exit(0)
    if "--r4c5" in sys.argv:
        for p in gen_r4c5():
            print(os.path.relpath(p, ROOT).replace("\\", "/"))
    elif "--r4c4" in sys.argv:
        for p in gen_r4c4():
            print(os.path.relpath(p, ROOT).replace("\\", "/"))
    elif "--r4c3" in sys.argv:
        for p in gen_r4c3():
            print(os.path.relpath(p, ROOT).replace("\\", "/"))
    elif "--r4c2" in sys.argv:
        for p in gen_r4c2():
            print(os.path.relpath(p, ROOT).replace("\\", "/"))
    elif "--r4c1" in sys.argv:
        for p in gen_r4c1():
            print(os.path.relpath(p, ROOT).replace("\\", "/"))
    elif "--bb5" in sys.argv:
        for p in gen_bb5():
            print(os.path.relpath(p, ROOT).replace("\\", "/"))
    elif "--bb4" in sys.argv:
        for p in gen_bb4():
            print(os.path.relpath(p, ROOT).replace("\\", "/"))
    elif "--bb3" in sys.argv:
        for p in gen_bb3():
            print(os.path.relpath(p, ROOT).replace("\\", "/"))
    elif "--bb2" in sys.argv:
        for p in gen_bb2():
            print(os.path.relpath(p, ROOT).replace("\\", "/"))
    elif "--bb1" in sys.argv:
        for p in gen_bb1():
            print(os.path.relpath(p, ROOT).replace("\\", "/"))
    elif "--v24" in sys.argv:
        for p in gen_v24():
            print(os.path.relpath(p, ROOT).replace("\\", "/"))
    elif "--hf2" in sys.argv:
        for p in gen_hf2():
            print(os.path.relpath(p, ROOT).replace("\\", "/"))
    elif "--hf" in sys.argv:
        for p in gen_hf():
            print(os.path.relpath(p, ROOT).replace("\\", "/"))
    elif "--gl" in sys.argv:
        for p in gen_gl():
            print(os.path.relpath(p, ROOT).replace("\\", "/"))
    elif "--en" in sys.argv:
        for p in gen_en():
            print(os.path.relpath(p, ROOT).replace("\\", "/"))
    elif "--rs" in sys.argv:
        for p in gen_rs():
            print(os.path.relpath(p, ROOT).replace("\\", "/"))
    elif "--xr" in sys.argv:
        for p in gen_xr():
            print(os.path.relpath(p, ROOT).replace("\\", "/"))
    elif "--ti" in sys.argv:
        for p in gen_ti():
            print(os.path.relpath(p, ROOT).replace("\\", "/"))
    elif "--et" in sys.argv:
        for p in gen_et():
            print(os.path.relpath(p, ROOT).replace("\\", "/"))
    elif "--deck" in sys.argv:
        for p in gen_deck():
            print(os.path.relpath(p, ROOT).replace("\\", "/"))
    elif "--all" in sys.argv:
        for p in build_all():
            print(os.path.relpath(p, ROOT).replace("\\", "/"))
    else:
        print(__doc__)
