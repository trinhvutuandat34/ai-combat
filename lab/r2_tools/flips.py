"""paired flips of candidate vs ApexV18 on a league JSONL: flips.py OUT.jsonl CAND [--base SUBMIT_apex_v18]"""
import json, sys
from basealias import base_stems, lookup
out, cand = sys.argv[1], sys.argv[2]
base = sys.argv[sys.argv.index("--base") + 1] if "--base" in sys.argv else "SUBMIT_apex_v18"
stems = base_stems(base)
R = {}
for line in open(out, encoding="utf-8"):
    try:
        r = json.loads(line)
    except ValueError:
        continue
    stem = r["cand"].replace("\\", "/").split("/")[-1].rsplit(".", 1)[0]
    R[(stem, r["opponent"], r["seed"], r["side"], r.get("scenario"))] = r
g = l = nobase = 0
for (stem, o, s, sd, sc), r in sorted(R.items()):
    if stem != cand:
        continue
    b = lookup(R, stems, o, s, sd, sc)
    if not b:
        nobase += 1
        continue
    if (b["tag"] == "W") == (r["tag"] == "W"):
        continue
    kind = "GAIN" if r["tag"] == "W" else "LOSS"
    g += kind == "GAIN"; l += kind == "LOSS"
    print(f"{kind} {o.split('/')[-1]:34s} s{s:<11} {sd:4s} base {b['tag']} {b['condition']:11s} {b['time_s']:5.0f}s "
          f"hp {b['hp_me']:3.0f}/{b['hp_opp']:3.0f} -> {r['tag']} {r['condition']:11s} {r['time_s']:5.0f}s hp {r['hp_me']:3.0f}/{r['hp_opp']:3.0f}")
print(f"gains {g} losses {l}" + (f"  ({nobase} candidate games have no baseline row)" if nobase else ""))
