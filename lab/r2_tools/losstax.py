"""Loss taxonomy + gun-window aim audit for one candidate across result files (lab/R4_PLAN.md, 11-07 plateau audit).

  python lab/r2_tools/losstax.py --cand c14_s45fb10 lab/results/mx1h.jsonl lab/results/mx2.jsonl ...

Per row (league scan): passes [{ata_min [me, foe], dmg [taken, dealt], t_in, kind}], tag, condition, hp.
Loss class = earliest decisive event:
  deck      condition hard_deck / ground (we hit it)
  p1_aim    pass 1 lost on damage AND our pass-1 ATA min in a worse damage tier than the foe's (< 2 / < cone)
  p1_dwell  pass 1 lost on damage, same tier (dwell / timing)
  later     pass 1 not lost (taken <= dealt) -> lost in a later pass
  timeout   300 s, lower HP
  margin    any loss with |hp diff| < 5 at the end (coin-flip class, counted separately)
Aim: per gun pass, our / foe ATA min vs the tier edges (2 deg full rate, cone 10 / 20 / 30 deg by time).
"""
import argparse, collections, json, os


def cone(t):
    return 10.0 if t < 60 else 20.0 if t < 180 else 30.0


def tier(a, t):
    return 2 if a < 2.0 else 1 if a < cone(t) else 0


def loss_class(r):
    """class of a lost row (module docstring): deck / nopass / p1_aim / p1_dwell / later / timeout."""
    ps = (r.get("scan") or {}).get("passes") or []
    cond = r["condition"]
    if cond not in ("health_zero", "timeout"):
        return "deck"
    if not ps:
        return "nopass"
    p1 = ps[0]; taken, dealt = p1["dmg"]
    if taken > dealt:
        return "p1_aim" if tier(p1["ata_min"][0], p1["t_in"]) < tier(p1["ata_min"][1], p1["t_in"]) else "p1_dwell"
    return "timeout" if cond == "timeout" else "later"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+"); ap.add_argument("--cand", required=True)
    ap.add_argument("--seeds", default=None, help="optional seed file filter")
    a = ap.parse_args()
    seeds = {int(l) for l in open(a.seeds) if l.strip()} if a.seeds else None
    tot = collections.Counter(); aim = collections.Counter()
    for f in a.files:
        pool = os.path.basename(f).rsplit(".", 1)[0]
        c = collections.Counter(); cells = collections.defaultdict(collections.Counter)
        for line in open(f, encoding="utf-8"):
            if not line.strip():
                continue
            r = json.loads(line)
            if a.cand not in r["cand"] or (seeds and r["seed"] not in seeds):
                continue
            cell = r["seed"] % 4
            ps = (r.get("scan") or {}).get("passes") or []
            c["n"] += 1; cells[cell]["n"] += 1
            for p in ps:
                if p["kind"] != "HO" and p["dmg"] == [0, 0]:
                    pass
                me, foe = p["ata_min"]; t = p["t_in"]
                aim["passes"] += 1
                if 2.0 <= me < 2.6: aim["me_edge2"] += 1
                if 2.0 <= foe < 2.6: aim["foe_edge2"] += 1
                if cone(t) <= me < cone(t) + 3: aim["me_edgecone"] += 1
                if cone(t) <= foe < cone(t) + 3: aim["foe_edgecone"] += 1
                if me < 2.0: aim["me_t2"] += 1
                if foe < 2.0: aim["foe_t2"] += 1
            if r["tag"] == "W":
                c["W"] += 1; cells[cell]["W"] += 1
                if r["hp_me"] - r["hp_opp"] < 5: c["W_margin"] += 1
                continue
            if r["tag"] == "D":
                c["D"] += 1; continue
            c["L"] += 1; cells[cell]["L"] += 1
            if abs(r["hp_me"] - r["hp_opp"]) < 5: c["L_margin"] += 1
            k = loss_class(r)
            c[k] += 1; cells[cell][k] += 1
        if not c["n"]:
            continue
        tot.update(c)
        L = c["L"] or 1
        print(f"{pool:10s} n {c['n']:4d} W {c['W'] / c['n']:5.1%} L {c['L']:3d} | p1_aim {c['p1_aim'] / L:4.0%} "
              f"p1_dwell {c['p1_dwell'] / L:4.0%} later {c['later'] / L:4.0%} deck {c['deck'] / L:4.0%} "
              f"timeout {c['timeout'] / L:4.0%} | margin<5HP L {c['L_margin'] / L:4.0%} W {c['W_margin']}")
        print("           cells " + "  ".join(f"c{k} {v['W']}/{v['n']} (p1a {v['p1_aim']} p1d {v['p1_dwell']} lat {v['later']} "
                                             f"deck {v['deck']})" for k, v in sorted(cells.items())))
    L = tot["L"] or 1
    print(f"ALL        n {tot['n']} W {tot['W'] / tot['n']:.1%} L {tot['L']} | p1_aim {tot['p1_aim'] / L:.0%} p1_dwell "
          f"{tot['p1_dwell'] / L:.0%} later {tot['later'] / L:.0%} deck {tot['deck'] / L:.0%} timeout "
          f"{tot['timeout'] / L:.0%} | L within 5 HP {tot['L_margin'] / L:.0%}, W within 5 HP {tot['W_margin']}")
    P = aim["passes"] or 1
    print(f"aim (all passes {P}): ATA < 2 me {aim['me_t2'] / P:.1%} foe {aim['foe_t2'] / P:.1%} | 2.0-2.6 (just missed "
          f"full tier) me {aim['me_edge2'] / P:.1%} foe {aim['foe_edge2'] / P:.1%} | cone..cone+3 (just outside "
          f"cone) me {aim['me_edgecone'] / P:.1%} foe {aim['foe_edgecone'] / P:.1%}")


if __name__ == "__main__":
    main()
