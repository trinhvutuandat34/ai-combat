"""Dump one perch game at 4 Hz around the WEZ exchanges: range, ATA/AA/HCA, node, G, HP for both jets.

  python lab/r2_tools/wezdump.py BLUE.yaml RED.yaml --seed N [--t0 0 --t1 300] [--wez]   (--wez: only rows where either is inside 4,000 ft)
"""
import argparse, contextlib, io, os, re, sys, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "lab"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("blue"); ap.add_argument("red")
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--scenario", default="perch_offense")
    ap.add_argument("--t0", type=float, default=0.0); ap.add_argument("--t1", type=float, default=300.0)
    ap.add_argument("--wez", action="store_true"); ap.add_argument("--every", type=float, default=0.25)
    a = ap.parse_args()
    import aircombat.engine.match as M
    from aircombat.engine.factory import load_policy, make_pilot
    from aircombat.engine.scenarios import initial_conditions, wez_profile
    M.auto_debrief = lambda *x, **k: None
    ic = initial_conditions(a.scenario, seed=a.seed)
    blue = make_pilot("Blue", ic["blue"], *load_policy(os.path.join(ROOT, a.blue)))
    red = make_pilot("Red", ic["red"], *load_policy(os.path.join(ROOT, a.red)))
    acmi = os.path.join(tempfile.gettempdir(), f"wezdump_{os.getpid()}.acmi")
    with contextlib.redirect_stdout(io.StringIO()):
        res = M.Match(blue, red, duration_s=300.0, acmi_path=acmi, progress=False, wall_limit_s=1e6, log_hz=4.0,
                      wez=wez_profile(a.scenario)).run()
    t, cur, rows = 0.0, {}, []
    for line in open(acmi, encoding="utf-8", errors="replace"):
        line = line.rstrip("\n")
        if line.startswith("#"):
            if len(cur) == 2:
                rows.append((t, {k: dict(v) for k, v in cur.items()}))
            t = float(line[1:]); continue
        m = re.match(r"^(100|200),([A-Za-z0-9]+)=(.*)$", line)
        if m:
            cur.setdefault(m.group(1), {})[m.group(2)] = m.group(3)
    os.remove(acmi)
    last = -1.0
    for t, o in rows:
        if t < a.t0 or t > a.t1 or t - last < a.every - 1e-6:
            continue
        b, r = o.get("100", {}), o.get("200", {})
        try:
            rng = float(b.get("Distance", "nan"))
        except ValueError:
            rng = float("nan")
        if a.wez and not rng < 4000:
            continue
        last = t
        def f(d):
            T = d.get("T", "").split("|")
            alt = float(T[2]) * 3.2808 if len(T) > 2 and T[2] else float("nan")
            node = re.search(r"node=(\S+)", d.get("L1", ""))
            return (f"alt {alt:6.0f} kt {float(d.get('CAS', 'nan')) * 1.9438:4.0f} ata {float(d.get('ATA', 'nan')):5.1f} "
                    f"aa {float(d.get('AA', 'nan')):5.1f} rl {float(T[3]) if len(T) > 3 and T[3] else float('nan'):6.1f} "
                    f"pt {float(T[4]) if len(T) > 4 and T[4] else float('nan'):5.1f} nz {float(d.get('Nz', 'nan')):4.1f} "
                    f"hp {float(d.get('Health', 'nan')):5.1f} {'W' if d.get('InWEZ') == 'True' else ' '} "
                    f"{(node.group(1) if node else '')[:15]:15s}")
        print(f"t {t:6.2f} r {rng:6.0f} hca {float(b.get('HCA', 'nan')):5.1f} clo {float(b.get('ClosureRate', 'nan')):5.0f} | B {f(b)}| R {f(r)}")
    print(f"result: {res.condition} winner={res.winner} t={res.time_s:.1f} hp blue {res.hp_blue:.1f} red {res.hp_red:.1f}")


if __name__ == "__main__":
    main()
