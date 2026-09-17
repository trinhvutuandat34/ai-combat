"""Compose a tree from a base plus a sequence of named, measured modifications.

The apex_v4 search produces changes one at a time, each A/B'd on its own. Keepers then
have to be stacked, and hand-merging generated YAML is where accidental second changes
creep in. Every change tested so far is registered here by name, so a combination is
one command and records exactly what it contains:

  python lab/compose.py my_agents/apex_v1.yaml my_agents/v4c_a.yaml headon_pure hs_threat
  python lab/compose.py BASE OUT headon_pure yoyo_floor8k lead_pull.g_burst=0.45
  python lab/compose.py --list

Arguments after OUT are applied in order. A name is a registered op; `node.param=value`
sets a parameter on the uniquely named action/commit/cooldown node (as lab/variant.py);
`doctrine.key=value` sets a doctrine field. Ops check their preconditions and fail loudly
rather than silently doing nothing - an A/B that measures a no-op is worse than an error.
The result is validated with the engine's own loader.
"""
from __future__ import annotations

import argparse
import os
import sys

import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

SCHEMA_LINE = "# yaml-language-server: $schema=../docs/agent.schema.json\n"


# ---- tree helpers ---------------------------------------------------------------------

def top_index(tree, name):
    """Index of the top-level selector child containing a node named `name`."""
    for i, child in enumerate(tree["selector"]):
        if find_named(child, name):
            return i
    raise SystemExit(f"no top-level branch contains node {name!r}")


def find_named(node, name, parent_key=None, out=None):
    """Every non-condition mapping whose `name` is `name`."""
    out = [] if out is None else out
    if isinstance(node, dict):
        if node.get("name") == name and parent_key != "condition":
            out.append(node)
        for k, v in node.items():
            find_named(v, name, k, out)
    elif isinstance(node, list):
        for v in node:
            find_named(v, name, parent_key, out)
    return out


def one_named(tree, name):
    hits = find_named(tree, name)
    if len(hits) != 1:
        raise SystemExit(f"node {name!r} matched {len(hits)} nodes, need exactly 1")
    return hits[0]


def conditions_named(node, name, out=None):
    """Every {condition: {name: ...}} wrapper for condition `name` under `node`."""
    out = [] if out is None else out
    if isinstance(node, dict):
        c = node.get("condition")
        if isinstance(c, dict) and c.get("name") == name:
            out.append(node)
        for v in node.values():
            conditions_named(v, name, out)
    elif isinstance(node, list):
        for v in node:
            conditions_named(v, name, out)
    return out


def cond(name, **kw):
    return {"condition": {"name": name, **kw}}


def inv(name, **kw):
    return {"inverter": cond(name, **kw)}


def act(**kw):
    return {"action": kw}


def insert_above(tree, anchor, node, guard):
    if find_named(tree, guard):
        raise SystemExit(f"tree already contains {guard!r}")
    tree["selector"].insert(top_index(tree, anchor), node)


# ---- registered ops (each one was measured on its own first) ---------------------------

def headon_pure(t):
    """Pure pursuit through the head-on approach, 8,000 -> 3,000 ft. battery 69 -> 84."""
    insert_above(t, "close_hold", {"sequence": [
        cond("is_head_on", hca_deg=150), cond("merged", range_ft=8000), inv("merged", range_ft=3000),
        act(pursuit="pure", g_burst=0.5, g_full_ata_deg=20, track_rng_ft=3000, track_ata_deg=30,
            name="headon_setup")]}, guard="headon_setup")


def _headon_setup_seq(t):
    seq = t["selector"][top_index(t, "headon_setup")].get("sequence")
    if seq is None:
        raise SystemExit("headon_setup branch is not a plain sequence")
    return seq


def hs_hca120(t):
    """headon_setup gate is_head_on hca 150 -> 120 (offset merges)."""
    hits = [n for n in _headon_setup_seq(t) if n.get("condition", {}).get("name") == "is_head_on"]
    if len(hits) != 1:
        raise SystemExit("hs_hca120 needs exactly one is_head_on gate in headon_setup")
    hits[0]["condition"]["hca_deg"] = 120


def hs_threat(t):
    """headon_setup gate = foe_threat 120 and my ATA < 60, instead of is_head_on."""
    seq = _headon_setup_seq(t)
    idx = [i for i, n in enumerate(seq) if n.get("condition", {}).get("name") == "is_head_on"]
    if len(idx) != 1:
        raise SystemExit("hs_threat needs exactly one is_head_on gate in headon_setup")
    seq[idx[0]:idx[0] + 1] = [cond("foe_threat", aspect_deg=120), inv("nose_far", ata_deg=60)]


def yoyo_floor8k(t):
    """No low yo-yo dive cut below 8,000 ft (was 4,500)."""
    hits = [h for h in conditions_named(t["selector"][top_index(t, "yoyo_dive_cut")], "low_altitude")
            if h["condition"].get("floor_ft") == 4500]
    if len(hits) != 1:
        raise SystemExit("yoyo_floor8k needs the floor_ft 4500 gate on yoyo_dive_cut")
    hits[0]["condition"]["floor_ft"] = 8000


def er_level(t):
    """energy_recover stops descending (aim_above_ft -600 -> 0)."""
    one_named(t, "energy_recover")["aim_above_ft"] = 0


def stall_guard(t):
    """Top-priority unload below 190 KCAS (rulebook 5: 10 s under 100 kts = instant loss). energy_recover
    sits below close_hold / low_yoyo and gets starved in long defensive fights, which is where the
    higher-burst variants stall out. Placed directly under deck_guard, above every scoring branch."""
    insert_above(t, "ot_gun_track", {"sequence": [
        cond("below_fighting_speed", kcas=190),
        act(pursuit="lag", lag_dist_ft=1500, aim_above_ft=-1500, g_burst=0.0, g_full_ata_deg=90,
            name="stall_guard")]}, guard="stall_guard")


