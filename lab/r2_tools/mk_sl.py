"""Doctrine slant route (lab/FINALS_PLAN.md 11-22 "SL SLANT ROUTE", user "Plan slant route").
  python lab/r2_tools/mk_sl.py [NAME ...]  -> my_agents/_sweep/finals/sl/NAME.yaml (validated with load_policy)

P1 study: the doctrine slant_ft_hi sets the AB_entry range threshold (2 x slant_ft_hi; ours 4,500 -> 9,000 ft,
default 12,000; docs/ACMI_MESSAGES.md) and the top of the initial-pull band (7 g, aspect > 120). The butterfly
turn-in opens to 9-12 kft on ~1 / 3 of seeds -> only we run AB there and lose pass 1. All candidates move
slant_ft_hi to 6,000 (AB threshold 12 kft = default); they differ in the pull band (R4 tuned 4,000-4,500 for
head-on aim, with the ho_skip_latch skip at 4,800-4,520 ft). Doctrine is global: every scenario changes.
"""
import os
import sys

import yaml

SRC = "my_agents/_sweep/finals/rc3/rc3_b2b9.yaml"  # adopted league pick 11-22
OUT = "my_agents/_sweep/finals/sl"


def doctrine(lo, hi):
    def f(t):
        d = t["doctrine"]
        assert (d["slant_ft_lo"], d["slant_ft_hi"]) == (4000, 4500), d
        d["slant_ft_lo"], d["slant_ft_hi"] = lo, hi
    return f


def walk(x):
    if isinstance(x, dict):
        yield x
        for v in x.values():
            yield from walk(v)
    elif isinstance(x, list):
        for v in x:
            yield from walk(v)


def merged(node):
    """The merged-range condition dict of a sequence item (plain or under an inverter), else None."""
    c = (node.get("inverter") or node).get("condition")
    return c if isinstance(c, dict) and c.get("name") == "merged" else None


def latch_up(dft):
    """Move every ho_skip_latch window (enter 4,800 / exit 3,950 / latch while >= 4,520 ft) up by dft."""
    def f(t):
        n = 0
        for x in walk(t):
            seq = x.get("sequence")
            if not isinstance(seq, list) or not any(s.get("commit", {}).get("name") == "ho_skip_latch" for s in seq):
                continue
            got = sorted(c["range_ft"] for c in map(merged, seq) if c)
            assert got == [3950, 4800], got
            for c in filter(None, map(merged, seq)):
                c["range_ft"] += dft
            child = next(s["commit"]["child"]["sequence"] for s in seq if "commit" in s)
            inner = [c for c in map(merged, child) if c]
            assert [c["range_ft"] for c in inner] == [4520], inner
            inner[0]["range_ft"] += dft
            n += 1
        assert n == 4, n
    return f


VARIANTS = {
    "sl_hi60": [doctrine(4000, 6000)],                  # default slant: pull band 4,000-6,000, latch unchanged
    "sl_5560L": [doctrine(5500, 6000), latch_up(1500)],  # same 500 ft pulse + skip latch, 1,500 ft earlier
    "sl_6060": [doctrine(6000, 6000)],                  # empty band = no initial pull, latch unchanged
}


def build(name):
    t = yaml.safe_load(open(SRC, encoding="utf-8"))
    for f in VARIANTS[name]:
        f(t)
    t["agent_name"] = name
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as fo:
        fo.write(f"# {name}: rc3_b2b9 + doctrine slant route (lab/r2_tools/mk_sl.py)\n"
                 + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    print(path)


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for n in sys.argv[1:] or list(VARIANTS):
        build(n)
