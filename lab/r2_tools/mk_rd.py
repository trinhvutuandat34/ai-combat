"""Perch-attack dive-runner probes (lab/FINALS_PLAN.md 11-19, root cause R4).
  python lab/r2_tools/mk_rd.py [name ...]   -> my_agents/_sweep/finals/rd/<name>.yaml (validated with load_policy)

Real c57 scrims vs maechuri_6 11-19 (perch attack 0-2, s3138421709 / s4103905860, near-identical): we start 5-6 kft
behind at +110 kt; the defender extends (AB) in a -16..-20 deg dive. Its sink rate passes 200 fps at ~5 s, which
switches OFF rd_chase (rundown = max thrust): the root rd_chase has NOT(foe_diving 200 fps AND merged 6,000 ft),
written for a split-S break (mk_r4.py k7: "a runner only sinks 50-110 fps"). press_always (pure, doctrine power
schedule, capped ~480 kt) follows at equal pitch while the foe accelerates 340 -> 780 kt; range 3.9 -> 12.5 kft,
fast_deck_guard holds us at 3,500 ft over the foe's 2,000 ft level-off, it loops up and wins the head-on pass from
above. Probes edit ONLY the root (perch-offense) rd_chase dive exclusion:
  rd_c100  exclusion only while also closing >= 100 fps (a split-S break closes; a dive-run opens)
  rd_b45   exclusion only while the foe is also banked >= 45 deg (a split-S rolls; a dive-run is wings-level)
  rd_nod   no dive exclusion (control)"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from mk_ap import C

SRC = "my_agents/_sweep/finals/c57_nostab.yaml"  # c57 base, pinned 11-20 (SUBMIT_finals.yaml = c59_lowguard since 11-20)
OUT = "my_agents/_sweep/finals/rd"


def root_rd_chase(t):
    k = [n for n in t["selector"] if "sequence" in n and n["sequence"][-1].get("action", {}).get("name") == "rd_chase"]
    assert len(k) == 1, len(k)
    seq = k[0]["sequence"]
    i = [j for j, n in enumerate(seq) if "inverter" in n and "sequence" in n["inverter"]
         and any(c.get("condition", {}).get("name") == "foe_diving" for c in n["inverter"]["sequence"])]
    assert len(i) == 1, i
    return seq, i[0]


def add_to_exclusion(cond):
    def f(t):
        seq, i = root_rd_chase(t)
        seq[i]["inverter"]["sequence"].append(cond)
    return f


def drop_exclusion(t):
    seq, i = root_rd_chase(t)
    del seq[i]


VARIANTS = {
    "rd_c100": add_to_exclusion(C("closing", min_fps=100)),
    "rd_b45": add_to_exclusion(C("foe_banked", min_deg=45)),
    "rd_nod": drop_exclusion,
}


def build(name):
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    VARIANTS[name](t)
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: c57_nostab + perch-attack dive-runner probe (lab/r2_tools/mk_rd.py)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n in sys.argv[1:] or list(VARIANTS):
        build(n)