def sg_kcas140(t):
    """stall_guard trigger 190 -> 140 KCAS: BEM 4.5.39's low-aspect defense deliberately flies 160-180 kt to
    create closure problems; the stall rule is < 100 kt for 10 s, so 140 still leaves margin."""
    hits = conditions_named(t["selector"][top_index(t, "stall_guard")], "below_fighting_speed")
    if len(hits) != 1:
        raise SystemExit("sg_kcas140 needs the below_fighting_speed gate on stall_guard")
    hits[0]["condition"]["kcas"] = 140


def sg_kcas220(t):
    """stall_guard trigger 190 -> 220 KCAS (at 190 the unload starts too late to stop the stall)."""
    hits = conditions_named(t["selector"][top_index(t, "stall_guard")], "below_fighting_speed")
    if len(hits) != 1:
        raise SystemExit("sg_kcas220 needs the below_fighting_speed gate on stall_guard")
    hits[0]["condition"]["kcas"] = 220


def sg_kcas250(t):
    """stall_guard trigger 190 -> 250 KCAS."""
    hits = conditions_named(t["selector"][top_index(t, "stall_guard")], "below_fighting_speed")
    if len(hits) != 1:
        raise SystemExit("sg_kcas250 needs the below_fighting_speed gate on stall_guard")
    hits[0]["condition"]["kcas"] = 250


def er_kcas300(t):
    """energy_recover triggers at 300 KCAS instead of 265: the pre-engine-fix burst values (lead_pull 0.6,
    yoyo_dive_cut 0.4) win cells but drain energy into stall losses - recover earlier to pay for them."""
    hits = conditions_named(t["selector"][top_index(t, "energy_recover")], "below_fighting_speed")
    if len(hits) != 1:
        raise SystemExit("er_kcas300 needs the below_fighting_speed gate on energy_recover")
    hits[0]["condition"]["kcas"] = 300


def er_unload(t):
    """energy_recover gentlest G schedule, so it actually regains speed."""
    one_named(t, "energy_recover")["g_full_ata_deg"] = 90


def lp_threat_closing(t):
    """High-burst re-acquire only against a closing, path-threatening foe."""
    insert_above(t, "lead_pull", {"sequence": [
        cond("nose_far", ata_deg=50), cond("foe_path_threat", vel_aa_deg=120), cond("closing", min_fps=100),
        act(pursuit="lead", lead_time_s=1.3, g_burst=0.6, g_full_ata_deg=30, name="lead_pull_aggr")]},
        guard="lead_pull_aggr")


def lp_energy(t):
    """High-burst re-acquire only when above 360 KCAS."""
    insert_above(t, "lead_pull", {"sequence": [
        cond("nose_far", ata_deg=50), cond("above_fighting_speed", kcas=360),
        act(pursuit="lead", lead_time_s=1.3, g_burst=0.6, g_full_ata_deg=30, name="lead_pull_fast")]},
        guard="lead_pull_fast")


def trade_jink(t):
    """Short POM jink when out-aimed inside a head-on cone."""
    insert_above(t, "gun_track", {"commit": {
        "name": "trade_jink_hold", "duration_s": 1.5, "cooldown_s": 1.0, "child": {"sequence": [
            cond("in_gun_envelope", range_ft=3000, ata_deg=30), cond("nose_far", ata_deg=15),
            cond("foe_threat", aspect_deg=165), cond("is_head_on", hca_deg=150),
            act(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=-2500, name="trade_jink")]}}},
        guard="trade_jink")


def extend_chase(t):
    """Lead chase when the foe opens range outside gun range."""
    insert_above(t, "low_yoyo", {"sequence": [
        cond("foe_extending", closure_fps=0, range_ft=9000), inv("merged", range_ft=3000),
        inv("nose_far", ata_deg=90),
        act(pursuit="lead", lead_time_s=1.2, g_burst=0.5, g_full_ata_deg=25, name="extend_chase")]},
        guard="extend_chase")


def hs_hybrid(t):
    """headon_setup gate = is_head_on (current hca) OR (foe_threat 150 and my ATA < 30)."""
    seq = _headon_setup_seq(t)
    idx = [i for i, n in enumerate(seq) if n.get("condition", {}).get("name") == "is_head_on"]
    if len(idx) != 1:
        raise SystemExit("hs_hybrid needs exactly one is_head_on gate in headon_setup")
    hca = seq[idx[0]]["condition"].get("hca_deg", 150)
    seq[idx[0]] = {"selector": [cond("is_head_on", hca_deg=hca), {"sequence": [
        cond("foe_threat", aspect_deg=150), inv("nose_far", ata_deg=30)]}]}


def gun_precise(t):
    """Precision tracking branch above gun_track: <2,500 ft & ATA<15 -> pure, burst 0.9, track 2500/15."""
    insert_above(t, "gun_track", {"sequence": [
        cond("in_gun_envelope", range_ft=2500, ata_deg=15),
        act(pursuit="pure", g_burst=0.9, g_full_ata_deg=20, track_rng_ft=2500, track_ata_deg=15,
            name="gun_precise")]}, guard="gun_precise")


def hs_nose45(t):
    """headon_setup also requires my ATA < 45, so circling fights fall through to lead_pull / yo-yo."""
    seq = _headon_setup_seq(t)
    if any(n.get("inverter", {}).get("condition", {}).get("name") == "nose_far" for n in seq):
        raise SystemExit("headon_setup already has a nose_far inverter gate")
    seq.insert(len(seq) - 1, inv("nose_far", ata_deg=45))


def _guns_defense_seq(t):
    child = one_named(t, "guns_defense").get("child", {})
    seq = child.get("sequence")
    if seq is None:
        raise SystemExit("guns_defense child is not a plain sequence")
    return seq


def gd_no_headon(t):
    """No guns-defense jink in a head-on approach (it spoiled our aim just before the WEZ)."""
    seq = _guns_defense_seq(t)
    seq.insert(len(seq) - 1, inv("is_head_on", hca_deg=150))


