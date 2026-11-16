"""Dump every logged ACMI property of both jets around a time window of one local game (study of head-on nose
precision: is the residual ATA the AoA offset, roll lag, or LOS-rate lag?).
  python lab/r2_tools/hoprobe.py BLUE.yaml RED.yaml --seed N [--scenario back_to_back] [--t0 12 --t1 20] [--every 0.25]
"""
import argparse, contextlib, io, os, re, sys, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)


def run(blue, red, seed, scenario, hz=20.0):
    import aircombat.engine.match as M
    from aircombat.engine.factory import load_policy, make_pilot
    from aircombat.engine.scenarios import initial_conditions, wez_profile
    M.auto_debrief = lambda *x, **k: None
    ic = initial_conditions(scenario, seed=seed)
    b = make_pilot("Blue", ic["blue"], *load_policy(os.path.join(ROOT, blue)))
    r = make_pilot("Red", ic["red"], *load_policy(os.path.join(ROOT, red)))
    acmi = os.path.join(tempfile.gettempdir(), f"hoprobe_{os.getpid()}.acmi")
    with contextlib.redirect_stdout(io.StringIO()):
        res = M.Match(b, r, duration_s=300.0, acmi_path=acmi, progress=False, wall_limit_s=1e6, log_hz=hz,
                      wez=wez_profile(scenario)).run()
    t, cur, rows = 0.0, {}, []
    for line in open(acmi, encoding="utf-8", errors="replace"):
        line = line.rstrip("\n")
        if line.startswith("#"):
            if len(cur) == 2:
                rows.append((t, {k: dict(v) for k, v in cur.items()}))
            t = float(line[1:]); continue
        m = re.match(r"^(\w+),(.*)$", line)
        if m and m.group(1) in ("100", "200"):
            d = cur.setdefault(m.group(1), {})
            for kv in m.group(2).split(","):
                k, _, v = kv.partition("=")
                d[k] = v
    os.remove(acmi)
    return res, rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("blue"); ap.add_argument("red")
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--scenario", default="back_to_back")
    ap.add_argument("--t0", type=float, default=0.0); ap.add_argument("--t1", type=float, default=300.0)
    ap.add_argument("--every", type=float, default=0.25)
    ap.add_argument("--keys", default=None, help="comma list of properties (default: print the key list once)")
    a = ap.parse_args()
    res, rows = run(a.blue, a.red, a.seed, a.scenario)
    print(res if not hasattr(res, "__dict__") else {k: v for k, v in vars(res).items() if not k.startswith("_")})
    if not a.keys:
        print(sorted(rows[-1][1]["100"].keys()))
        return
    keys = a.keys.split(",")
    nxt = a.t0
    for t, st in rows:
        if t < nxt - 1e-9 or t > a.t1:
            continue
        nxt = t + a.every
        print(f"{t:6.2f} " + " | ".join(" ".join(f"{k}={val(st[o], k)}" for k in keys) for o in ("100", "200")))


def val(d, k):
    """derived keys: alt (ft), roll / pitch (deg) from T=lon|lat|alt|roll|pitch|yaw; kcas from CAS (m/s); node from
    L1; anything else = the raw property, cut to 7 chars."""
    T = d.get("T", "").split("|")
    if k in ("alt", "roll", "pitch") and len(T) >= 6:
        v = float(T[{"alt": 2, "roll": 3, "pitch": 4}[k]] or 0)
        return f"{v * 3.28084:6.0f}" if k == "alt" else f"{v:+5.0f}"
    if k == "kcas" and d.get("CAS"):
        return f"{float(d['CAS']) * 1.94384:4.0f}"
    if k in ("node", "gmode"):
        src = d.get("L1" if k == "node" else "L2", "")
        m = re.search(("node=" if k == "node" else "gmode=") + r"(\S+)", src)
        return (m.group(1) if m else "?")[:14]
    return d.get(k, "?")[:7]


if __name__ == "__main__":
    main()
