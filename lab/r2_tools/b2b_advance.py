"""Continue the frozen campaign after chain146 releases its mutex; fail closed at every gate.

Run through chain147.ps1, not concurrently with another league writer.
Reports and all simulations are checkpointed. No commit or automatic promotion of a failed candidate.
"""
from __future__ import annotations

import hashlib
import copy
import json
import os
from pathlib import Path
import subprocess
import sys

import b2b_objectives as obj
import battery
import envregr
import freshrows
import league
import yaml

ROOT = Path(__file__).resolve().parents[2]
STATE = ROOT / "lab/results/b2b_advance.json"
FROZEN = None


def freeze_inputs():
    global FROZEN
    paths = {"metadata.json", obj.BASE, battery.CELLS, *obj.CANDIDATES,
             "lab/r2_tools/b2b_advance.py", "lab/r2_tools/b2b_objectives.py",
             "lab/league.py", "lab/league_scan.py", "lab/r2_tools/freshrows.py"}
    if Path("lab/env_equiv.txt").exists():
        paths.add("lab/env_equiv.txt")
    for opps, seeds in (
        ("b2b_fun", "b2b_dev8"), ("b2b_vlad", "b2b_val8"), ("b2b_gate", "b2b_test8"),
        ("tt_test", "b2b_test8"), ("bf_fun", "bf_fun4"), ("perch", "perch_screen10")):
        opath, spath = f"lab/archetypes/{opps}.txt", f"lab/seeds/{seeds}.txt"
        paths.update((opath, spath))
        paths.update(o for o, _ in obj.entries(opath))
    paths.update(o for o, _, _ in battery.read_battery())
    FROZEN = (league.env_fingerprint(), {p: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in paths})


def guard():
    if FROZEN is None:
        return
    env, hashes = FROZEN
    if league.env_fingerprint() != env:
        raise RuntimeError("engine or scoring environment changed during campaign")
    for path, digest in hashes.items():
        if hashlib.sha256(Path(path).read_bytes()).hexdigest() != digest:
            raise RuntimeError(f"frozen campaign input changed: {path}")


def write_state(**data):
    data["env_hash"] = league.env_fingerprint()
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    tmp.replace(STATE)
    print(data.get("status"), data.get("failures", ""), flush=True)