def gd_range3k(t):
    """guns_defense trigger range 4,000 -> 3,000 ft."""
    hits = [n for n in _guns_defense_seq(t)
            if n.get("condition", {}).get("name") == "merged" and n["condition"].get("range_ft") == 4000]
    if len(hits) != 1:
        raise SystemExit("gd_range3k needs the merged range_ft 4000 gate in guns_defense")
    hits[0]["condition"]["range_ft"] = 3000


def trade_jink_path(t):
    """trade_jink, but only when his flight path is also on me (spares breaking/extending foes)."""
    trade_jink(t)
    seq = one_named(t, "trade_jink_hold")["child"]["sequence"]
    seq.insert(len(seq) - 1, cond("foe_path_threat", vel_aa_deg=160))


def _ho_climb(t, anchor, climb_ft):
    insert_above(t, anchor, {"sequence": [
        cond("is_head_on", hca_deg=150), cond("foe_threat", aspect_deg=160),
        cond("merged", range_ft=5000), inv("merged", range_ft=2000),
        act(pursuit="pure", g_burst=0.8, g_full_ata_deg=20, aim_above_ft=climb_ft, name="ho_avoid")]},
        guard="ho_avoid")


def ho_refuse(t):
    """Refuse the head-on gun trade: above gun_track, climb 3,000 ft off his line from 5,000 to 2,000 ft."""
    _ho_climb(t, "gun_track", 3000)


def ho_soft(t):
    """Soft trade refusal: above guns_defense (still shoots if already aimed), 1,500 ft climb offset."""
    _ho_climb(t, "guns_defense", 1500)


def _trade_jink_thresholds(t, my_ata=None, his_aspect=None):
    trade_jink(t)
    for n in one_named(t, "trade_jink_hold")["child"]["sequence"]:
        c = n.get("condition", {})
        if my_ata is not None and c.get("name") == "nose_far":
            c["ata_deg"] = my_ata
        if his_aspect is not None and c.get("name") == "foe_threat":
            c["aspect_deg"] = his_aspect


def tj_ata20(t):
    """trade_jink only when clearly out-aimed: my ATA > 20 (was 15)."""
    _trade_jink_thresholds(t, my_ata=20)


def tj_aim170(t):
    """trade_jink only when his nose is within ~10 deg of me: foe_threat 170 (was 165)."""
    _trade_jink_thresholds(t, his_aspect=170)


def tj_ata20_aim170(t):
    """trade_jink with both tighter triggers (my ATA > 20, foe_threat 170)."""
    _trade_jink_thresholds(t, my_ata=20, his_aspect=170)


def _fly_gently(node, g_full_ata_deg):
    node["g_burst"] = 0.0
    node["g_full_ata_deg"] = g_full_ata_deg
    node.pop("track_rng_ft", None)
    node.pop("track_ata_deg", None)


def hs_gentle(t):
    """headon_setup flown gently (burst 0, g_full 40, no track window): reds reach the WEZ at ATA 6-10 on
    gentle pure pursuit while our hard-pulling setup arrives at 17-18 - the AoA adds to ATA."""
    _fly_gently(one_named(t, "headon_setup"), 40)


def gt_gentle(t):
    """gun_track like phangman's precision shot: burst 0, g_full 22, track window 2,200 ft / 15 deg."""
    n = one_named(t, "gun_track")
    n.update(g_burst=0.0, g_full_ata_deg=22, track_rng_ft=2200, track_ata_deg=15)


def gd_no_headon120(t):
    """No guns-defense jink when HCA > 120: in offset head-ons break_jink fires at 3,900-3,500 ft and is
    exactly where our ATA diverges from his (10 -> 17 while his holds 8-10). gd_no_headon's 150 missed them."""
    seq = _guns_defense_seq(t)
    seq.insert(len(seq) - 1, inv("is_head_on", hca_deg=120))


def ho_track_lag(t):
    """Head-on tracking like the reds' break: lag pursuit inside the WEZ when HCA > 120 - they hold ATA 5-10
    through the pass (pushing negative G) while our pure gun_track drifts to 17-23."""
    insert_above(t, "gun_track", {"sequence": [
        cond("in_gun_envelope", range_ft=3000, ata_deg=30), cond("is_head_on", hca_deg=120),
        act(pursuit="lag", lag_dist_ft=1000, g_burst=0.8, g_full_ata_deg=20, track_rng_ft=3000,
            track_ata_deg=30, name="ho_track_lag")]}, guard="ho_track_lag")


def _hs_or_threat(t, hca_floor):
    seq = _headon_setup_seq(t)
    idx = [i for i, n in enumerate(seq) if n.get("condition", {}).get("name") == "is_head_on"]
    if len(idx) != 1:
        raise SystemExit("hs_or_threat needs exactly one is_head_on gate in headon_setup")
    hca = seq[idx[0]]["condition"].get("hca_deg", 150)
    seq[idx[0]] = {"selector": [cond("is_head_on", hca_deg=hca), {"sequence": [
        cond("is_head_on", hca_deg=hca_floor), cond("foe_threat", aspect_deg=120),
        inv("nose_far", ata_deg=60)]}]}


def hs_or_threat90(t):
    """headon_setup gate = current is_head_on OR (HCA > 90, foe_threat 120, my ATA < 60). hs_threat won the
    phangman/prime neutral cells but fired in every crossing geometry and broke adaptive perch cells."""
    _hs_or_threat(t, 90)


def hs_or_threat60(t):
    """As hs_or_threat90 with an HCA floor of 60."""
    _hs_or_threat(t, 60)


def cz_track(t):
    """Use the unused `in_control_zone` vocabulary: when we hold the BEM control zone (1,500-3,000 ft, low
    aspect, axes aligned) track him with the gun window open instead of falling through to close_hold."""
    insert_above(t, "close_hold", {"sequence": [
        cond("in_control_zone", range_lo_ft=1500, range_hi_ft=3000, aspect_deg=45, hca_deg=45),
        act(pursuit="pure", g_burst=0.7, g_full_ata_deg=20, track_rng_ft=3000, track_ata_deg=30,
            name="cz_track")]}, guard="cz_track")


