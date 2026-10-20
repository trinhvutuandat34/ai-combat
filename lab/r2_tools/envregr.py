"""Game-by-game regression of an SDK/engine drop: the same games under two environment fingerprints.

  python lab/r2_tools/envregr.py --battery OLD.json NEW.json
  python lab/r2_tools/envregr.py --rows OLD.jsonl NEW.jsonl --cand STEM --old-env HASH --new-env HASH

Compares tag, condition, HP of both sides and end time per game key (opponent, scenario, seed, side). Prints the
counts and every difference; exit 0 only when every common game is identical and nothing is missing.
"""
import argparse
import json
import sys


def key(r):
    return (r["opponent"], r.get("scenario", "neutral_duel"), int(r["seed"]), r["side"])


def outcome(r):
    return (r["tag"], r["condition"], round(r["hp_me"], 6), round(r["hp_opp"], 6), round(r["time_s"], 6))


def battery(path):
    d = json.load(open(path, encoding="utf-8"))
    return {key(r): r for r in (d if isinstance(d, list) else d["rows"])}   # lab/arena.py result: {"rows": [...], ...}


def rows(path, cand, env):
    out = {}
    for line in open(path, encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            if r["cand"].replace(chr(92), "/").split("/")[-1].rsplit(".", 1)[0] == cand and r["env_hash"] == env:
                out[key(r)] = r
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--battery", nargs=2)
    ap.add_argument("--rows", nargs=2)
    ap.add_argument("--cand")
    ap.add_argument("--old-env")
    ap.add_argument("--new-env")
    a = ap.parse_args()
    if a.battery:
        old, new = battery(a.battery[0]), battery(a.battery[1])
    else:
        old, new = rows(a.rows[0], a.cand, a.old_env), rows(a.rows[1], a.cand, a.new_env)
    common = sorted(set(old) & set(new))
    diff = [k for k in common if outcome(old[k]) != outcome(new[k])]
    print(f"old {len(old)}  new {len(new)}  common {len(common)}  identical {len(common) - len(diff)}  different {len(diff)}")
    for k in diff:
        print("  DIFF", k, outcome(old[k]), "->", outcome(new[k]))
    missing = len(set(old) ^ set(new))
    if missing:
        print(f"  {missing} games only on one side")
    # arena.py scores a crashed game as condition "error" with fixed values: two identical crashes prove nothing.
    errors = [k for k in common if "error" in (old[k]["condition"], new[k]["condition"])]
    for k in errors:
        print("  ERROR", k, old[k]["condition"], "->", new[k]["condition"])
    return 0 if not diff and not missing and not errors and common else 1


def _selftest():
    import os, tempfile
    row = dict(opponent="o.yaml", seed=1, side="blue", tag="L", hp_me=0.0, hp_opp=100.0, time_s=0.0)
    for cond, want in (("health_zero", 0), ("error", 1)):
        d = tempfile.mkdtemp()
        paths = [os.path.join(d, f"{i}.json") for i in (0, 1)]
        for p in paths:
            json.dump({"rows": [dict(row, condition=cond)]}, open(p, "w"))
        sys.argv = ["envregr", "--battery", *paths]
        assert main() == want, cond
    print("selftest ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        _selftest()
    else:
        sys.exit(main())
