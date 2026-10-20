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
    return 0 if not diff and not missing and common else 1


if __name__ == "__main__":
    sys.exit(main())