def flow_split(t):
    """Flow discrimination at the merge (apex_v1 tried this on the BROKEN engine and reverted): two-circle =
    rate fight, pull hard in lead; one-circle = radius fight, pure. Placed above close_hold so it is not
    shadowed by the range regulator."""
    insert_above(t, "close_hold", {"selector": [
        {"sequence": [cond("two_circle"), cond("merged", range_ft=6000),
                      act(pursuit="lead", lead_time_s=1.0, g_burst=0.9, g_full_ata_deg=20,
                          track_rng_ft=3000, track_ata_deg=30, name="two_circle_rate")]},
        {"sequence": [cond("one_circle"), cond("merged", range_ft=6000),
                      act(pursuit="pure", g_burst=0.9, g_full_ata_deg=20, track_rng_ft=3000,
                          track_ata_deg=30, name="one_circle_radius")]}]}, guard="two_circle_rate")


def _flow_nose(t, ata):
    branch = t["selector"][top_index(t, "two_circle_rate")]
    for seq in branch["selector"]:
        seq["sequence"].insert(len(seq["sequence"]) - 1, inv("nose_far", ata_deg=ata))


def flow_nose60(t):
    """Flow branches only when the nose is within 60 deg. Real-battery replays (2026-09-16) show
    two_circle_rate running 23-33% of the LOST matches at ATA 84-114 - its only gate was range < 6,000 ft,
    so it captured circling fights the same way the hca120 headon_setup gate did."""
    _flow_nose(t, 60)


def flow_nose75(t):
    """As flow_nose60 with a 75 deg nose gate."""
    _flow_nose(t, 75)


def flow_nose90(t):
    """As flow_nose60 with a 90 deg nose gate (ApexV5's last real loss circled at ATA 96)."""
    _flow_nose(t, 90)


def _pd_break(t, **action):
    """Committed defensive break for the perch_defense opening. Real prime pd replays (2026-09-16): we mix
    a yo-yo climb with a nose-low jink, bleed 350 -> 250 KCAS, reach only HCA ~87, and his ATA stays
    inside 22 deg all the way in. Gate: he is behind and on us (is_defensive 150), inside 7,000 ft, and
    our nose is more than 45 deg off (so gun_track still owns any shot we have)."""
    insert_above(t, "gun_track", {"sequence": [
        cond("is_defensive", aspect_deg=150), cond("merged", range_ft=7000),
        cond("nose_far", ata_deg=45),
        act(name="pd_break", **action)]}, guard="pd_break")


def pd_break_pure(t):
    """Max-G break INTO the attacker: pure pursuit, burst 1.0, g_full 20."""
    _pd_break(t, pursuit="pure", g_burst=1.0, g_full_ata_deg=20)


def pd_break_low(t):
    """Nose-low max-G break (gravity keeps the speed up): pure, burst 1.0, aim 1,500 ft low."""
    _pd_break(t, pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=-1500)


def pd_break_high(t):
    """Nose-high max-G break (out-of-plane, trades speed for angle): pure, burst 1.0, aim 1,500 ft high."""
    _pd_break(t, pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=1500)


def pd_break_lead(t):
    """Max-G lead break (cuts across his flight path): lead 1.0 s, burst 1.0."""
    _pd_break(t, pursuit="lead", lead_time_s=1.0, g_burst=1.0, g_full_ata_deg=20)


def snap_deny(t):
    """Deny the snap shot: inside 2,500 ft with his nose on us (foe_threat 170) while our own nose is more
    than 20 deg off - we cannot win that trade, so break out of his cone instead of holding it. All phangman
    losses take their damage from as_gun_snap / cs_precision_shot while we sit at ATA 80-130."""
    insert_above(t, "gun_track", {"commit": {
        "name": "snap_deny_hold", "duration_s": 1.5, "cooldown_s": 1.5, "child": {"sequence": [
            cond("merged", range_ft=2500), cond("foe_threat", aspect_deg=170),
            cond("nose_far", ata_deg=20),
            act(pursuit="lag", lag_dist_ft=1200, g_burst=1.0, aim_above_ft=-1500,
                name="snap_deny")]}}}, guard="snap_deny")


def _ho_gun(t, name, **action):
    insert_above(t, "gun_track", {"sequence": [
        cond("in_gun_envelope", range_ft=3000, ata_deg=30), cond("is_head_on", hca_deg=120),
        act(name=name, **action)]}, guard=name)


def ho_gun_steady(t):
    """Head-on-only tracking above gun_track with a narrow track window (10 deg) so the LOS-rate pull does
    not overshoot at WEZ entry; gun_track itself is left alone (global gun tweaks all lost)."""
    _ho_gun(t, "ho_gun_steady", pursuit="pure", g_burst=0.5, g_full_ata_deg=25, track_rng_ft=3000,
            track_ata_deg=10)


def ho_gun_lead(t):
    """Head-on-only tracking above gun_track with a short lead (0.5 s) to stay ahead of the LOS rotation."""
    _ho_gun(t, "ho_gun_lead", pursuit="lead", lead_time_s=0.5, g_burst=0.5, g_full_ata_deg=25,
            track_rng_ft=3000, track_ata_deg=30)


def ho_gun_stable(t):
    """Head-on tracking above gun_track in L2 `mode: stable` (wings-level nose-on pointing, no G regulation
    path) - the mode both real reds use for their head-on kills (phangman cs_precision_shot ATA 1-11,
    prime headon_deathmatch). Our head-on aim drifts 5 -> 48 deg over the last 5,000 ft while theirs holds."""
    _ho_gun(t, "ho_gun_stable", pursuit="pure", mode="stable", track_rng_ft=3000, track_ata_deg=30)


def ho_gun_stable45(t):
    """As ho_gun_stable with a 45 deg entry cone (doorstep_pull took the pass at ATA 32)."""
    insert_above(t, "gun_track", {"sequence": [
        cond("in_gun_envelope", range_ft=3000, ata_deg=45), cond("is_head_on", hca_deg=120),
        act(name="ho_gun_stable", pursuit="pure", mode="stable", track_rng_ft=3000, track_ata_deg=30)]},
        guard="ho_gun_stable")


