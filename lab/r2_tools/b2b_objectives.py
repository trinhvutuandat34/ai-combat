"""Provenance-aware back-to-back HP/time objectives; never score incomplete sets as passes.

python lab/r2_tools/b2b_objectives.py --out lab/results/b2b_objectives.json
Fast league rows have no node-switch telemetry: static node counts are reported separately.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import random
import statistics as S

import freshrows
import league
import yaml

BASE = "my_agents/SUBMIT_apex_v23.yaml"
CANDIDATES = [f"my_agents/_sweep/r4/{n}.yaml" for n in (
    "bb_tim3k", "bb_hoban", "bb_hobl", "bb_horeg", "bb_t3ban", "bb_tilead",
    "bb_noti", "bb_tiab", "bb_ti0", "bb_cell")]
NODES = {"selector", "sequence", "condition", "action", "commit", "cooldown", "inverter"}


def entries(path):
    out = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        body, _, label = line.partition("#")
        if body.strip():
            out.append((body.strip(), label.strip() or None))
    return out


def node_count(tree):
    if isinstance(tree, dict):
        return sum(k in NODES for k in tree) + sum(node_count(v) for v in tree.values())
    if isinstance(tree, list):
        return sum(map(node_count, tree))
    return 0


def active_nodes(tree):
    """Scenario latch plus active combat branch, excluding other-scenario fallbacks."""
    return node_count(tree["selector"][0])


def expected(opps, seeds, both=False):
    opponents = [o for o, _ in entries(opps)]
    seed_values = [int(s) for s, _ in entries(seeds)]
    if len(set(opponents)) != len(opponents) or len(set(seed_values)) != len(seed_values):
        raise ValueError("duplicate opponent or seed in evaluation specification")
    return {(o, s, side) for o in opponents for i, s in enumerate(seed_values)
            for side in (("blue", "red") if both else (("blue" if i % 2 == 0 else "red"),))}


def games(rows, cand, want):
    return {(r["opponent"], int(r["seed"]), r["side"]): r for r in rows
            if r["cand"] == cand and (r["opponent"], int(r["seed"]), r["side"]) in want}


def summary(g):
    rows = list(g.values())
    tags = Counter(r["tag"] for r in rows)
    wins = [r for r in rows if r["tag"] == "W"]
    mean = lambda vals: S.mean(vals) if vals else None
    return dict(n=len(rows), tags={t: tags[t] for t in ("W", "D", "L", "X")},
                win_rate=tags["W"] / len(rows) if rows else None,
                points=mean([r["points"] for r in rows]),
                own_hp=mean([r["hp_me"] for r in rows]),
                hp_diff=mean([r["hp_me"] - r["hp_opp"] for r in rows]),
                win_time_mean=mean([r["time_s"] for r in wins]),
                win_time_median=S.median(r["time_s"] for r in wins) if wins else None,
                kills=sum(r["tag"] == "W" and r["condition"] == "health_zero" for r in rows),
                hard_deck_losses=sum(r["tag"] == "L" and r["condition"] == "hard_deck" for r in rows),
                no_contact=sum(r["condition"] == "no_contact" for r in rows),
                aim_time=mean([r.get("wez_me", 0.0) for r in rows]))


def interval(deltas, boot=1000):
    """Opponent x seed bootstrap, retaining both sides within each sampled pair."""
    if not deltas:
        return [None, None]
    by_pair = defaultdict(list)
    for (o, s, _), value in deltas.items():
        by_pair[o, s].append(value)
    opps = sorted({o for o, _ in by_pair})
    seeds = sorted({s for _, s in by_pair})
    rng, values = random.Random(1), []
    for _ in range(boot):
        oo, ss = rng.choices(opps, k=len(opps)), rng.choices(seeds, k=len(seeds))
        sampled = [v for o in oo for s in ss for v in by_pair.get((o, s), ())]
        if sampled:
            values.append(S.mean(sampled))
    values.sort()
    return [values[int(.05 * len(values))], values[min(len(values) - 1, int(.95 * len(values)))]]


def compare(candidate, base, want, boot=1000):
    keys = sorted(set(candidate) & set(base) & want)
    deltas = {k: candidate[k]["points"] - base[k]["points"] for k in keys}
    cells = {}
    for c in range(4):
        ds = [v for k, v in deltas.items() if k[1] % 4 == c]
        se = S.stdev(ds) / len(ds) ** .5 if len(ds) > 1 else None
        cells[c] = dict(n=len(ds), delta=S.mean(ds) if ds else None, se=se,
                        pass_guard=se is not None and S.mean(ds) >= -se)
    mutual_wins = [k for k in keys if candidate[k]["tag"] == base[k]["tag"] == "W"]
    # Compare the same won games: average time among different winners is selection-biased.
    dt = S.mean(candidate[k]["time_s"] - base[k]["time_s"] for k in mutual_wins) if mutual_wins else None
    return dict(complete=set(candidate) == set(base) == want, paired=len(keys),
                delta_points=S.mean(deltas.values()) if deltas else None,
                points_ci90=interval(deltas, boot), cells=cells,
                delta_own_hp=S.mean(candidate[k]["hp_me"] - base[k]["hp_me"] for k in keys) if keys else None,
                mutual_wins=len(mutual_wins), delta_mutual_win_time=dt)


def evaluate(rows, cand, opps, seeds, both=False, boot=1000):
    want = expected(opps, seeds, both)
    c, b = games(rows, cand, want), games(rows, BASE, want)
    paired = compare(c, b, want, boot)
    tree = yaml.safe_load(Path(cand).read_text(encoding="utf-8"))
    baseline_tree = yaml.safe_load(Path(BASE).read_text(encoding="utf-8"))
    # Labels are explicit rather than assuming all strong opponents are Apex descendants.
    lineage = {o for o, label in entries(opps)
               if label and label.split()[0] in {"STRONG", "STRONG_P1", "LIN", "INCUMBENT"}}
    return dict(candidate=cand, expected=len(want), candidate_summary=summary(c), base_summary=summary(b),
                paired=paired, cells={i: summary({k: v for k, v in c.items() if k[1] % 4 == i}) for i in range(4)},
                without_lineage=summary({k: v for k, v in c.items() if k[0] not in lineage}),
                lineage=summary({k: v for k, v in c.items() if k[0] in lineage}),
                static_nodes=node_count(tree), active_branch_nodes=active_nodes(tree),
                base_active_branch_nodes=active_nodes(baseline_tree), node_switches=None,
                win_rate_ci90=interval({k: int(r["tag"] == "W") for k, r in c.items()}, boot))


def verdict(report, heldout=False, release=False, headon=False, tracker=False):
    p, c, b = report["paired"], report["candidate_summary"], report["base_summary"]
    failures = []
    if not p["complete"]:
        return ["incomplete expected matchup coverage"]
    if p["delta_points"] <= 0:
        failures.append("paired points improvement is not positive")
    if not all(v["pass_guard"] for v in p["cells"].values()):
        failures.append("energy-cell one-SE guard")
    if heldout and (not tracker or headon) and p["points_ci90"][0] <= 0:
        failures.append("90% paired points lower bound is not positive")
    if heldout:
        if c["win_rate"] <= .90:
            failures.append("held-out win rate does not exceed 90%")
    if heldout and not tracker:
        if p["delta_own_hp"] <= 0:
            failures.append("surviving HP did not improve")
        if p["delta_mutual_win_time"] is None or p["delta_mutual_win_time"] >= 0:
            failures.append("matched win time did not improve")
    if release:
        if c["kills"] < b["kills"]:
            failures.append("fewer kill wins")
        if c["no_contact"] > b["no_contact"]:
            failures.append("more no-contact games")
    return failures


def rank(reports):
    eligible = [r for r in reports if not verdict(r)]
    return sorted(eligible, key=lambda r: (-r["paired"]["delta_points"],
                  -r["candidate_summary"]["kills"], -r["candidate_summary"]["hp_diff"], r["candidate"]))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out")
    a = ap.parse_args()
    rows, stale, legacy = freshrows.load(["lab/results/b2b_st2.jsonl"], scenario="back_to_back")
    reports = [evaluate(rows, c, "lab/archetypes/b2b_fun.txt", "lab/seeds/b2b_dev8.txt") for c in CANDIDATES]
    data = dict(current_rows=len(rows), stale_rows=stale, legacy_rows=legacy, reports=reports,
                selection_ready=all(r["paired"]["complete"] for r in reports),
                ranking=[r["candidate"] for r in rank(reports)],
                note="Development data only. >90% is required independently on validation and release; node switches are unmeasured.")
    if a.out:
        Path(a.out).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    for r in reports:
        c, p = r["candidate_summary"], r["paired"]
        print(f"{Path(r['candidate']).stem}: {c['n']}/{r['expected']} "
              f"W={c['win_rate']} ownHP={c['own_hp']} win_s={c['win_time_median']} "
              f"paired_dPts={p['delta_points']} dHP={p['delta_own_hp']} "
              f"matched_dWinS={p['delta_mutual_win_time']} nodes={r['static_nodes']}")
    print("Selection ready:", data["selection_ready"])


if __name__ == "__main__":
    main()
