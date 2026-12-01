"""Neutral deck-guard exploit probes (lab/FINALS_PLAN.md 11-19, root cause R2).
  python lab/r2_tools/mk_dk.py [name ...]   -> my_agents/_sweep/finals/dk/<name>.yaml (validated with load_policy)

Real c57 scrims (Secret_JUJU 2nd scrim 0-4): the foe stays at ~2,300 ft / 300 kt, below our deck_guard (2,500 ft,
2.5 s lookahead). press_always (pure, aim 0) dives at it (pitch -40..-74), the guard fires, the recovery aims 4,000
ft above the foe -> +57 deg zoom with the foe behind -> press_always loops over the top at 200-250 kt and the foe
shoots up at 15-20 deg (20 deg tier). Probes in neutral_mode only:
  dk_a15  recover_* aim_above_ft 4,000 -> 1,500 (smaller zoom)
  dk_alt  recover_* aim_alt_ft 4,500 instead of aim_above (level-off at a fixed safe height; the deck is absolute)
  dk_lp   shallow approach to a low foe: before press_always, foe_below 800 AND low_altitude 4,500 / 4 s ->
          pure aim_above_ft +1,500 (do not dive into the guard)
  dk_lpalt  dk_lp + dk_alt
  dk_s15  recover_deck_stab only (foe >= 1,000 ft below) aim_above_ft 4,000 -> 1,500; deck_guard / fast_deck_guard keep 4,000
  dk_n15  all recover_*: aim_above_ft 1,500 while NOT nose_far 60 (foe ahead), else 4,000 (foe off the nose: steep pull)
  dk_c15  dk_n15 latched: twin commit per recover_* (+ NOT nose_far 60, aim 1,500, name *_lo) before the original
  dk_t15  twin commit gated by NOT low_altitude(1,000 ft, 6 s) = at least 6 s from the deck at the current sink rate
11-20 R2b low-band sanctuary (real Secret_JUJU scrim vs c58 0-3-1X; a8_lowturn archetypes): the foe turns LEVEL at
2,100-2,500 ft, under our 2,500 ft / 2.5 s guard floor; press dives, guard climbs, ~45 % of the low fight in recover_*.
On top of dk_t15 (= c58 neutral):
  lf15   deck_stab* / deck_guard* low_altitude 2,500 ft / 2.5 s -> 1,500 ft / 5 s (fires earlier than c57 for any
         sink > 400 fps, later only in shallow / level flight)
  lf18   same, 1,800 ft / 4.5 s (break-even sink 350 fps)
  lvl30  before press_always: foe >= 300 ft below AND us below 3,500 ft -> pure pursuit, aim_alt_ft 3,000 (level turn
         500 ft over our own guard floor instead of diving at the low foe)"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from mk_ap import C, ins_before, subtree

SRC = "my_agents/_sweep/finals/c57_nostab.yaml"  # c57 base, pinned 11-20 (SUBMIT_finals.yaml = c59_lowguard since 11-20)
OUT = "my_agents/_sweep/finals/dk"
REC = ("recover_hard_deck", "recover_deck_stab", "recover_fast_dive")


def actions(x):
    if isinstance(x, dict):
        if "action" in x and isinstance(x["action"], dict):
            yield x["action"]
        for v in x.values():
            yield from actions(v)
    elif isinstance(x, list):
        for v in x:
            yield from actions(v)


def rec_edit(where, names=REC, **kw):
    def f(t):
        n = 0
        for a in actions(subtree(t, where)):
            if a.get("name") in names:
                if "aim_alt_ft" in kw:
                    a.pop("aim_above_ft", None)
                a.update(kw)
                n += 1
        assert n >= len(names), n
    return f


def nose_split(where, aim=1500, gate=None, suffix=""):
    """each recover_* commit: aim `aim` ft above the foe while NOT `gate` (default nose_far 60 = foe ahead), else the
    original. The commit re-ticks its child, so the choice is re-made every tick (no latch)."""
    gate = gate or C("nose_far", ata_deg=60)

    def f(t):
        n = 0
        for node in subtree(t, where):
            seq = node.get("commit", {}).get("child", {}).get("sequence")
            if not seq or seq[-1].get("action", {}).get("name") not in REC:
                continue
            orig = seq[-1]["action"]
            lo = dict(orig, aim_above_ft=aim, name=orig["name"] + suffix)
            seq[-1] = {"selector": [{"sequence": [{"inverter": copy.deepcopy(gate)}, {"action": lo}]},
                                    {"action": orig}]}
            n += 1
        assert n == len(REC), n
    return f


def nose_commit(where, aim=1500, gate=None):
    """before each recover_* commit, a twin commit (same gates + NOT `gate`, default nose_far 60) aiming `aim` ft above
    the foe. A commit whose child fails HOLDS its command until duration_s ends, so the low aim stays latched while the
    geometry changes mid-pull (dk_n15's inner selector switched back to 4,000)."""
    gate = gate or C("nose_far", ata_deg=60)

    def f(t):
        lst = subtree(t, where)
        idx = [i for i, n in enumerate(lst)
               if n.get("commit", {}).get("child", {}).get("sequence", [{}])[-1].get("action", {}).get("name") in REC]
        assert len(idx) == len(REC), idx
        for i in reversed(idx):
            tw = copy.deepcopy(lst[i])
            c = tw["commit"]
            c["name"] += "_ahead"
            seq = c["child"]["sequence"]
            a = seq[-1]["action"]
            a.update(aim_above_ft=aim, name=a["name"] + "_lo")
            seq.insert(len(seq) - 1, {"inverter": copy.deepcopy(gate)})
            lst.insert(i, tw)
    return f


def low_press(aim=1500):
    a = dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=aim, name="low_press")
    return {"sequence": [C("foe_below", min_ft=800), C("low_altitude", floor_ft=4500, lookahead_s=4.0), {"action": a}]}


