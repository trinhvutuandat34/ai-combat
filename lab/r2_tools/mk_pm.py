"""Butterfly post-merge vertical probes (lab/FINALS_PLAN.md 11-19, user "Analyze all four scenarios ... implement
and validate targeted fixes").
  python lab/r2_tools/mk_pm.py [name ...]   -> my_agents/_sweep/finals/pm/<name>.yaml (validated with load_policy)

Real R3 replays (V23 = c57 butterfly subtree, lab/r2_tools/realp2.py): after the first gun pass c57 keeps pulling in
its own vertical plane (press_always / one_circle_slow, pure, aim 0). When its nose is up at the merge it zooms
(15 -> 20 kft, 375 -> 210 kt); foes that split-S down keep 375 kt and win the next head-on pass on nose position.
UP vs DOWN: P2 won 20 / lost 26 (top teams 6-15); every other combination 80-90 % P2 wins (DOWN / LEVEL vs a diving
foe 58-7). Probe = one node in bfly_mode before overshoot_control: just after a merge (range < R, opening, foe
behind), aim below the foe so the post-merge turn goes nose-low instead of over the top."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from mk_ap import C, NOT, ins_before

SRC = "my_agents/_sweep/finals/c57_nostab.yaml"  # c57 base, pinned 11-20 (SUBMIT_finals.yaml = c59_lowguard since 11-20)
OUT = "my_agents/_sweep/finals/pm"


def slice_node(aim=-3000, rng=6000, ata=90, diving=True, commit=0.0, name="bf_pm_slice"):
    seq = [C("merged", range_ft=rng), NOT(C("closing", min_fps=100)), C("nose_far", ata_deg=ata),
           NOT(C("low_altitude", floor_ft=4000, lookahead_s=6.0))]
    if diving:
        seq.append(C("foe_diving", min_fps=50))
    seq.append({"action": dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=aim, name=name)})
    node = {"sequence": seq}
    if commit:
        node = {"commit": dict(name=name + "_c", duration_s=commit, cooldown_s=0.0, child=node)}
    return node


VARIANTS = {
    "pm_d3": ins_before("bfly_mode", "overshoot_control", slice_node(-3000)),              # follow a diving foe down
    "pm_d5": ins_before("bfly_mode", "overshoot_control", slice_node(-5000)),
    "pm_a3": ins_before("bfly_mode", "overshoot_control", slice_node(-3000, diving=False)),  # always nose-low
    "pm_d3c": ins_before("bfly_mode", "overshoot_control", slice_node(-3000, commit=3.0)),
}


def build(name):
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    VARIANTS[name](t)
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: c57_nostab + butterfly post-merge nose-low probe (lab/r2_tools/mk_pm.py)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n in sys.argv[1:] or list(VARIANTS):
        build(n)
