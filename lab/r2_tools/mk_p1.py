"""P1B: butterfly pass-1 head-on laws for the real-path bench (lab/AUDIT_1125.md H1).
  python lab/r2_tools/mk_p1.py NAME EDIT[,EDIT]  -> my_agents/_sweep/finals/p1b/NAME.yaml (validated)
Edits on the bfly_mode subtree (top child 4) of cmb1_a5rl7 only. ho_pure is pass 1 only in practice: from 20 s the
ho_reg2 node (HCA 120, same range / closing band) sits above it.
  ns    ho_pure without mode stable (pure regulate, g_full 20)
  ld3   ho_pure pursuit lead 0.3 s     ld5  lead 0.5 s
  h7 / h8 / h9  hand-off at 7,000 / 8,000 / 9,000 ft: bf_turnin until then, ho_pure from then
  g30   (after ns) ho_pure g_full_ata_deg 30 (softer regulate)
  p9    pass-1-only h9 + ns: bf_turnin to 9,000 ft + new ho_p1 (NOT elapsed 20, 9,000-3,000 ft, pure) before ho_pure
        (side effect: at t = 0 the jets are 6.3 kft apart, so bf_turnin waits until 9 kft -> the opening 0-3 s change too)
  r8 / r9  P2H pass-2 hand-off: ho_reg2 outer range 6,500 -> 8,000 / 9,000 ft
  s4    P4c: P4b's split_down node (p4h_sd) before bf_turnin (post-pass-1 nose-low follow of a split-S)
  e10 / e12 / e14  P9E (after p9): bf_turnin 9,000 ft gate only before 10 / 12 / 14 s; cmb1's 6,000 ft from then to
        20 s (restores the post-merge turn-back that p9 removed)
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from mk_ap import subtree

SRC = "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml"
OUT = "my_agents/_sweep/finals/p1b"
BF = 4


def node(st, name):
    k = [n for n in st if n.get("sequence", [{}])[-1].get("action", {}).get("name") == name]
    assert len(k) == 1, (name, len(k))
    return k[0]["sequence"]


def cond(seq, name, inv=False):
    k = ([c["inverter"]["condition"] for c in seq if c.get("inverter", {}).get("condition", {}).get("name") == name]
         if inv else [c["condition"] for c in seq if c.get("condition", {}).get("name") == name])
    assert len(k) == 1, (name, len(k))
    return k[0]


def edit(st, e):
    ho = node(st, "ho_pure")
    a = ho[-1]["action"]
    if e == "ns":
        assert a.pop("mode") == "stable"
        a["g_full_ata_deg"] = 20
    elif e in ("ld3", "ld5"):
        a.update(pursuit="lead", lead_time_s=0.3 if e == "ld3" else 0.5)
    elif e in ("h7", "h8", "h9"):
        r = int(e[1]) * 1000
        c = cond(node(st, "bf_turnin"), "merged", inv=True)
        assert c["range_ft"] == 6000
        c["range_ft"] = r
        c = cond(ho, "merged")
        assert c["range_ft"] == 6500
        c["range_ft"] = r
    elif e == "g30":
        assert "mode" not in a
        a["g_full_ata_deg"] = 30
    elif e == "p9":
        # pass-1-only twin of h9 + ns: bf_turnin until 9,000 ft (it is already NOT elapsed 20) and a new ho_p1 node
        # (NOT elapsed 20, ho_pure's conditions widened to 9,000 ft, pure regulate) right before ho_pure, which stays
        # as in base; after 20 s the tree is base again (ho_reg2 / level_descend / press_always untouched)
        c = cond(node(st, "bf_turnin"), "merged", inv=True)
        assert c["range_ft"] == 6000
        c["range_ft"] = 9000
        k = next(i for i, n in enumerate(st) if n.get("sequence", [{}])[-1].get("action", {}).get("name") == "ho_pure")
        seq = copy.deepcopy(st[k]["sequence"])
        cond(seq, "merged")["range_ft"] = 9000
        act = seq[-1]["action"]
        assert act.pop("mode") == "stable"
        act.update(g_full_ata_deg=20, name="ho_p1")
        st.insert(k, {"sequence": [{"inverter": {"condition": {"name": "elapsed", "min_s": 20.0}}}] + seq})
    elif e in ("r8", "r9"):
        # P2H: pass-2 hand-off - ho_reg2 (elapsed >= 20, HCA >= 120, 3-6.5 kft, pure regulate) from 8,000 / 9,000 ft;
        # head-on at that range it now pre-empts level_descend (9-7 kft, aim 2,000 ft under the foe)
        c = cond(node(st, "ho_reg2"), "merged")
        assert c["range_ft"] == 6500
        c["range_ft"] = int(e[1]) * 1000
    elif e == "s4":
        # P4c = P4b p4h_sd (FINALS_PLAN 11-24 20:16, mk_p2.p4_split + is_head_on 150): right before bf_turnin, 10-20 s,
        # nose > 100 off, foe >= 300 ft below, HCA >= 150 (the split is still pure vertical) -> nose-low follow
        k = next(i for i, n in enumerate(st) if n.get("sequence", [{}])[-1].get("action", {}).get("name") == "bf_turnin")
        st.insert(k, {"sequence": [{"condition": {"name": "elapsed", "min_s": 10.0}},
                                   {"inverter": {"condition": {"name": "elapsed", "min_s": 20.0}}},
                                   {"condition": {"name": "nose_far", "ata_deg": 100}},
                                   {"condition": {"name": "foe_below", "min_ft": 300}},
                                   {"condition": {"name": "is_head_on", "hca_deg": 150}},
                                   {"action": {"pursuit": "pure", "g_burst": 1.0, "g_full_ata_deg": 20,
                                               "aim_above_ft": -3000, "name": "split_down"}}]})
    elif e in ("e10", "e12", "e14"):
        # P9E (after p9): p9's bf_turnin 9,000 ft gate also delays the POST-merge turn-back (cmb1: range > 6 kft and
        # t < 20 s -> bf_turnin at ~18 s; p9: 9 kft is reached only after 20 s -> press_always pulls vertical). Keep the
        # 9,000 ft gate before T s (pass-1 approach) and restore cmb1's 6,000 ft from T to 20 s (post-merge)
        T = float(e[1:])
        k = next(i for i, n in enumerate(st) if n.get("sequence", [{}])[-1].get("action", {}).get("name") == "bf_turnin")
        seq = st[k]["sequence"]
        assert cond(seq, "merged", inv=True)["range_ft"] == 9000, "e1x needs p9 first"
        post = copy.deepcopy(seq)
        cond(post, "merged", inv=True)["range_ft"] = 6000
        st[k:k + 1] = [{"sequence": [{"inverter": {"condition": {"name": "elapsed", "min_s": T}}}] + seq},
                       {"sequence": [{"condition": {"name": "elapsed", "min_s": T}}] + post}]
    else:
        raise SystemExit("unknown edit " + e)


def build(name, edits):
    src = yaml.safe_load(open(SRC, encoding="utf-8"))
    t = copy.deepcopy(src)
    st = subtree(t, "bfly_mode")
    for e in edits:
        edit(st, e)
    t["agent_name"] = name
    diff = [k for k, (x, y) in enumerate(zip(src["selector"], t["selector"])) if x != y]
    assert diff == [BF] and src["doctrine"] == t["doctrine"], diff
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: cmb1_a5rl7 + P1B {'+'.join(edits)} in bfly_mode (lab/r2_tools/mk_p1.py)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    return path


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    print(build(sys.argv[1], sys.argv[2].split(",")))