def floor_edit(where, floor, look, commits=("deck_stab_ahead", "deck_stab", "deck_guard_ahead", "deck_guard")):
    """guard trigger low_altitude(2,500, 2.5) -> (floor, look) in the named commits (the dk_t15 6 s gate is untouched)."""
    def f(t):
        n = 0
        for node in subtree(t, where):
            c = node.get("commit", {})
            if c.get("name") not in commits:
                continue
            for x in c["child"]["sequence"]:
                cd = x.get("condition", {})
                if cd.get("name") == "low_altitude" and cd.get("floor_ft") == 2500:
                    cd.update(floor_ft=floor, lookahead_s=look)
                    n += 1
        assert n == len(commits), n
    return f


def emergency_pull(where, alt=30000, g=None):
    """dk_t15's original recover_* commits (reached only < 6 s from the deck): aim_above_ft 4,000 -> aim_alt_ft `alt`.
    The aim point keeps the foe's horizontal position; an aim point ~85 deg above the horizon makes the pull nearly
    wings-level whatever the foe's bearing (4,000 ft over an abeam foe 2,500 ft away = 58 deg bank, half the G lost)."""
    def f(t):
        n = 0
        for a in actions(subtree(t, where)):
            if a.get("name") in REC:
                a.pop("aim_above_ft", None)
                a["aim_alt_ft"] = alt
                if g is not None:
                    a["g_burst"] = g
                n += 1
        assert n == len(REC), n
    return f


def level_press(alt=3000, below=300, band=3500):
    a = dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_alt_ft=alt, name="press_level")
    return {"sequence": [C("foe_below", min_ft=below), C("low_altitude", floor_ft=band), {"action": a}]}


def rate_fight(band=3500, rng=4000, level=False, **act):
    """low two-circle (rate) fight with no shot: two_circle, range < rng, our ATA > 45, below `band` ft.
    level=True: also not foe_diving (aim below a diving low foe steepens our own dive -> deck)."""
    a = dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, name="lufbery")
    a.update(act)
    seq = [C("two_circle"), C("merged", range_ft=rng), C("nose_far", ata_deg=45), C("low_altitude", floor_ft=band)]
    if level:
        seq.append({"inverter": C("foe_diving")})
    return {"sequence": seq + [{"action": a}]}


def both(*fs):
    def f(t):
        for g in fs:
            g(t)
    return f


def ins_last(where, node):
    """insert before the final default action of the subtree (press_always)."""
    def f(t):
        lst = subtree(t, where)
        assert lst[-1].get("action", {}).get("name") == "press_always"
        lst.insert(len(lst) - 1, copy.deepcopy(node))
    return f


