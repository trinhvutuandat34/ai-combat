"""Adaptive-opponent aim recipe on c57 (user "test the adaptive opponent's aim settings on c57 now", 11-19).
  python lab/r2_tools/mk_ad.py [name ...]   -> my_agents/_sweep/finals/ad/<name>.yaml (validated with load_policy)

lab/reds/red_adaptive_like_v4.yaml (tick-level refit of the real training-centre adaptive, 8/8 outcomes) holds
0.9-2.9 deg in head-on gun windows with: in_gun_envelope 3,500 ft / 12 deg + is_head_on 155 -> pure, g_burst 0,
aim_above_ft 750 (no g_full_ata_deg / mode / track keys = doctrine defaults). Commanded G is proportional to the
angle to the AIM POINT (docs/REFERENCE.md), so +750 ft inflates the error against the vertical LOS lag that sets
c57's ~4 deg plateau (FINALS_PLAN 11-18). One node inserted before gun_track in the butterfly subtree only."""
import os
import sys

import yaml

from mk_ap import C, ins_before_gun

SRC = "my_agents/_sweep/finals/c57_nostab.yaml"  # c57 base, pinned 11-20 (SUBMIT_finals.yaml = c59_lowguard since 11-20)
OUT = "my_agents/_sweep/finals/ad"


def ad_gun(rng=3500, ata=12, hca=155, **act):
    a = dict(pursuit="pure", g_burst=0.0, aim_above_ft=750, name="ad_gun")
    a.update(act)
    return {"sequence": [C("in_gun_envelope", range_ft=rng, ata_deg=ata), C("is_head_on", hca_deg=hca),
                         {"action": a}]}


VARIANTS = {
    "ad_x": ins_before_gun("bfly_mode", ad_gun()),                               # stand-in recipe exactly
    "ad_gb1": ins_before_gun("bfly_mode", ad_gun(g_burst=1.0)),                  # + our energy setting
    "ad_a5": ins_before_gun("bfly_mode", ad_gun(aim_above_ft=500)),
    "ad_a10": ins_before_gun("bfly_mode", ad_gun(aim_above_ft=1000)),
    "ad_3k": ins_before_gun("bfly_mode", ad_gun(rng=3000)),                      # only inside our gun window
}


def build(name):
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    VARIANTS[name](t)
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: c57_nostab + adaptive-opponent head-on aim recipe (lab/r2_tools/mk_ad.py)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n in sys.argv[1:] or list(VARIANTS):
        build(n)
