"""PX: precise-aimer proxies built from cmb1_a5rl7 (lab/FINALS_PLAN.md 11-25 "PX"). Opponents only, never candidates.
  python lab/r2_tools/mk_px.py NAME TURNIN_AIM   -> my_agents/_sweep/finals/px/NAME.yaml  (bfly_mode bf_turnin aim_above_ft)
Real strong aimers enter the pass-1 gun window at 0.4-2.5 deg (ours 4-9); lab pools enter at ~9-10 deg. Our own tree in
the mirror holds 2.5 deg, but turns in aiming 1,500 ft below the foe; a proxy that turns in nose-on (aim 0) may settle
earlier, like the real ones."""
import copy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from mk_ap import subtree

SRC = "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml"
if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    name, aim = sys.argv[1], int(sys.argv[2])
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    bf = subtree(t, "bfly_mode")
    hit = [n["sequence"][-1]["action"] for n in bf if n.get("sequence", [{}])[-1].get("action", {}).get("name") == "bf_turnin"]
    assert len(hit) == 1
    hit[0]["aim_above_ft"] = aim
    t["agent_name"] = name
    p = f"my_agents/_sweep/finals/px/{name}.yaml"
    open(p, "w", encoding="utf-8", newline="\n").write(f"# {name}: cmb1_a5rl7 with bf_turnin aim {aim} (opponent proxy, mk_px.py)\n" + yaml.safe_dump(t, sort_keys=False))
    from aircombat.engine.factory import load_policy
    load_policy(p)
    print(p)