def run(*args):
    guard()
    print("RUN", *args, flush=True)
    subprocess.run([sys.executable, *args], cwd=ROOT, check=True,
                   env=dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8"))
    guard()


def smoke(cand):
    """Real replays and sampled node transitions, separate from win-rate evidence."""
    import league_scan
    reports = []
    for agent in (obj.BASE, cand):
        for cell in range(4):
            replay = f"lab/results/b2b_smoke_{Path(agent).stem}_c{cell}.acmi"
            run("scripts/run_match.py", "--blue", agent, "--red", obj.BASE,
                "--scenario", "back_to_back", "--seed", str(cell), "--acmi", replay)
            if not Path(replay).is_file() or Path(replay).stat().st_size == 0:
                raise RuntimeError(f"missing replay: {replay}")
            data = league_scan.read(replay, me_color="Blue", dt=.1)
            if not data["result"] or len(data["t"]) < 3 or data["t"][-1] <= 0:
                raise RuntimeError(f"invalid or truncated replay: {replay}")
            nodes = [s["node"] for s in data["me"]]
            switches = sum(a != b for a, b in zip(nodes, nodes[1:]))
            reports.append(dict(agent=agent, cell=cell, replay=replay, result=data["result"],
                sampled_switches=switches, switches_per_sim_second=switches / data["t"][-1],
                sample_interval_s=.1, note="10 Hz sampled transitions; not CPU cost or a held-out win-rate test"))
    Path("lab/results/b2b_node_diagnostics.json").write_text(json.dumps(reports, indent=2) + "\n", encoding="utf-8")


def play(out, opps, seeds, agents, scenario="back_to_back", both=False):
    args = ["lab/league.py", "--fast", "--out", out, "--opps", opps, "--seeds", seeds,
            "--scenario", scenario, "--workers", "8"]
    run(*args, *(["--both"] if both else []), *agents)


def check_regression(out, opps, seeds, cand, scenario, both=False):
    play(out, opps, seeds, [obj.BASE, cand], scenario, both)
    rows, _, _ = freshrows.load([out], scenario=scenario)
    want = obj.expected(opps, seeds, both)
    a, b = obj.games(rows, cand, want), obj.games(rows, obj.BASE, want)
    if set(a) != set(b) or set(a) != want:
        raise RuntimeError(f"incomplete {scenario} regression")
    if any(envregr.outcome(a[k]) != envregr.outcome(b[k]) for k in want):
        raise RuntimeError(f"{scenario} differs from ApexV23")
    return len(want)


def heldout(stage, cand, opps, seeds, *, tracker=False, headon=False):
    out = f"lab/results/b2b_{stage}.jsonl"
    play(out, opps, seeds, [obj.BASE, cand], both=tracker)
    rows, stale, legacy = freshrows.load([out], scenario="back_to_back")
    report = obj.evaluate(rows, cand, opps, seeds, both=tracker)
    failures = obj.verdict(report, heldout=True, release=stage == "gate",
                           tracker=tracker, headon=headon)
    Path(f"lab/results/b2b_{stage}_objectives.json").write_text(
        json.dumps(dict(report=report, stale=stale, legacy=legacy, failures=failures), indent=2) + "\n",
        encoding="utf-8")
    write_state(status=f"{stage}_failed" if failures else f"{stage}_passed", candidate=cand,
                failures=failures, report=report)
    return not failures


def main():
    os.chdir(ROOT)
    os.environ.pop("AICOMBAT_WEZ_SCHEDULE", None)
    freeze_inputs()
    rows, _, _ = freshrows.load(["lab/results/b2b_st2.jsonl"], scenario="back_to_back")
    reports = [obj.evaluate(rows, c, "lab/archetypes/b2b_fun.txt", "lab/seeds/b2b_dev8.txt")
               for c in obj.CANDIDATES]
    if not all(r["paired"]["complete"] for r in reports):
        write_state(status="stage2_incomplete", failures=["finish chain146 before advancing"])
        return 1
    ranked = obj.rank(reports)
    if not ranked:
        write_state(status="no_eligible_candidate", failures=["no complete candidate passes development gates"])
        return 1
    winner = ranked[0]["candidate"]
    # Freeze the final display name BEFORE held-out evaluation, so exported bytes are the tested bytes.
    source = Path(winner).read_bytes()
    tree = yaml.safe_load(source)
    fallback = copy.deepcopy(tree)
    fallback["selector"] = fallback["selector"][1:]
    fallback.pop("agent_name", None)
    incumbent = yaml.safe_load(Path(obj.BASE).read_bytes())
    incumbent.pop("agent_name", None)
    if fallback != incumbent:
        raise RuntimeError("candidate fallback differs structurally from ApexV23")
    tree["agent_name"] = "ApexV24"
    staged = "my_agents/_sweep/r4/apex_v24_release.yaml"
    content = yaml.safe_dump(tree, sort_keys=False, allow_unicode=True).encode("utf-8")
    if Path(staged).exists() and Path(staged).read_bytes() != content:
        raise RuntimeError("existing staged release differs; refusing to reuse its held-out campaign")
    Path(staged).write_bytes(content)
    FROZEN[1][staged] = hashlib.sha256(content).hexdigest()
    sha = hashlib.sha256(content).hexdigest()
    write_state(status="validation_starting", candidate=staged, source=winner,
                source_sha256=hashlib.sha256(source).hexdigest(), release_sha256=sha,
                development=ranked[0])
    run("tools/selfcheck.py")
    run("tools/validate_agent.py", staged)
    smoke(staged)
    # Selected candidate only; a failure consumes this validation attempt, not a cue to test runners-up.
    if not heldout("val", staged, "lab/archetypes/b2b_vlad.txt", "lab/seeds/b2b_val8.txt"):
        return 1
    if not heldout("gate", staged, "lab/archetypes/b2b_gate.txt", "lab/seeds/b2b_test8.txt"):
        return 1
    headon = Path(winner).stem in {"bb_hoban", "bb_hobl", "bb_horeg", "bb_t3ban"}
    if not heldout("tt_gate", staged, "lab/archetypes/tt_test.txt", "lab/seeds/b2b_test8.txt",
                   tracker=True, headon=headon):
        return 1
    # Structural complexity is reported; no tree pruning without behavior-level regression evidence.
    counts = {}
    counts["butterfly"] = check_regression("lab/results/b2b_v24_butterfly.jsonl",
        "lab/archetypes/bf_fun.txt", "lab/seeds/bf_fun4.txt", staged, "butterfly")
    counts["neutral_duel"] = check_regression("lab/results/b2b_v24_neutral.jsonl",
        "lab/archetypes/perch.txt", "lab/seeds/perch_screen10.txt", staged, "neutral_duel", True)
    if counts != {"butterfly": 304, "neutral_duel": 620}:
        raise RuntimeError(f"regression specifications changed: {counts}")
    paths = []
    for agent in (obj.BASE, staged):
        tag = "b2b_v24_battery_" + Path(agent).stem
        run("lab/r2_tools/battery.py", agent, tag, "--workers", "8")
        path = Path(f"lab/results/{tag}.json")
        prov = json.loads(path.with_suffix(".prov.json").read_text(encoding="utf-8"))
        if prov != battery.stamp(agent):
            raise RuntimeError("battery provenance changed")
        paths.append(path)
    for path in paths:
        if len(json.loads(path.read_text(encoding="utf-8"))["rows"]) != 40:
            raise RuntimeError("battery has missing or duplicate rows")
    a, b = [envregr.battery(p) for p in paths]
    want = battery.read_battery()
    if len(a) != 40 or set(a) != set(b) or {(o, sc, s) for o, sc, s, _ in a} != want:
        raise RuntimeError("battery coverage mismatch")
    if any(envregr.outcome(a[k]) != envregr.outcome(b[k]) or a[k]["condition"] == "error" for k in a):
        raise RuntimeError("battery differs from ApexV23")
    if Path(staged).read_bytes() != content or Path(winner).read_bytes() != source:
        raise RuntimeError("candidate changed during campaign")
    target = Path("my_agents/SUBMIT_apex_v24.yaml")
    guard()
    # Exclusive creation: never overwrite an existing submission.
    if target.exists():
        if target.read_bytes() != content:
            raise RuntimeError("existing V24 differs; refusing overwrite")
    else:
        with target.open("xb") as f:
            f.write(content)
    write_state(status="released", candidate=str(target), source=winner, sha256=sha,
                regression_games=counts | {"battery": 40},
                metrics="lab/results/b2b_gate_objectives.json")
    return 0


def preflight():
    """Validate the actual campaign inputs without consuming validation or release games."""
    from aircombat.engine.factory import load_policy
    os.chdir(ROOT)
    freeze_inputs()
    incumbent = yaml.safe_load(Path(obj.BASE).read_bytes())
    incumbent.pop("agent_name", None)
    for cand in obj.CANDIDATES:
        tree = yaml.safe_load(Path(cand).read_bytes())
        fallback = copy.deepcopy(tree)
        fallback["selector"] = fallback["selector"][1:]
        fallback.pop("agent_name", None)
        if fallback != incumbent:
            raise RuntimeError(f"{cand}: fallback differs from ApexV23")
        load_policy(cand)
        print(f"{cand}: valid; active nodes {obj.active_nodes(tree)}, "
              f"baseline active nodes {obj.active_nodes(incumbent)}; fallback identical", flush=True)
    guard()
    print("PREFLIGHT PASS", flush=True)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(preflight() if sys.argv[1:] == ["--preflight"] else main())
    except Exception as exc:
        write_state(status="error", failures=[f"{type(exc).__name__}: {exc}"])
        raise
