"""Grid-sweep one inserted branch against a handful of cells, ranked by points, HP and survival.

Built for the prime perch_defense cells: every hand-picked defensive break dies inside ~10 s, and those
matches are cheap enough to search a whole grid. Each variant is the base tree plus ONE inserted
sequence (gate conditions + action), written to my_agents/_sweep/ and run on the given cells.

  python lab/sweep_cells.py --base my_agents/v5_cl200_sg.yaml --cells CELLS.txt \
      --anchor gun_track --grid lab/grids/pd_break.json --tag pdsweep

Grid JSON:
  {"gates":   {"name": [[cond, cond, ...], ...]},        # named gate sets (condition mappings)
   "actions": {"pursuit": ["pure", "lead"], "g_burst": [0.5, 1.0], ...}}   # cartesian product
Output: lab/results/<tag>_sweep.json and a ranked table. Survival time is the tiebreak that still
separates variants when every one of them loses - it is the gradient to climb.
"""
from __future__ import annotations

import argparse
import copy
import itertools
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "lab"))

import arena  # noqa: E402
from compose import top_index  # noqa: E402

SCHEMA_LINE = "# yaml-language-server: $schema=../../docs/agent.schema.json\n"


def load_cells(path):
    cells = []
    with open(path) as f:
        for line in f:
            fields = line.split("#", 1)[0].split()
            if fields:
                cells.append((fields[0], fields[1], int(fields[2])))
    return cells


def variants(grid):
    keys = sorted(grid["actions"])
    commits = grid.get("commits") or [None]
    for gate_name, gate in grid["gates"].items():
        for combo in itertools.product(*(grid["actions"][k] for k in keys)):
            action = dict(zip(keys, combo))
            for commit in commits:
                yield gate_name, gate, action, commit


def gate_node(c):
    """A gate element is a condition mapping, or {"not": mapping} for an inverted condition."""
    if "not" in c:
        return {"inverter": {"condition": dict(c["not"])}}
    return {"condition": dict(c)}


def label(gate_name, action, commit=None):
    parts = [gate_name] + [f"{k}={v}" for k, v in sorted(action.items())]
    if commit:
        parts.append(f"commit={commit[0]}s/cd{commit[1]}s")
    return " ".join(parts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--cells", required=True)
    ap.add_argument("--anchor", required=True, help="insert above the top-level branch holding this node")
    ap.add_argument("--grid", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--top", type=int, default=20)
    args = ap.parse_args()

    base = yaml.safe_load(open(args.base, encoding="utf-8"))
    grid = json.load(open(args.grid))
    cells = load_cells(os.path.join(ROOT, args.cells))
    outdir = os.path.join(ROOT, "my_agents", "_sweep")
    os.makedirs(outdir, exist_ok=True)

    from aircombat.engine.factory import load_policy

    plan, jobs = [], []
    for i, (gate_name, gate, action, commit) in enumerate(variants(grid)):
        tree = copy.deepcopy(base)
        text = label(gate_name, action, commit)
        branch = {"sequence": [gate_node(c) for c in gate]
                  + [{"action": dict(action, name=f"sweep_{args.tag}")}]}
        if commit and "alt_aim_ft" in action:
            # Alternating jink cycle (BEM 4.5.36-4.5.38): two committed jinks, one above and one below,
            # with hold == cooldown so they hand over to each other every `duration_s`.
            act_base = {k: v for k, v in action.items() if k != "alt_aim_ft"}
            legs = []
            for sign, leg in ((-1, "dn"), (1, "up")):
                legs.append({"commit": {
                    "name": f"sweep_{args.tag}_{leg}", "duration_s": commit[0], "cooldown_s": commit[1],
                    "child": {"sequence": [gate_node(c) for c in gate] + [{"action": dict(
                        act_base, aim_above_ft=sign * action["alt_aim_ft"], name=f"sweep_{args.tag}_{leg}_act")}]}}})
            branch = {"selector": legs}
        elif commit and "alt_pair" in action:
            # Alternating two whole action overrides (e.g. lead <-> lag = aim point on opposite sides of the
            # attacker, a scissors-like reversal cycle); same hand-over mechanics as alt_aim_ft.
            act_base = {k: v for k, v in action.items() if k != "alt_pair"}
            legs = []
            for leg, override in zip(("a", "b"), action["alt_pair"]):
                legs.append({"commit": {
                    "name": f"sweep_{args.tag}_{leg}", "duration_s": commit[0], "cooldown_s": commit[1],
                    "child": {"sequence": [gate_node(c) for c in gate] + [{"action": dict(
                        act_base, **override, name=f"sweep_{args.tag}_{leg}_act")}]}}})
            branch = {"selector": legs}
        elif commit:
            branch = {"commit": {"name": f"sweep_{args.tag}_hold", "duration_s": commit[0],
                                 "cooldown_s": commit[1], "child": branch}}
        tree["selector"].insert(top_index(tree, args.anchor), branch)
        rel = f"my_agents/_sweep/{args.tag}_{i:03d}.yaml"
        path = os.path.join(ROOT, rel)
        with open(path, "w", encoding="utf-8") as f:
            f.write(SCHEMA_LINE + f"# SWEEP {args.tag} #{i}: {text}\n")
            yaml.safe_dump(tree, f, sort_keys=False, allow_unicode=True, width=100)
        try:
            load_policy(path)
        except Exception as exc:
            print(f"  skip #{i} ({text}): {type(exc).__name__}: {exc}")
            continue
        plan.append((i, rel, text))
        jobs += [(rel, opp, scen, seed, "blue", None) for opp, scen, seed in cells]

    print(f"{len(plan)} variants x {len(cells)} cells = {len(jobs)} matches, {args.workers} workers",
          flush=True)
    results = {}
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for job, r in zip(jobs, ex.map(arena._run, jobs)):
            results.setdefault(job[0], []).append(r)

    table = []
    for i, rel, text in plan:
        rows = results.get(rel, [])
        table.append(dict(
            idx=i, path=rel, variant=text,
            points=sum(r["points"] for r in rows),
            wins=sum(r["tag"] == "W" for r in rows),
            hp=sum(r["hp_me"] - r["hp_opp"] for r in rows) / max(len(rows), 1),
            survival=min((r["time_s"] for r in rows), default=0.0),
            mean_time=sum(r["time_s"] for r in rows) / max(len(rows), 1),
            errors=sum(r.get("condition") == "error" for r in rows),
            rows=rows))
    table.sort(key=lambda d: (-d["points"], -d["hp"], -d["mean_time"]))

    print(f"\n{'#':>4} {'pts':>4} {'W':>2} {'HPd':>7} {'min t':>6} {'mean t':>7}  variant")
    for d in table[:args.top]:
        err = f"  ({d['errors']} ERR)" if d["errors"] else ""
        print(f"{d['idx']:>4} {d['points']:>4} {d['wins']:>2} {d['hp']:>+7.1f} {d['survival']:>6.1f}"
              f" {d['mean_time']:>7.1f}  {d['variant']}{err}")
    out = os.path.join(ROOT, "lab", "results", f"{args.tag}_sweep.json")
    json.dump(dict(base=args.base, cells=args.cells, anchor=args.anchor, grid=grid, table=table),
              open(out, "w"), indent=1)
    print(f"\nsaved -> {os.path.relpath(out, ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