def ho_stable_top(t):
    """Whole head-on approach (8,000 ft in, closing > 200 fps, HCA > 150) flown in `mode: stable` above
    gun_track, as examples/textbook_headon.yaml does."""
    insert_above(t, "gun_track", {"sequence": [
        cond("is_head_on", hca_deg=150), cond("merged", range_ft=8000), cond("closing", min_fps=200),
        act(name="ho_stable", pursuit="pure", mode="stable", track_rng_ft=3000, track_ata_deg=30)]},
        guard="ho_stable")


def _ho_stable(t, hca_deg=150, range_ft=8000, min_fps=200, threat_deg=None, nose_deg=None, outside_ft=None,
               pursuit="pure", lead_time_s=None):
    gate = [cond("is_head_on", hca_deg=hca_deg), cond("merged", range_ft=range_ft),
            cond("closing", min_fps=min_fps)]
    if outside_ft:
        gate.append(inv("merged", range_ft=outside_ft))
    if threat_deg:
        gate.append(cond("foe_threat", aspect_deg=threat_deg))
    if nose_deg:
        gate.append(inv("nose_far", ata_deg=nose_deg))
    action = dict(name="ho_stable", pursuit=pursuit, mode="stable", track_rng_ft=3000, track_ata_deg=30)
    if lead_time_s is not None:
        action["lead_time_s"] = lead_time_s
    insert_above(t, "gun_track", {"sequence": gate + [act(**action)]}, guard="ho_stable")


def ho_stable_t170_lead03(t):
    """ho_stable_t170 flown as LEAD pursuit with a 0.3 s lead (still mode stable). hosa sweep (v3.3.0, 17
    marginal cells): 16 W vs 15 for pure - wins the phangman headon s16866510 ATA-1 coin flip (+4.1).
    g_burst / track window made no difference in stable mode."""
    _ho_stable(t, hca_deg=165, min_fps=600, threat_deg=170, nose_deg=30, pursuit="lead", lead_time_s=0.3)


def _hold_ho_stable(t, duration_s, cooldown_s):
    i = top_index(t, "ho_stable")
    t["selector"][i] = {"commit": {"name": "ho_stable_hold", "duration_s": duration_s,
                                   "cooldown_s": cooldown_s, "child": t["selector"][i]}}


def hos_hold15(t):
    """Latch ho_stable 1.5 s once it engages: in real adaptive headon s284030679 the second pass fell out of
    it when HCA slipped 171 -> 164 inside 4,500 ft and gun_track aimed 9-10 deg vs his 4-6."""
    _hold_ho_stable(t, 1.5, 0.0)


def hos_hold25(t):
    """Latch ho_stable 2.5 s once it engages."""
    _hold_ho_stable(t, 2.5, 0.0)


def hos_hold35(t):
    """Latch ho_stable 3.5 s once it engages."""
    _hold_ho_stable(t, 3.5, 0.0)


def hos_hold30(t):
    """Latch ho_stable 3.0 s once it engages."""
    _hold_ho_stable(t, 3.0, 0.0)


def hos_hold40(t):
    """Latch ho_stable 4.0 s once it engages."""
    _hold_ho_stable(t, 4.0, 0.0)


def hos_hold35cd5(t):
    """Latch ho_stable 3.5 s, then 5 s before it can engage again."""
    _hold_ho_stable(t, 3.5, 5.0)


def hos_hold50(t):
    """Latch ho_stable 5.0 s once it engages."""
    _hold_ho_stable(t, 5.0, 0.0)


def ho_stable_c600(t):
    """ho_stable_top only on fast closure (> 600 fps): v3.3.0 head-on losses enter the WEZ at ATA 12-18 vs
    their 1-3 on the FIRST pass (~1,300 fps); the 200 fps gate also caught neutral / pd re-merges (-7 cells)."""
    _ho_stable(t, min_fps=600)


def ho_stable_c900(t):
    """As ho_stable_c600 with a 900 fps closure floor."""
    _ho_stable(t, min_fps=900)


def ho_stable_h165c600(t):
    """As ho_stable_c600 with HCA > 165 (near-exact head-on only)."""
    _ho_stable(t, hca_deg=165, min_fps=600)


def ho_stable_h165c600t(t):
    """As ho_stable_h165c600 plus his nose on us (foe_threat 165) and ours within 30 deg."""
    _ho_stable(t, hca_deg=165, min_fps=600, threat_deg=165, nose_deg=30)


def ho_stable_h165c900t(t):
    """HCA > 165, closure > 900 fps, his nose on us (165) and ours within 30 deg."""
    _ho_stable(t, hca_deg=165, min_fps=900, threat_deg=165, nose_deg=30)


def ho_stable_c900t(t):
    """HCA > 150, closure > 900 fps, his nose on us (165) and ours within 30 deg."""
    _ho_stable(t, min_fps=900, threat_deg=165, nose_deg=30)


def ho_stable_h165c600t_out(t):
    """ho_stable_h165c600t for the approach only (3,000-8,000 ft); gun_track owns the WEZ. Inside the WEZ the
    stable branch turned phangman headon s16866510 into an ATA-1-vs-ATA-1 coin flip (-5.2)."""
    _ho_stable(t, hca_deg=165, min_fps=600, threat_deg=165, nose_deg=30, outside_ft=3000)


def ho_stable_c900_out(t):
    """ho_stable_c900 for the approach only (3,000-8,000 ft)."""
    _ho_stable(t, min_fps=900, outside_ft=3000)


def ho_stable_h165c600t_o2k(t):
    """ho_stable_h165c600t outside 2,000 ft only."""
    _ho_stable(t, hca_deg=165, min_fps=600, threat_deg=165, nose_deg=30, outside_ft=2000)


