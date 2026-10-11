"""Run the lab training-centre battery for one agent and stamp its provenance next to the result.

  python lab/r2_tools/battery.py AGENT.yaml TAG [--workers 8]
-> lab/results/<TAG>.json (lab/arena.py) + lab/results/<TAG>.prov.json: agent content hash (identical before and
after the run, else exit 1), opponent hashes, cells-file hash and the environment fingerprint (league.py), so
battcheck.py can refuse a result that no longer matches the files. arena.py itself is not changed: it is part of
the environment fingerprint, and editing it would mark every stored lab result stale.
"""
import argparse
import json
import os
import subprocess
import sys

import freshrows  # noqa: F401  (puts lab/ on sys.path)
import league

CELLS = "lab/battery_v340d.txt"


def read_battery(cells=CELLS):
    """'opponent scenario seed' lines ('#' comments) -> {(opponent, scenario, seed)} (arena.py --cells format)."""
    out = set()
    for body, _ in league.read_list(cells):
        f = body.split()
        if len(f) != 3:
            raise ValueError(f"{cells}: bad battery line {body!r} (want: opponent scenario seed)")
        out.add((f[0].replace(chr(92), "/"), f[1], int(f[2])))
    return out


def stamp(agent, cells=CELLS):
    files = league.Files()
    return dict(agent=agent.replace(chr(92), "/"), agent_hash=files.hash(agent), cells=cells,
                cells_hash=files.hash(cells), env=league.env_fingerprint(),
                opp_hashes={o: files.hash(o) for o in sorted({c[0] for c in read_battery(cells)})})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("agent"); ap.add_argument("tag"); ap.add_argument("--workers", default="8")
    a = ap.parse_args()
    before = stamp(a.agent)
    subprocess.run([sys.executable, "lab/arena.py", "--agent", a.agent, "--cells", CELLS, "--tag", a.tag,
                    "--workers", a.workers], check=True)
    if stamp(a.agent) != before:
        sys.exit(f"{a.agent} or the environment changed during the battery run: result not stamped")
    with open(os.path.join("lab", "results", a.tag + ".prov.json"), "w", encoding="utf-8") as f:
        json.dump(before, f, indent=1)


if __name__ == "__main__":
    main()
