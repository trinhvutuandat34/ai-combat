"""Combine single-mode edits on os1f_xp19 (lab/FINALS_PLAN.md 11-24 "COMBO").
  python lab/r2_tools/mk_combo.py NAME EDIT [EDIT ...]   EDIT = a mk_lo.py, mk_p2.py or mk_pd.py variant name
  -> my_agents/_sweep/finals/combo/NAME.yaml (validated with load_policy)

Each edit touches one mode subtree only (lo_* = neutral_mode, p2_* = bfly_mode, p2b_* = b2b_c0..c3, pd_* = pdef_mode). The modes are
300 s commits latched in the first second, so the combined tree flies, per scenario, exactly the single-edit tree of
that scenario. check() asserts this structurally: every top-level mode subtree of the combo equals the subtree of
the single-edit tree that owns that mode (or os1f_xp19 where no edit touches it), and the rest of the tree is
unchanged. Two edits that touch the same subtree are refused.
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
import mk_lo
import mk_p2
import mk_pd

SRC = "my_agents/_sweep/finals/os1/os1f_xp19.yaml"
OUT = "my_agents/_sweep/finals/combo"
EDITS = {**{k: v for k, v in mk_lo.VARIANTS.items()}, **{k: v for k, v in mk_p2.VARIANTS.items()},
         **{k: v for k, v in mk_pd.VARIANTS.items()}}  # pd_* = pdef_mode (lab/FINALS_PLAN.md 11-24 PD)
assert len(EDITS) == len(mk_lo.VARIANTS) + len(mk_p2.VARIANTS) + len(mk_pd.VARIANTS), "edit names collide"


def _load(p=SRC):
    return yaml.safe_load(open(p, encoding="utf-8"))


def _top(t):
    """Top-level selector children of the tree (the mode latches and their subtrees)."""
    return t["selector"]


def _diff_idx(a, b):
    ta, tb = _top(a), _top(b)
    assert len(ta) == len(tb), (len(ta), len(tb))
    return [i for i in range(len(ta)) if ta[i] != tb[i]]


def check(combo, names, base):
    """Every top-level child of combo equals the one of the single-edit tree that changed it, else the base one."""
    owner = {}
    for n in names:
        s = copy.deepcopy(base)
        EDITS[n](s)
        idx = _diff_idx(base, s)
        assert idx, f"{n} changes no top-level child"
        for i in idx:
            assert i not in owner, f"{n} and {owner[i][0]} both change top-level child {i}"
            owner[i] = (n, _top(s)[i])
        rest = {k: v for k, v in s.items() if k not in ("selector", "agent_name")}
        assert rest == {k: v for k, v in base.items() if k not in ("selector", "agent_name")}, f"{n} edits outside the tree"
    tc, tb = _top(combo), _top(base)
    for i in range(len(tb)):
        want = owner[i][1] if i in owner else tb[i]
        assert tc[i] == want, f"child {i} differs from {'base' if i not in owner else owner[i][0]}"
    return {i: owner[i][0] for i in sorted(owner)}


def build(name, names, src=SRC, out=OUT):
    base = _load(src)
    t = copy.deepcopy(base)
    for n in names:
        EDITS[n](t)
    own = check(t, names, base)
    t["agent_name"] = name
    os.makedirs(out, exist_ok=True)
    path = f"{out}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: {os.path.basename(src)[:-5]} + {' + '.join(names)} (lab/r2_tools/mk_combo.py; "
                f"top-level children changed {own})\n" + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path, own)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    build(sys.argv[1], sys.argv[2:])
