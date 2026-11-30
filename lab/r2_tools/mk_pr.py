"""Perch-defence reversal head-on probes (lab/FINALS_PLAN.md 11-18, user "Perch-def reversal pull").
  python lab/r2_tools/mk_pr.py [name ...]   -> my_agents/_sweep/finals/pr/<name>.yaml (validated with load_policy)

pdef_mode flies head-on passes with approach_lead5 (regulate, lead 0.5, g_full_ata_deg 20) + the doctrine 7 g
initial pull, or headon_stable_low (stable, only with the foe > 800 ft below). Regulate is proportional
(Gtarget ~ 9 g x ATA / 20 deg): a pass that needs ~4 g to hold the nose on (climbing head-on, foe above) settles at
~9 deg. The butterfly subtree has ho_pure (stable, HCA > 150, 6,500-3,000 ft) and enters the window at ~4 deg.
Probes = an ho_pure-type stable node in pdef_mode before headon_stable_low (gun_track still wins inside 3,000 ft)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from mk_ap import C, NOT, ins_before, last_name, subtree

SRC = "my_agents/_sweep/finals/c57_nostab.yaml"  # c57 base, pinned 11-20 (SUBMIT_finals.yaml = c59_lowguard since 11-20)
OUT = "my_agents/_sweep/finals/pr"


def ho_pure(hca=150, hi=6500, name="pd_ho_pure"):
    a = dict(pursuit="pure", mode="stable", g_burst=1.0, aim_above_ft=0, name=name)
    return {"sequence": [C("is_head_on", hca_deg=hca), C("merged", range_ft=hi), NOT(C("merged", range_ft=3000)),
                         C("closing", min_fps=600), {"action": a}]}


def approach_edit(**kw):
    """approach_lead5 in pdef_mode only (regulate lag bias: aim above so the proportional lag lands on the foe)."""
    def f(t):
        lst = subtree(t, "pdef_mode")
        i = [k for k, n in enumerate(lst) if last_name(n) == "approach_lead5"]
        assert len(i) == 1
        lst[i[0]]["sequence"][-1]["action"].update(kw)
    return f


VARIANTS = {
    "pr_hp": ins_before("pdef_mode", "headon_stable_low", ho_pure()),               # = butterfly ho_pure
    "pr_hp120": ins_before("pdef_mode", "headon_stable_low", ho_pure(hca=120)),     # approach_lead5's HCA gate
    "pr_hp8k": ins_before("pdef_mode", "headon_stable_low", ho_pure(hca=120, hi=8000)),
    "pr_aa3": approach_edit(aim_above_ft=300),
    "pr_aa6": approach_edit(aim_above_ft=600),
}


def build(name):
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    VARIANTS[name](t)
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: c57_nostab + perch-defence head-on stable track probe (lab/r2_tools/mk_pr.py)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n in sys.argv[1:] or list(VARIANTS):
        build(n)
