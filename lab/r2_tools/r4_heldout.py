"""One-shot R4 held-out gauntlet for a single frozen candidate vs ApexV23 (fail-closed, in order).

python lab/r2_tools/r4_heldout.py my_agents/scrim_r4/r4_c7nlf8.yaml
Reuses b2b_objectives.evaluate/verdict; writes lab/results/r4h_<stage>.jsonl and r4h_state.json.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import b2b_objectives as obj  # noqa: E402
import freshrows  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
STATE = ROOT / "lab/results/r4h_state.json"
STAGES = (("val", "b2b_vlad", "b2b_val8", False),
          ("gate", "b2b_gate", "b2b_test8", False),
          ("tt_gate", "tt_test", "b2b_test8", True))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main(cand):
    os.chdir(ROOT)
    os.environ.pop("AICOMBAT_WEZ_SCHEDULE", None)
    frozen = {p: sha(p) for p in (cand, obj.BASE)}
    state = dict(candidate=cand, sha256=frozen[cand], stages={})
    for stage, opps, seeds, both in STAGES:
        opps, seeds = f"lab/archetypes/{opps}.txt", f"lab/seeds/{seeds}.txt"
        out = f"lab/results/r4h_{stage}.jsonl"
        subprocess.run([sys.executable, "lab/league.py", "--fast", "--out", out, "--opps", opps,
                        "--seeds", seeds, "--scenario", "back_to_back", "--workers", "8",
                        *(["--both"] if both else []), obj.BASE, cand],
                       check=True, env=dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8"))
        if any(sha(p) != d for p, d in frozen.items()):
            raise RuntimeError("candidate or base changed during held-out run")
        rows, stale, legacy = freshrows.load([out], scenario="back_to_back")
        report = obj.evaluate(rows, cand, opps, seeds, both=both)
        failures = obj.verdict(report, heldout=True, release=stage == "gate", tracker=both)
        state["stages"][stage] = dict(failures=failures, stale=stale, legacy=legacy, report=report)
        state["status"] = f"{stage}_failed" if failures else f"{stage}_passed"
        STATE.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
        print(stage, "FAIL" if failures else "PASS", failures, flush=True)
        if failures:  # ponytail: fail-closed, later held-out sets stay unseen
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
