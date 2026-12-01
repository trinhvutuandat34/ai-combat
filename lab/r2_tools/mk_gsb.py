"""GSB: b2b pass-2 stable gun law only when the aim error is LARGE (lab/FINALS_PLAN.md 11-27 "GSB"; design).
  python lab/r2_tools/mk_gsb.py  -> my_agents/_sweep/finals/gsb/*.yaml (validated)

11-25 B2C-gs bench (closed): the stable twin before gun_track was bimodal - big gains where base pass-2 ATA was ~20 deg
(gun_track not nulling a large error: 20.8 -> 3.5, 21.0 -> 3.7, 24.6 -> 4.5), big losses where it was small (6.6 ->
25.4, 1.9 -> 13.2). GSB = blo_15 with mk_b2c's gs node in every b2b cell (top children 0-3) PLUS a large-error gate
inverter(in_gun_envelope(3,950 ft, A deg)) = our ATA > A. Hypothesis is post hoc -> only fresh files / cells decide.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mk_b2c

mk_b2c.SRC = "my_agents/_checkpoints/blo_15.yaml"
mk_b2c.OUT = "my_agents/_sweep/finals/gsb"
_edit = mk_b2c.edit


def edit(st, e):
    if e.startswith("gsb"):
        _edit(st, "gs")
        seq = st[mk_b2c.find(st, "gun_stable2")]["sequence"]
        seq.insert(len(seq) - 1, {"inverter": {"condition": {"name": "in_gun_envelope", "range_ft": 3950,
                                                             "ata_deg": float(e[3:])}}})
    else:
        _edit(st, e)


mk_b2c.edit = edit

if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    for a in (12, 15):
        print(mk_b2c.build(f"gsb{a}", [f"gsb{a}"]))