VARIANTS = {
    "dk_a15": rec_edit("neutral_mode", aim_above_ft=1500),
    "dk_alt": rec_edit("neutral_mode", aim_alt_ft=4500),
    # 11-20: dk_a15 hit the deck in a mirror dive (deck_guard, foe level and behind: aim 1,500 ft above = sideways
    # lift vector, -46 -> -19 deg in 5 s); c57's 4,000 ft aim pulls out. Only the foe-below recovery is the exploit.
    "dk_s15": rec_edit("neutral_mode", names=("recover_deck_stab",), aim_above_ft=1500),
    # dk_s15 probe: deck2500 still 8 L -> the exploit fix is in recover_hard_deck too. Split by nose position instead.
    "dk_n15": nose_split("neutral_mode"),
    # dk_n15 probe: deck2500 6 L / 2 W (dk_a15 8 W): the nose passes the low foe mid-pull -> back to 4,000. Latch it.
    "dk_c15": nose_commit("neutral_mode"),
    # dk_c15 trace vs deck2500 = c57 loss: exploit guard entries have ATA 37-123 too. Separator = time to the deck at
    # entry: crashes 5.4-5.5 s (dk_a15 gate, real maechuri), exploit entries 6.3-12.6 s. Low aim only >= 6 s out.
    "dk_t15": nose_commit("neutral_mode", gate=C("low_altitude", floor_ft=1000, lookahead_s=6.0)),
    "lf15": both(nose_commit("neutral_mode", gate=C("low_altitude", floor_ft=1000, lookahead_s=6.0)),
                 floor_edit("neutral_mode", 1500, 5.0)),
    "lf18": both(nose_commit("neutral_mode", gate=C("low_altitude", floor_ft=1000, lookahead_s=6.0)),
                 floor_edit("neutral_mode", 1800, 4.5)),
    "lvl30": both(nose_commit("neutral_mode", gate=C("low_altitude", floor_ft=1000, lookahead_s=6.0)),
                  ins_last("neutral_mode", level_press())),
    "pu30": both(nose_commit("neutral_mode", gate=C("low_altitude", floor_ft=1000, lookahead_s=6.0)),
                 emergency_pull("neutral_mode")),
    # lf15 probe deck L (deckhug_3000 s4031254522): post-merge press dive steepens (-44 deg, 340 fps < 400 break-even),
    # guard fires 500 ft lower than dk_t15, recover_hard_deck with the foe abeam (ATA 97) pulls ~10 deg/s -> deck
    # (dk_t15 itself bottoms at 1,177 ft). lf15p = lf15 + pu30's emergency wings-level pull.
    "lf15p": both(nose_commit("neutral_mode", gate=C("low_altitude", floor_ft=1000, lookahead_s=6.0)),
                  floor_edit("neutral_mode", 1500, 5.0), emergency_pull("neutral_mode")),
    # lf15p trace: same pitch-up rate (-54 -> -9 in 4 s), bottom 1,077 ft: the pull is G-limited (g_burst 0.8), not
    # bank-limited. lf15q = lf15p with g_burst 1.0 (full instantaneous envelope) in the < 6 s emergency commits only.
    "lf15q": both(nose_commit("neutral_mode", gate=C("low_altitude", floor_ft=1000, lookahead_s=6.0)),
                  floor_edit("neutral_mode", 1500, 5.0), emergency_pull("neutral_mode", g=1.0)),
    # c58 GATE (a) FAIL 11-20 14:35: 38 deck L vs 7, 28 = seed 3707437927 blue vs mx10 at 47.7 s: the guard fires at
    # ~3,330 ft in a STEEPENING dive (-33 -> -50 deg) ~6.0 s from the deck -> the latched 1,500 ft twin holds 3 s ->
    # the 4,000 ft pull comes at ~2,000 ft (c57 pulls from entry, bottom 1,318 ft). The latch was only needed for
    # dk_n15's nose gate; the time gate is monotone in a dive. dk_t15s = dk_n15 structure with the dk_t15 time gate:
    # re-ticked every tick, so the 1,500 aim ends as soon as the deck is < 6 s away.
    "dk_t15s": nose_split("neutral_mode", gate=C("low_altitude", floor_ft=1000, lookahead_s=6.0), suffix="_lo"),
    "lf15s": both(nose_split("neutral_mode", gate=C("low_altitude", floor_ft=1000, lookahead_s=6.0), suffix="_lo"),
                  floor_edit("neutral_mode", 1500, 5.0, commits=("deck_stab", "deck_guard"))),
    # lf15s trace vs mx_22 s3707437927: gun_track dives -38 -> -68 deg at a climbing foe from 4,000 ft, guard at
    # ~3,400 ft, then the foe passes BEHIND (ATA 100-171): aim 4,000 ft above a foe behind = aim point behind-above,
    # nose stays -52..-60 -> deck 142 s. The near-vertical emergency aim (pu30) is bearing-independent. *p = + pu30.
    # 11-20 17:30 low Lufbery probe (lf15s vs lowturn_2300: 200 s two-circle at ~2,800 ft range, both 280 kt in
    # energy_backoff + AB_accel, ATA 65-74 / 75-85, no kill). Which action wins angles in the low rate fight?
    "lfb_lo": both(nose_split("neutral_mode", gate=C("low_altitude", floor_ft=1000, lookahead_s=6.0), suffix="_lo"),
                  floor_edit("neutral_mode", 1500, 5.0, commits=("deck_stab", "deck_guard")),
                  ins_last("neutral_mode", rate_fight(aim_above_ft=-500))),
    "lfb_hi": both(nose_split("neutral_mode", gate=C("low_altitude", floor_ft=1000, lookahead_s=6.0), suffix="_lo"),
                  floor_edit("neutral_mode", 1500, 5.0, commits=("deck_stab", "deck_guard")),
                  ins_last("neutral_mode", rate_fight(aim_above_ft=500))),
    "lfb_g0": both(nose_split("neutral_mode", gate=C("low_altitude", floor_ft=1000, lookahead_s=6.0), suffix="_lo"),
                  floor_edit("neutral_mode", 1500, 5.0, commits=("deck_stab", "deck_guard")),
                  ins_last("neutral_mode", rate_fight(aim_above_ft=0, g_burst=0.0))),
    "lfb_lag": both(nose_split("neutral_mode", gate=C("low_altitude", floor_ft=1000, lookahead_s=6.0), suffix="_lo"),
                  floor_edit("neutral_mode", 1500, 5.0, commits=("deck_stab", "deck_guard")),
                  ins_last("neutral_mode", rate_fight(pursuit="lag", aim_above_ft=0))),
    "lfb_lead": both(nose_split("neutral_mode", gate=C("low_altitude", floor_ft=1000, lookahead_s=6.0), suffix="_lo"),
                  floor_edit("neutral_mode", 1500, 5.0, commits=("deck_stab", "deck_guard")),
                  ins_last("neutral_mode", rate_fight(pursuit="lead", lead_time_s=1.5, aim_above_ft=0))),
    # 11-20 18:50 trio probe (n 12, base lf15s 1.750): lfb_lo 2.250 (+2/-0), lfb_lead 2.000 (0 L), lfb_hi 1.750,
    # lfb_lag 1.250, lfb_g0 0.750. lfb_lolead = lead 1.5 s + aim -500 (both levers), built before any of its games.
    "lfb_lolead": both(nose_split("neutral_mode", gate=C("low_altitude", floor_ft=1000, lookahead_s=6.0), suffix="_lo"),
                  floor_edit("neutral_mode", 1500, 5.0, commits=("deck_stab", "deck_guard")),
                  ins_last("neutral_mode", rate_fight(pursuit="lead", lead_time_s=1.5, aim_above_ft=-500))),
    # 11-20 20:05 lfb_lo dev deck L (mx_45 s4031254522 blue, 65 s): lufbery fired at -28 deg pitch with the foe 400 ft
    # below and diving (recover_hard_deck), aim 500 ft under it -> -56 deg at 3,000 ft, guard too late. The Lufbery
    # is a LEVEL fight: lfb_lod = lfb_lo + not foe_diving. Designed from that dev cell (dev is not clean for it).
    "lfb_lod": both(nose_split("neutral_mode", gate=C("low_altitude", floor_ft=1000, lookahead_s=6.0), suffix="_lo"),
                  floor_edit("neutral_mode", 1500, 5.0, commits=("deck_stab", "deck_guard")),
                  ins_last("neutral_mode", rate_fight(aim_above_ft=-500, level=True))),
    "dk_t15sp": both(nose_split("neutral_mode", gate=C("low_altitude", floor_ft=1000, lookahead_s=6.0), suffix="_lo"), emergency_pull("neutral_mode")),
    "lf15sp": both(nose_split("neutral_mode", gate=C("low_altitude", floor_ft=1000, lookahead_s=6.0), suffix="_lo"),
                   floor_edit("neutral_mode", 1500, 5.0, commits=("deck_stab", "deck_guard")),
                   emergency_pull("neutral_mode")),
    "dk_lp": ins_last("neutral_mode", low_press()),
    "dk_lpalt": both(ins_last("neutral_mode", low_press()), rec_edit("neutral_mode", aim_alt_ft=4500)),
}


def build(name):
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    VARIANTS[name](t)
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: c57_nostab + neutral deck-guard probe (lab/r2_tools/mk_dk.py)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n in sys.argv[1:] or list(VARIANTS):
        build(n)
