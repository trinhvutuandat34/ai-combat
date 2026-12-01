"""Merge single-line candidates built on the same base by top-level child ownership (lab/FINALS_PLAN.md 11-25 MERGE).
  python lab/r2_tools/mk_merge.py NAME BASE.yaml CAND.yaml [CAND.yaml ...]  -> my_agents/_sweep/finals/combo/NAME.yaml
Each CAND must differ from BASE only in top-level selector children (same length, same doctrine); the changed index
sets must be disjoint. The merged tree takes each changed child from its owner and everything else from BASE, so per
scenario (mode latches commit in the first second) it flies the owning candidate's subtree. Asserted structurally."""
import copy
import os
import sys

import yaml


def merge(name, base_path, cand_paths):
    base = yaml.safe_load(open(base_path, encoding="utf-8"))
    out = copy.deepcopy(base)
    owner = {}
    for p in cand_paths:
        c = yaml.safe_load(open(p, encoding="utf-8"))
        assert len(c["selector"]) == len(base["selector"]) and c.get("doctrine") == base.get("doctrine"), p
        idx = [i for i, (a, b) in enumerate(zip(base["selector"], c["selector"])) if a != b]
        assert idx, f"{p} equals the base"
        for i in idx:
            assert i not in owner, f"child {i} owned by {owner[i]} and {p}"
            owner[i] = p
            out["selector"][i] = copy.deepcopy(c["selector"][i])
    for i, (a, b) in enumerate(zip(base["selector"], out["selector"])):
        assert (a == b) == (i not in owner), i
    out["agent_name"] = name
    path = f"my_agents/_sweep/finals/combo/{name}.yaml"
    own = {os.path.basename(p)[:-5]: sorted(i for i, q in owner.items() if q == p) for p in cand_paths}
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: {os.path.basename(base_path)[:-5]} + top children {own} (lab/r2_tools/mk_merge.py)\n"
                + yaml.safe_dump(out, sort_keys=False, default_flow_style=False))
    sys.path.insert(0, os.getcwd())
    from aircombat.engine.factory import load_policy
    load_policy(path)
    return path, own


if __name__ == "__main__":
    print(merge(sys.argv[1], sys.argv[2], sys.argv[3:]))
