"""One perch game with a coarse time series of both jets (altitude, KCAS, pitch, Nz, throttle, range, node) and fuel.

  python lab/r2_trace.py BLUE.yaml RED.yaml [--seed N] [--scenario perch_offense] [--every 10]

Blue attacks in perch_offense. Used to confirm SDK v3.8.0 behaviour of `extend` / `rundown` (vertical path, speed,
fuel) before changing the agent. ACMI units: altitude m, CAS m/s (docs/ACMI_MESSAGES.md).
"""
from __future__ import annotations

import argparse
import contextlib
import io
import os
import re
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "lab"))

FIELDS = ("T", "CAS", "Nz", "Throttle", "Distance", "L1", "Health")


def parse(path, every):
    cur, t, last, rows = {}, 0.0, -1, []
    for line in open(path, encoding="utf-8", errors="replace"):
        if line.startswith("#"):
            t = float(line[1:])
            continue
        m = re.match(r"^([0-9a-f]+),(.*)", line)
        if not m:
            continue
        d = cur.setdefault(m.group(1), {})
        for k in FIELDS:
            mm = re.search(r"(?:^|,)" + k + r"=((?:\\,|[^,])*)", m.group(2))
            if mm:
                d[k] = mm.group(1)
        slot = int(t // every)
        if slot != last and len([o for o in cur if "CAS" in cur[o]]) >= 2:
            last = slot
            rows.append((t, {o: dict(v) for o, v in cur.items() if "CAS" in v}))
    return rows


def fmt(d):
    p = d.get("T", "").split("|")
    alt = float(p[2]) * 3.2808 if len(p) > 2 and p[2] else float("nan")
    pitch = p[4] if len(p) > 4 else "?"
    node = re.search(r"node=(\S+)", d.get("L1", ""))
    return (f"alt {alt:6.0f} kt {float(d['CAS']) * 1.9438:4.0f} pit {pitch:>5s} nz {float(d.get('Nz', 'nan')):4.1f} "
            f"thr {d.get('Throttle', '?')[:4]:>4s} hp {float(d.get('Health', 'nan')):5.1f} "
            f"{node.group(1) if node else '':16s}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("blue")
    ap.add_argument("red")
    ap.add_argument("--seed", type=int, default=2212468480)
    ap.add_argument("--scenario", default="perch_offense")
    ap.add_argument("--every", type=float, default=10.0)
    a = ap.parse_args()
    import aircombat.engine.match as M
    from aircombat.engine.factory import load_policy, make_pilot
    from aircombat.engine.scenarios import initial_conditions, wez_profile
    import arena
    M.auto_debrief = lambda *x, **k: None
    ic = initial_conditions(a.scenario, seed=a.seed)
    blue = make_pilot("Blue", ic["blue"], *load_policy(os.path.join(ROOT, a.blue)))
    red = make_pilot("Red", ic["red"], *load_policy(os.path.join(ROOT, a.red)))
    acmi = os.path.join(tempfile.gettempdir(), f"r2_trace_{os.getpid()}.acmi")
    with contextlib.redirect_stdout(io.StringIO()):
        res = M.Match(blue, red, duration_s=300.0, acmi_path=acmi, progress=False, wall_limit_s=1e6,
                      log_hz=4.0, wez=wez_profile(a.scenario)).run()
    for t, objs in parse(acmi, a.every):
        ids = sorted(objs)
        rng = objs[ids[0]].get("Distance", "nan")
        print(f"t {t:5.0f} rng {float(rng):7.0f} | B {fmt(objs[ids[0]])}| R {fmt(objs[ids[1]])}")
    os.remove(acmi)
    tag, _, hb, hr = arena.score(res.condition, res.winner, res.hp_blue, res.hp_red, "blue")
    fuel = {n: p.plant.fdm["propulsion/total-fuel-lbs"] for n, p in (("blue", blue), ("red", red))}
    print(f"result (blue view): {tag} {res.condition} t={res.time_s:.1f}s HP {hb:.1f}:{hr:.1f}  "
          f"fuel left lb blue {fuel['blue']:.0f} red {fuel['red']:.0f} (start 4370)")


if __name__ == "__main__":
    main()
