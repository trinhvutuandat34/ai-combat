"""Head-on initial-pull skip outside back_to_back (lab/FINALS_PLAN.md 11-18, user "Head-on gun aim").
  python lab/r2_tools/mk_hs.py      -> my_agents/_sweep/finals/hs/<name>.yaml (validated with load_policy)

Root cause (real replays 11-18: battery + Wild_Turkey scrims; = R4 cycle 52): head-on, the nose is ON the target at
~4,500 ft (ATA 0.2-1.7 deg) when the doctrine initial pull (gmode initial_pull, 7 g, slant band 4,000-4,500 ft)
fires; ATA jumps to 3.5-6.7 deg at the 3,000 ft gun-range entry (6 of 7 such real passes) while precise opponents
hold 0.2-1.7. R4 fix ho_skip (mk_r4.ho_skip, sk35 in c54's b2b branches, confirmed there): latch a stable pure
track when ATA <= X at 4,800-4,520 ft (head-on hca 150, closing 600), cut below 3,950 ft. Not aligned -> never
latched -> unchanged. c57 has it only in the four b2b cell branches; this inserts the same node before gun_track in
the other four subtrees (butterfly, neutral, perch defence, default = headon / perch attacker)."""
import copy
import os
import sys

import yaml

SRC = "my_agents/_sweep/finals/c57_nostab.yaml"  # c57 base, pinned 11-20 (SUBMIT_finals.yaml = c59_lowguard since 11-20)
OUT = "my_agents/_sweep/finals/hs"
SUBTREES = ("bfly_mode", "neutral_mode", "pdef_mode")    # latched subtrees; plus the default (top level)


def last_name(n):
    """name of the last named node in n (= the action of a gate sequence)."""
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


def skip_node(ata, lo=3950, gate=4520, hi=4800, name="ho_skip"):
    """= lab/r2_tools/mk_r4.py ho_skip (the node in c54's b2b branches), threshold `ata`."""
    C = lambda n, **kw: {"condition": dict(name=n, **kw)}
    NOT = lambda c: {"inverter": c}
    a = dict(pursuit="pure", mode="stable", g_burst=1.0, aim_above_ft=0, name=name)
    latch = {"commit": {"name": name + "_latch", "duration_s": 3.0, "cooldown_s": 0.0, "child": {"sequence": [
        NOT(C("merged", range_ft=gate)), NOT(C("nose_far", ata_deg=ata)), {"action": a}]}}}
    return {"sequence": [C("is_head_on", hca_deg=150), C("closing", min_fps=600), C("merged", range_ft=hi),
                         NOT(C("merged", range_ft=lo)), latch]}


def insert(lst, node):
    i = [k for k, n in enumerate(lst) if last_name(n) == "gun_track"]
    assert len(i) == 1, i
    assert not any(last_name(n) == "ho_skip" for n in lst)
    lst.insert(i[0], copy.deepcopy(node))


def build(name, ata, where=SUBTREES + ("default",)):
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    sel = t["selector"]
    ref = yaml.safe_load(open(SRC, encoding="utf-8"))
    node = skip_node(ata)
    for w in where:
        if w == "default":
            insert(sel, node)        # top level: gun_track index is after every latch
        else:
            k = [j for j, n in enumerate(sel) if "sequence" in n and "commit" in n["sequence"][0]
                 and n["sequence"][0]["commit"]["name"] == w]
            assert len(k) == 1, (w, k)
            insert(sel[k[0]]["sequence"][1]["selector"], node)
    # b2b latches untouched
    assert [n for n in sel if last_name(n) and n.get("sequence") and "b2b" in str(n)[:300]] == \
           [n for n in ref["selector"] if last_name(n) and n.get("sequence") and "b2b" in str(n)[:300]]
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: c57_nostab + head-on initial-pull skip (ATA <= {ata}) in {', '.join(where)} "
                f"(lab/r2_tools/mk_hs.py)\n" + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


VARIANTS = {"hs35": 3.5,     # = R4 sk35
            "hs2": 2.0}      # = R4 sk2 (smaller footprint, same direction in R4)

if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n in sys.argv[1:] or list(VARIANTS):
        build(n, VARIANTS[n])
