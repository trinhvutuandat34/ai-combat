"""pgeo pass scan over real replays: python pgreal.py OUT.jsonl FILE.acmi ..."""
import json, os, re, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), "lab", "lab/r2_tools"]
import acmi_parse as ap
import pgeo
out = open(sys.argv[1], "w", encoding="utf-8")
for path in sys.argv[2:]:
    mine = ap.own_color(path)
    meta, fr = ap.load(path)
    b = os.path.basename(path)
    sc = next(s for s in ("perch_offense", "perch_defense", "back_to_back", "butterfly", "neutral_duel", "neutral", "headon") if s in b)
    side = mine.lower()
    out.write(json.dumps(dict(opp=b, seed=0, side=side, scen=sc, cond=meta.get("result"), winner=None,
                              passes=pgeo.passes(fr))) + "\n")