def ho_stable_t170(t):
    """ho_stable_h165c600t with his nose tighter on us (foe_threat 170). hosg sweep (v3.3.0, 17 marginal
    cells): 15 W vs 13 for foe_threat 165 - also wins extender pd s1638452800 and phangman v3a s2543126421."""
    _ho_stable(t, hca_deg=165, min_fps=600, threat_deg=170, nose_deg=30)


def _pd_break_hi(t, head_on_hca=None, extra=()):
    gate = [cond("is_defensive", aspect_deg=120), cond("merged", range_ft=7000), cond("nose_far", ata_deg=30)]
    if head_on_hca:
        gate.append(inv("is_head_on", hca_deg=head_on_hca))
    gate.extend(extra)
    insert_above(t, "pd_lag_break", {"sequence": gate + [
        act(pursuit="lag", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=1500, name="pd_break_hi")]},
        guard="pd_break_hi")


def pd_break_hi(t):
    """Early high lag break above pd_lag_break (defensive 120, 7,000 ft, nose > 30): p33 pd_break #164 on
    v3.3.0 - the only variant winning prime pd s1030833428 against BOTH prime stand-ins."""
    _pd_break_hi(t)


def pd_break_hi_h120(t):
    """pd_break_hi except in head-on geometry (HCA > 120)."""
    _pd_break_hi(t, head_on_hca=120)


def pd_break_hi_h150(t):
    """pd_break_hi except in head-on geometry (HCA > 150)."""
    _pd_break_hi(t, head_on_hca=150)


def pd_break_hi_faster25(t):
    """pd_break_hi only while he is >= 25 kt faster (the perch_defense attacker starts +100 kt). Without a
    gate it lag-broke forever from a phangman parked in cz_hold behind us -> 3 no_contact double losses."""
    _pd_break_hi(t, extra=[cond("foe_faster", min_kt=25)])


def pd_break_hi_faster50(t):
    """pd_break_hi only while he is >= 50 kt faster."""
    _pd_break_hi(t, extra=[cond("foe_faster", min_kt=50)])


def pd_break_hi_closing(t):
    """pd_break_hi only while he closes at > 100 fps."""
    _pd_break_hi(t, extra=[cond("closing", min_fps=100)])


def pd_break_hi_f25c(t):
    """pd_break_hi only while he is >= 25 kt faster AND closing > 100 fps."""
    _pd_break_hi(t, extra=[cond("foe_faster", min_kt=25), cond("closing", min_fps=100)])


def _pd_lag3k(t, extra=()):
    gate = [cond("is_defensive", aspect_deg=140), cond("merged", range_ft=6000), cond("nose_far", ata_deg=45)]
    gate.extend(extra)
    insert_above(t, "pd_lag_break", {"sequence": gate + [
        act(pursuit="lag", lag_dist_ft=3000, aim_above_ft=1500, g_burst=1.0, g_full_ata_deg=20,
            name="pd_lag3k")]}, guard="pd_lag3k")


def pd_lag3k(t):
    """Wide high lag break above pd_lag_break (defensive 140, 6,000 ft, nose > 45; lag 3,000 ft, aim +1,500,
    burst 1.0): pdfine #265 - the only family winning BOTH prime pd cells vs red_prime_like_v3d, the stand-in
    that reproduces the real ApexV8 deaths (9.6 s / 17.7 s). s2553 win is a same-tick kill (HP 5e-13)."""
    _pd_lag3k(t)


def pd_lag3k_f25(t):
    """pd_lag3k only while he is >= 25 kt faster (keeps it off phangman parked in cz_hold)."""
    _pd_lag3k(t, extra=[cond("foe_faster", min_kt=25)])


def ebf08(t):
    """doctrine energy_backoff_floor 0.5 -> 0.8. v3.3.0 neutral screen (14 cells, both stand-in sets):
    14/14 W (base 13/14) and prime v3d neutral s2615256022 -12.8 -> +100."""
    t.setdefault("doctrine", {})["energy_backoff_floor"] = 0.8


def ho_stable_c1100(t):
    """HCA > 150, closure > 1,100 fps (first pass only)."""
    _ho_stable(t, min_fps=1100)


def ho_stable_h165c1100(t):
    """HCA > 165, closure > 1,100 fps (first pass only)."""
    _ho_stable(t, hca_deg=165, min_fps=1100)


def ho_stable_h165c900(t):
    """HCA > 165, closure > 900 fps, no nose gates."""
    _ho_stable(t, hca_deg=165, min_fps=900)


def ho_stable_r6k_c600(t):
    """As ho_stable_c600 but only from 6,000 ft in."""
    _ho_stable(t, range_ft=6000, min_fps=600)


def _deck_guard(t):
    return t["selector"][top_index(t, "recover_hard_deck")]


def deck_floor5k(t):
    """deck_guard triggers at 5,000 ft (was 4,000): long phangman fights die climbing out of the deck."""
    hits = conditions_named(_deck_guard(t), "low_altitude")
    if len(hits) != 1:
        raise SystemExit("deck_floor5k needs exactly one low_altitude gate in deck_guard")
    hits[0]["condition"]["floor_ft"] = 5000


def deck_lead(t):
    """recover_hard_deck climbs in lead pursuit instead of pure (keeps turning with him while climbing)."""
    one_named(t, "recover_hard_deck")["pursuit"] = "lead"


def hi_yoyo_energy(t):
    """High yo-yo above low_yoyo when we hold an energy advantage and are angle-deficient with no closure:
    trade speed for angle upward instead of diving the fight into the deck (phangman bleeds energy)."""
    insert_above(t, "low_yoyo", {"commit": {
        "name": "hi_yoyo_hold", "duration_s": 4.0, "cooldown_s": 3.0, "child": {"sequence": [
            cond("energy_advantage", min_ft=1000), cond("merged", range_ft=8000),
            inv("merged", range_ft=3000), cond("nose_far", ata_deg=50), inv("closing", min_fps=120),
            act(pursuit="lead", lead_time_s=1.3, aim_above_ft=900, g_burst=0.6, g_full_ata_deg=25,
                name="hi_yoyo")]}}}, guard="hi_yoyo")


