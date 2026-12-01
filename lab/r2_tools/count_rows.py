"""print how many FRESH, unique result rows each named candidate has in a league JSONL:

  count_rows.py OUT.jsonl NAME [NAME ...] [--min=N] [--cells=FILE]

Rows are filtered like league.py does (current YAML hashes and engine fingerprint, lab/env_equiv.txt), counted once
per game, and with --cells only games of that cell file count. Exit 0 when every NAME has at least N rows."""
import json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import league  # noqa: E402

opts = {k: v for k, _, v in (x[2:].partition("=") for x in sys.argv[1:] if x.startswith("--"))}
args = [x for x in sys.argv[1:] if not x.startswith("--")]
need = int(opts.get("min", "0"))
out, names = os.path.abspath(args[0]), args[1:]
cells = set(league.read_cells(opts["cells"])) if opts.get("cells") else None
rows = []
for line in open(out, encoding="utf-8"):
    try:
        r = json.loads(line)
    except ValueError:
        continue
    if not r.get("failed") and league.short(r.get("cand", "")) in names:
        rows.append(r)
os.chdir(league.ROOT)   # row paths are repo-relative
fresh, _, _ = league.fresh_rows(rows, league.HashView(league.Files()), league.env_fingerprint())
keys = {k: set() for k in names}
for r in fresh:
    c = (r["opponent"], int(r["seed"]), r["side"], league.scen(r))
    if cells is None or c in cells:
        keys[league.short(r["cand"])].add(c)
print(" ".join(f"{k}={len(v)}" for k, v in keys.items()))
sys.exit(0 if all(len(v) >= need for v in keys.values()) else 1)
