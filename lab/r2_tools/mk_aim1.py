"""AIM1: butterfly pass-1 aim-law search (lab/FINALS_PLAN.md 11-25 00:09 "AIM1").
  python lab/r2_tools/mk_aim1.py gen N SEED      -> my_agents/_sweep/finals/aim1/aim1_NNN.yaml + genomes.json (validated)
  python lab/r2_tools/mk_aim1.py one NAME JSON   -> one genome given as a JSON dict

Real 11-24 GH_StR pass 1: bf_turnin (pure, aim 1,500 ft below the foe) runs to 6 kft, our nose is 20 deg off where theirs
is 7.5 deg; ho_pure (stable) then pulls pitch -5 -> +22 deg in 2 s and overshoots (window ATA 8-12 vs their 0.7-4.5).
Each genome adds two pass-1-only nodes to bfly_mode, before bf_turnin (after the deck / stall guards):
  a1_gun  elapsed < 20 s, is_head_on 120, range < RG, closing 300 fps      -> PG / MG / LG, track TR / TA
  a1_app  elapsed < 20 s, is_head_on H, RG <= range < R1, closing 300 fps  -> P / M / L, GB, GF, aim AA
Nothing else changes (asserted: only top-level child 4 = bfly_mode differs; doctrine equal).
"""
import copy
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaml
from mk_ap import subtree

SRC = "my_agents/_sweep/finals/combo/cmb1_a5rl7.yaml"
OUT = "my_agents/_sweep/finals/aim1"
SPACE = dict(R1=range(5000, 9001, 500), RG=range(2500, 4501, 250), H=range(120, 166, 5), P=("pure", "lead"),
             M=("none", "stable"), L=[x / 10 for x in range(2, 16)], GB=[x / 10 for x in range(6, 11)],
             GF=(20, 25, 30, 35), AA=range(-500, 501, 100), PG=("pure", "lead"), MG=("none", "stable"),
             LG=[x / 10 for x in range(1, 11)], TR=range(1000, 3001, 250), TA=(10, 15, 20, 25, 30))


def sample(rng):
    g = {k: rng.choice(list(v)) for k, v in SPACE.items()}
    if g["RG"] >= g["R1"]:
        g["RG"] = g["R1"] - 500
    return g


def act(pursuit, mode, lead, gb, gf, aa, name, track=None):
    a = {"pursuit": pursuit, "g_burst": float(gb)}
    if pursuit == "lead":
        a["lead_time_s"] = float(lead)
    if mode == "stable":
        a["mode"] = "stable"
    else:
        a["g_full_ata_deg"] = int(gf)
    a["aim_above_ft"] = int(aa)
    if track:
        a["track_rng_ft"], a["track_ata_deg"] = int(track[0]), int(track[1])
    a["name"] = name
    return {"action": a}


def nodes(g):
    p1 = {"inverter": {"condition": {"name": "elapsed", "min_s": 20.0}}}
    clo = {"condition": {"name": "closing", "min_fps": 300}}
    gun = {"sequence": [copy.deepcopy(p1), {"condition": {"name": "is_head_on", "hca_deg": 120}},
                        {"condition": {"name": "merged", "range_ft": int(g["RG"])}}, copy.deepcopy(clo),
                        act(g["PG"], g["MG"], g["LG"], 1.0, g["GF"], 0, "a1_gun", (g["TR"], g["TA"]))]}
    app = {"sequence": [copy.deepcopy(p1), {"condition": {"name": "is_head_on", "hca_deg": int(g["H"])}},
                        {"condition": {"name": "merged", "range_ft": int(g["R1"])}},
                        {"inverter": {"condition": {"name": "merged", "range_ft": int(g["RG"])}}}, copy.deepcopy(clo),
                        act(g["P"], g["M"], g["L"], g["GB"], g["GF"], g["AA"], "a1_app")]}
    return [gun, app]


def build(name, g):
    src = yaml.safe_load(open(SRC, encoding="utf-8"))
    t = copy.deepcopy(src)
    bf = subtree(t, "bfly_mode")
    i = [k for k, n in enumerate(bf) if n.get("sequence", [{}])[-1].get("action", {}).get("name") == "bf_turnin"]
    assert len(i) == 1, i
    bf[i[0]:i[0]] = nodes(g)
    t["agent_name"] = name
    diff = [k for k, (a, b) in enumerate(zip(src["selector"], t["selector"])) if a != b]
    assert diff == [4] and len(src["selector"]) == len(t["selector"]) and src["doctrine"] == t["doctrine"], diff
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/{name}.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {name}: cmb1_a5rl7 + AIM1 pass-1 genome {json.dumps(g, sort_keys=True)} "
                f"(lab/r2_tools/mk_aim1.py; top child 4 only)\n" + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
    from aircombat.engine.factory import load_policy
    load_policy(path)
    return path


if __name__ == "__main__":
    sys.path.insert(0, os.getcwd())
    if sys.argv[1] == "gen":
        n, seed = int(sys.argv[2]), int(sys.argv[3])
        rng = random.Random(seed)
        G = {}
        k = 0
        while len(G) < n:
            g = sample(rng)
            name = "aim1_%03d" % (k + 1)
            try:
                build(name, g)
            except Exception as e:  # invalid DSL combination -> resample, same slot
                print("skip", g, type(e).__name__, str(e)[:120])
                continue
            G[name] = g
            k += 1
        json.dump(G, open(f"{OUT}/genomes.json", "w", encoding="utf-8"), indent=1, sort_keys=True)
        print(len(G), "genomes ->", OUT)
    else:
        print(build(sys.argv[2], json.loads(sys.argv[3])))
