"""Late no-contact stalemate breakers on c59_lowguard (lab/FINALS_PLAN.md 11-20 23:55, stalemate study).
  python lab/r2_tools/mk_brk.py [NAME ...]  -> my_agents/_sweep/finals/brk/NAME.yaml (validated with load_policy)

Stalemate = Lufbery: same turn direction (two_circle), range < 4,000 ft, our ATA > 45, foe not pointing at us, late
in the game (elapsed). A no-contact game scores 0 = a loss, so the breaker only has to turn some of those into hits.
yo-yo (brk_a..d): climb at an aim point above the foe until we are `above` ft over it, then the node fails and
press_always dives back (a level turner cannot shoot up at us: its ATA >= our elevation angle).
extend (brk_e): run out to `rng` ft at max thrust, then press_always turns back for a head-on pass."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
import mk_dk
from mk_ap import C, NOT

SRC = "my_agents/_sweep/finals/c59_lowguard.yaml"  # adopted league pick 11-20


def gate(t_s):
    return [C("elapsed", min_s=t_s), C("two_circle"), C("merged", range_ft=4000), C("nose_far", ata_deg=45),
            NOT(C("foe_threat", aspect_deg=120))]


def yoyo(t_s=240, above=1000, aim=2500, pursuit="pure"):
    a = dict(pursuit=pursuit, aim_above_ft=aim, g_burst=1.0, g_full_ata_deg=20, name="stal_climb")
    return {"sequence": gate(t_s) + [NOT(C("foe_below", min_ft=above)), {"action": a}]}


def extend(t_s=240, rng=6000):
    seq = [C("elapsed", min_s=t_s), C("two_circle"), C("merged", range_ft=rng), C("nose_far", ata_deg=45),
           NOT(C("foe_threat", aspect_deg=120))]
    return {"sequence": seq + [{"action": dict(pursuit="extend", aim_above_ft=0, name="stal_extend")}]}


VARIANTS = {
    "brk_a": yoyo(),
    "brk_b": yoyo(above=1500, aim=3500),
    "brk_c": yoyo(t_s=180),
    "brk_d": yoyo(pursuit="lag"),
    "brk_e": extend(),
}


def build(name):
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    mk_dk.ins_last("neutral_mode", VARIANTS[name])(t)
    t["agent_name"] = name
    os.makedirs("my_agents/_sweep/finals/brk", exist_ok=True)
    path = f"my_agents/_sweep/finals/brk/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: c59_lowguard + late stalemate breaker (lab/r2_tools/mk_brk.py)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n in sys.argv[1:] or list(VARIANTS):
        build(n)
