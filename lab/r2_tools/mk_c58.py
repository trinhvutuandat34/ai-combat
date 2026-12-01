"""Combined finals candidate (lab/FINALS_PLAN.md 11-20): c57_nostab + rd_b45 (root rd_chase, perch offense) + one dk
variant (neutral_mode recover_*). The two edits touch disjoint subtrees.
  python lab/r2_tools/mk_c58.py DK_VARIANT [NAME]  -> my_agents/_sweep/finals/NAME.yaml (default c58_deckrun;
validated with load_policy). 11-20: c59_lowguard = lf15s, c59_deckfix = dk_t15s."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
import mk_dk
import mk_rd

NAME = "c58_deckrun"


def build(dk, name=NAME):
    t = yaml.safe_load(open(mk_rd.SRC, encoding="utf-8"))
    mk_rd.VARIANTS["rd_b45"](t)
    mk_dk.VARIANTS[dk](t)
    t["agent_name"] = name
    path = f"my_agents/_sweep/finals/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: c57_nostab + rd_b45 + {dk} (lab/r2_tools/mk_c58.py)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    build(*sys.argv[1:3])
