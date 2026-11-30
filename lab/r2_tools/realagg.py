"""Aggregate lab/r2_tools/realscan.py rows: per scenario / role outcomes, loss classes, loss opponents.

  python -I lab/r2_tools/realagg.py ROWS.jsonl [--dir-prefix acmi_r] [--scrim]
Stage-1 rows = our games in the round folders minus live-stage days (20261013, 20261029, 20261117_10/12 live files
are kept only when we fly). --scrim: rows from scrim folders instead.
"""
import argparse, collections as C, json

LIVE_DAYS = ("20261013", "20261029")


def cls(r):
    if r["tag"] != "L":
        return r["tag"]
    if r["cond"] in ("hard_deck", "stall"):
        return "L_" + r["cond"]
    if r["cond"] == "timeout":
        return "L_timeout"
    return "L_hitfirst" if r["first"] and r["first"][1] == "me" else "L_hitlater"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rows")
    ap.add_argument("--scrim", action="store_true")
    a = ap.parse_args()
    R = [json.loads(l) for l in open(a.rows, encoding="utf-8")]
    if a.scrim:
        S = [r for r in R if r["ours"] and not r["dir"].startswith("acmi_r")]
    else:
        S = [r for r in R if r["ours"] and r["dir"].startswith("acmi_r") and r["file"][:8] not in LIVE_DAYS]
    for scen in ("neutral_duel", "perch_offense", "butterfly", "back_to_back"):
        X = [r for r in S if r["scen"] == scen]
        if not X:
            continue
        print(f"\n== {scen} n={len(X)} {dict(C.Counter(r['tag'] for r in X))}")
        print("  loss class", dict(C.Counter(cls(r) for r in X if r["tag"] == "L")))
        print("  first hit by us in", f"{sum(1 for r in X if r['first'] and r['first'][1] == 'opp')}/{len(X)}",
              " W by kill", sum(1 for r in X if r["tag"] == "W" and r["cond"] == "health_zero"),
              " W by timeout", sum(1 for r in X if r["tag"] == "W" and r["cond"] == "timeout"),
              " W other", sum(1 for r in X if r["tag"] == "W" and r["cond"] not in ("health_zero", "timeout")))
        for role in sorted({r["role"] for r in X}):
            Y = [r for r in X if r["role"] == role]
            hpd = sum(r["hp"][0] - r["hp"][1] for r in Y) / len(Y)
            hpw = [r["hp"][0] for r in Y if r["tag"] == "W"]
            tw = sorted(r["t_end"] for r in Y if r["tag"] == "W")
            print(f"  {role:6s} n={len(Y):3d} {dict(C.Counter(r['tag'] for r in Y))} HPd {hpd:+6.1f}"
                  f"  ownHP-in-wins {sum(hpw) / max(len(hpw), 1):5.1f}  win-t med {tw[len(tw) // 2] if tw else 0:5.1f}s"
                  f"  loss cls {dict(C.Counter(cls(r) for r in Y if r['tag'] == 'L'))}")
        print("  loss opps", C.Counter(r["opp"] for r in X if r["tag"] == "L").most_common(14))


if __name__ == "__main__":
    main()