def _overshoot_range(t, range_ft):
    seq = t["selector"][top_index(t, "lag_reposition")].get("sequence", [])
    hits = [n for n in seq if n.get("condition", {}).get("name") == "overshoot_risk"]
    if len(hits) != 1:
        raise SystemExit("overshoot ops need exactly one overshoot_risk gate on lag_reposition")
    hits[0]["condition"]["range_ft"] = range_ft


def ovs_1500(t):
    """Overshoot guard (lag_reposition) only inside 1,500 ft (was 2,500): vs prime we took guns_lethal hits
    while lagging behind him at 1,500-2,500 ft."""
    _overshoot_range(t, 1500)


def ovs_2000(t):
    """Overshoot guard (lag_reposition) only inside 2,000 ft (was 2,500)."""
    _overshoot_range(t, 2000)


def _hs_closing(t, min_fps):
    seq = _headon_setup_seq(t)
    if any(n.get("condition", {}).get("name") == "closing" for n in seq):
        raise SystemExit("headon_setup already has a closing gate")
    seq.insert(len(seq) - 1, cond("closing", min_fps=min_fps))


def hs_closing(t):
    """headon_setup also requires closure > 300 fps: head-on approaches close at ~1,300 fps, circling fights at
    ~0. The hca120 gate let it capture circles (46-63% of phangman neutral/pd and prime neutral losses at ATA
    84-93), starving lead_pull and the yo-yos. Battery 90: wins phangman neutral s1317434038 (+100), costs 3."""
    _hs_closing(t, 300)


def hs_closing_lowalt(t):
    """Closure gate on headon_setup only ABOVE ~9,000 ft: circling capture is what WINS phangman pd
    s780422984 (circles at 6.9 kft, kill at t=222) and what LOSES phangman neutral s1317434038 (circles at
    12.3 kft). Gate = closure > 200 fps OR below 9,000 ft."""
    seq = _headon_setup_seq(t)
    if any(n.get("condition", {}).get("name") == "closing" for n in seq):
        raise SystemExit("headon_setup already has a closing gate")
    seq.insert(len(seq) - 1, {"selector": [cond("closing", min_fps=200),
                                           cond("low_altitude", floor_ft=9000)]})


def hs_closing150(t):
    """As hs_closing with a 150 fps floor (300 cost 3 cells)."""
    _hs_closing(t, 150)


def hs_closing200(t):
    """As hs_closing with a 200 fps floor."""
    _hs_closing(t, 200)


def hs_nose75(t):
    """headon_setup also requires my ATA < 75 (hs_nose45 was too strict: -9)."""
    seq = _headon_setup_seq(t)
    if any(n.get("inverter", {}).get("condition", {}).get("name") == "nose_far" for n in seq):
        raise SystemExit("headon_setup already has a nose_far inverter gate")
    seq.insert(len(seq) - 1, inv("nose_far", ata_deg=75))


def no_wounded_evade(t):
    """Remove the low-health lag-away branch: after an early hit it owned 47.5% of phangman pd s780422984
    (ATA 129, 261 KCAS) under ovs1500 - a passive branch that never shoots back and bled the match out."""
    del t["selector"][top_index(t, "wounded_evade")]


def we_hp15(t):
    """wounded_evade only below 15 HP (was 30)."""
    seq = t["selector"][top_index(t, "wounded_evade")].get("sequence", [])
    hits = [n for n in seq if n.get("condition", {}).get("name") == "low_health"]
    if len(hits) != 1:
        raise SystemExit("we_hp15 needs exactly one low_health gate on wounded_evade")
    hits[0]["condition"]["hp"] = 15


OPS = {f.__name__: f for f in (headon_pure, hs_hca120, hs_threat, hs_hybrid, hs_nose45, hs_closing, hs_nose75,
                               hs_closing150, hs_closing200, hs_closing_lowalt, snap_deny, cz_track, flow_split,
                               er_kcas300, stall_guard, sg_kcas140, sg_kcas220, sg_kcas250, flow_nose60, flow_nose75,
                               flow_nose90, pd_break_pure, pd_break_low, pd_break_high, pd_break_lead,
                               no_wounded_evade, we_hp15,
                               hs_gentle, gt_gentle,
                               hi_yoyo_energy, ovs_1500, ovs_2000, deck_floor5k, deck_lead,
                               hs_or_threat90, hs_or_threat60, ho_gun_steady, ho_gun_lead, gd_no_headon120, ho_track_lag,
                               ho_gun_stable, ho_gun_stable45, ho_stable_top,
                               ho_stable_c600, ho_stable_c900, ho_stable_h165c600, ho_stable_h165c600t,
                               ho_stable_r6k_c600, ho_stable_h165c900t, ho_stable_c900t,
                               ho_stable_c1100, ho_stable_h165c1100, ho_stable_h165c900,
                               ho_stable_h165c600t_out, ho_stable_c900_out, ho_stable_h165c600t_o2k,
                               ho_stable_t170, pd_break_hi, pd_break_hi_h120, pd_break_hi_h150,
                               ho_stable_t170_lead03, pd_break_hi_faster25, pd_break_hi_faster50,
                               pd_break_hi_closing, pd_break_hi_f25c, ebf08,
                               hos_hold15, hos_hold25, hos_hold35, hos_hold50, hos_hold30, hos_hold40,
                               hos_hold35cd5, pd_lag3k, pd_lag3k_f25,
                               gd_no_headon, gd_range3k,
                               gun_precise, trade_jink_path, tj_ata20, tj_aim170, tj_ata20_aim170,
                               ho_refuse, ho_soft, yoyo_floor8k, er_level, er_unload,
                               lp_threat_closing, lp_energy, trade_jink, extend_chase)}


