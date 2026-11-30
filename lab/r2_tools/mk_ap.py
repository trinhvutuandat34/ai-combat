"""Head-on gun-window aim probes (lab/FINALS_PLAN.md 11-18, user "Probe the 4 deg plateau").
  python lab/r2_tools/mk_ap.py [name ...]   -> my_agents/_sweep/finals/ap/<name>.yaml (validated with load_policy)

Plateau (pgeo.py scan + hoprobe traces): in butterfly head-on passes ho_pure (stable) brings ATA to ~4 deg by 3 kft
with RollOff 40-75 deg (lift vector off the target plane, stable mode does not roll to it); at 3 kft gun_track
(regulate, track_lock) rolls the whole RollOff at once and overshoots, Gtarget rises late and Nz lags it while the LOS
rate grows at close range. Probes = one node inserted before gun_track in the butterfly subtree only (head-on window
3,000-500 ft, HCA > 150, closing > 600 fps), or ho_pure edits. Everything else = c57."""
import copy
import os
import sys

import yaml

SRC = "my_agents/_sweep/finals/c57_nostab.yaml"  # c57 base, pinned 11-20 (SUBMIT_finals.yaml = c59_lowguard since 11-20)
OUT = "my_agents/_sweep/finals/ap"
C = lambda n, **kw: {"condition": dict(name=n, **kw)}
NOT = lambda c: {"inverter": c}


def last_name(n):
    out = []

    def rec(x):
        if isinstance(x, dict):
            if isinstance(x.get("name"), str):
                out.append(x["name"])
            for v in x.values():
                rec(v)
        elif isinstance(x, list):
            for v in x:
                rec(v)
    rec(n)
    return out[-1] if out else None


def subtree(t, name):
    k = [n for n in t["selector"] if "sequence" in n and "commit" in n["sequence"][0]
         and n["sequence"][0]["commit"]["name"] == name]
    assert len(k) == 1, name
    return k[0]["sequence"][1]["selector"]


def ho_gun(lo=500, hca=150, **act):
    a = dict(pursuit="pure", g_burst=1.0, aim_above_ft=0, track_rng_ft=3000, track_ata_deg=30, name="ho_gun")
    a.update(act)
    return {"sequence": [C("is_head_on", hca_deg=hca), C("closing", min_fps=600), C("merged", range_ft=3000),
                         NOT(C("merged", range_ft=lo)), {"action": a}]}


def ins_before_gun(where, node):
    def f(t):
        lst = subtree(t, where) if where != "default" else t["selector"]
        i = [k for k, n in enumerate(lst) if last_name(n) == "gun_track"]
        assert len(i) == 1
        lst.insert(i[0], copy.deepcopy(node))
    return f


def ins_before(where, target, node):
    def f(t):
        lst = subtree(t, where)
        i = [k for k, n in enumerate(lst) if last_name(n) == target]
        assert len(i) == 1
        lst.insert(i[0], copy.deepcopy(node))
    return f


def ho_align(hi):
    """regulate pure track (rolls the lift vector onto the target) in the last part of the head-on approach."""
    a = dict(pursuit="pure", g_burst=1.0, g_full_ata_deg=20, aim_above_ft=0, name="ho_align")
    return {"sequence": [C("is_head_on", hca_deg=150), C("closing", min_fps=600), C("merged", range_ft=hi),
                         NOT(C("merged", range_ft=3000)), {"action": a}]}


def ho_pure_edit(where, **kw):
    def f(t):
        lst = subtree(t, where)
        i = [k for k, n in enumerate(lst) if last_name(n) == "ho_pure"]
        assert len(i) == 1
        a = lst[i[0]]["sequence"][-1]["action"]
        for k, v in kw.items():
            if v is None:
                a.pop(k, None)
            else:
                a[k] = v
    return f


def gun_edit(where, **kw):
    def f(t):
        lst = subtree(t, where)
        i = [k for k, n in enumerate(lst) if last_name(n) == "gun_track"]
        assert len(i) == 1
        lst[i[0]]["sequence"][-1]["action"].update(kw)
    return f


VARIANTS = {
    "ap_st": ins_before_gun("bfly_mode", ho_gun(mode="stable")),             # stable track kept into the window
    "ap_ld2": ins_before_gun("bfly_mode", ho_gun(pursuit="lead", lead_time_s=0.2, g_full_ata_deg=20)),
    "ap_ld5": ins_before_gun("bfly_mode", ho_gun(pursuit="lead", lead_time_s=0.5, g_full_ata_deg=20)),
    "ap_hpreg": ho_pure_edit("bfly_mode", mode=None),                       # ho_pure regulate (doctrine pull may fire)
    "ap_hpld2": ho_pure_edit("bfly_mode", pursuit="lead", lead_time_s=0.2),  # ho_pure stable, small lead
    "ap_gtld2": gun_edit("bfly_mode", pursuit="lead", lead_time_s=0.2),      # every butterfly gun_track, small lead
    "ap_hpld5": ho_pure_edit("bfly_mode", pursuit="lead", lead_time_s=0.5),  # lateral pursuit lag on crossing passes
    "ap_hpld10": ho_pure_edit("bfly_mode", pursuit="lead", lead_time_s=1.0),
    "ap_ga1": ins_before_gun("bfly_mode", ho_gun(aim_above_ft=100, g_full_ata_deg=20)),   # pre-load the upward LOS
    "ap_ga2": ins_before_gun("bfly_mode", ho_gun(aim_above_ft=200, g_full_ata_deg=20)),
    "ap_al4": ins_before("bfly_mode", "ho_pure", ho_align(4000)),            # roll-align before the window
    "ap_al35": ins_before("bfly_mode", "ho_pure", ho_align(3500)),
}


def build(name):
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    VARIANTS[name](t)
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: c57_nostab + head-on gun-window aim probe (lab/r2_tools/mk_ap.py)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n in sys.argv[1:] or list(VARIANTS):
        build(n)