def _register_pd_lag3k_gates():
    """pd_lag3k gate variants: in prime neutral fights it fired with our ATA 45-91 / HCA 100-168; the pd
    opening starts at ATA 155 / HCA 7-18. nose-far (nN) and not-head-on (hN) versions."""
    ops = {}
    for ata in (90, 100, 120):
        ops[f"pd_lag3k_n{ata}"] = lambda t, a=ata: _pd_lag3k_custom(t, nose=a)
    for hca in (90, 100):
        ops[f"pd_lag3k_h{hca}"] = lambda t, h=hca: _pd_lag3k_custom(t, head_on=h)
    ops["pd_lag3k_n90h120"] = lambda t: _pd_lag3k_custom(t, nose=90, head_on=120)
    # prime-cell screen (lg): n90 wins s2553 but loses s1030 (-3.5); h100 wins s1030 but loses s2553; both keep
    # the prime neutral wins. The OR of the two excludes only the neutral trigger zone (ATA < 90 AND HCA >= 100).
    for ata, hca in ((90, 100), (90, 90), (100, 100), (80, 100), (90, 110)):
        ops[f"pd_lag3k_or{ata}_{hca}"] = lambda t, a=ata, h=hca: _pd_lag3k_custom(t, either=(a, h))
    return ops


def _pd_lag3k_custom(t, nose=45, head_on=None, either=None):
    gate = [cond("is_defensive", aspect_deg=140), cond("merged", range_ft=6000), cond("nose_far", ata_deg=nose)]
    if head_on:
        gate.append(inv("is_head_on", hca_deg=head_on))
    if either:
        ata, hca = either
        gate.append({"selector": [cond("nose_far", ata_deg=ata), inv("is_head_on", hca_deg=hca)]})
    insert_above(t, "pd_lag_break", {"sequence": gate + [
        act(pursuit="lag", lag_dist_ft=3000, aim_above_ft=1500, g_burst=1.0, g_full_ata_deg=20,
            name="pd_lag3k")]}, guard="pd_lag3k")


OPS.update(_register_pd_lag3k_gates())


def _pd_branch(t, asp, rng, aim, lag, burst, wait_s=None, extra=(), name="pd_break6"):
    gate = [cond("is_defensive", aspect_deg=asp), cond("merged", range_ft=rng), cond("nose_far", ata_deg=45)]
    gate.extend(extra)
    node = {"sequence": gate + [act(pursuit="lag", lag_dist_ft=lag, aim_above_ft=aim, g_burst=burst,
                                    g_full_ata_deg=20, name=name)]}
    if wait_s:
        node = {"cooldown": {"name": f"{name}_once", "wait_s": wait_s, "child": node}}
    insert_above(t, "pd_lag_break", node, guard=name)


def _register_pd_break6():
    """Prime pd breaks found vs red_prime_like_v6b (the replica matching all 8 real V8 prime rows):
    pdb3 = pdsafe #3 (defensive 140, 5,000 ft, lag 500, aim +1,500, burst 1.0) wins s1030 vs v6b AND v6a
    (+33) but turns phangman pd s2038186716 into no_contact; pdb10 = #10 (aim -1,500, lag 1,500) wins s1030
    vs v6b only (+20) and keeps every other pd cell. _cdN = cooldown wrapper (fires ~once), _clo = + closing 50."""
    ops = {}
    ops["pdb3"] = lambda t: _pd_branch(t, 140, 5000, 1500, 500, 1.0)
    ops["pdb10"] = lambda t: _pd_branch(t, 140, 5000, -1500, 1500, 1.0)
    for w in (20, 60, 300):
        ops[f"pdb3_cd{w}"] = lambda t, w=w: _pd_branch(t, 140, 5000, 1500, 500, 1.0, wait_s=w)
    ops["pdb3_clo"] = lambda t: _pd_branch(t, 140, 5000, 1500, 500, 1.0, extra=[cond("closing", min_fps=50)])
    ops["pdb3_pdb10"] = lambda t: (_pd_branch(t, 140, 5000, 1500, 500, 1.0, wait_s=300),
                                   _pd_branch(t, 140, 5000, -1500, 1500, 1.0, name="pd_break6b"))
    return ops


OPS.update(_register_pd_break6())


def apply_param(tree, spec):
    lhs, _, raw = spec.partition("=")
    value = yaml.safe_load(raw)
    if lhs == "agent_name":
        tree["agent_name"] = value
        return
    node, _, param = lhs.rpartition(".")
    if not node or not param:
        raise SystemExit(f"bad override {spec!r} - expected node.param=value")
    if node == "doctrine":
        tree.setdefault("doctrine", {})[param] = value
    else:
        one_named(tree, node)[param] = value


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("base", nargs="?")
    ap.add_argument("out", nargs="?")
    ap.add_argument("steps", nargs="*", help="op names and/or node.param=value, in order")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()
    if args.list:
        for name, f in OPS.items():
            print(f"  {name:<20}{(f.__doc__ or '').strip()}")
        return 0
    if not args.base or not args.out:
        ap.error("base and out are required")
    if os.path.abspath(args.base) == os.path.abspath(args.out):
        raise SystemExit("refusing to overwrite the base tree")

    with open(args.base, encoding="utf-8") as f:
        tree = yaml.safe_load(f)
    for step in args.steps:
        if "=" in step:
            apply_param(tree, step)
        elif step in OPS:
            OPS[step](tree)
        else:
            raise SystemExit(f"unknown op {step!r} (see --list)")

    with open(args.out, "w", encoding="utf-8") as f:
        f.write(SCHEMA_LINE)
        f.write(f"# COMPOSED by lab/compose.py from {os.path.basename(args.base)}: "
                f"{' '.join(args.steps) or '(no steps)'}\n")
        yaml.safe_dump(tree, f, sort_keys=False, allow_unicode=True, width=100)

    from aircombat.engine.factory import load_policy
    try:
        load_policy(os.path.abspath(args.out))
    except Exception as exc:
        print(f"{args.out}: INVALID - {type(exc).__name__}: {exc}")
        return 1
    print(f"{args.out}: valid ({' '.join(args.steps) or 'no steps'})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
