"""One frozen high-altitude press restoration; own-study replay audit and paired gates.

Replay inputs are data only: python -I lab/r2_tools/t33h8.py audit REPLAY_DIR.
build freezes inputs; run uses eight workers, never invokes other search daemons.
"""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import random
import re
import statistics
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "lab"), str(Path(__file__).resolve().parent)]
os.chdir(ROOT)
import yaml
import league
import freshrows

BASE = "my_agents/_checkpoints/osp7b2.yaml"
CAND = "my_agents/_sweep/finals/combo/t33h8.yaml"
PREFIX = "lab/results/t33h8"
MANIFEST = Path("lab/_chk/t33h8_frozen.json")
FIELDS = ("tag", "points", "hp_me", "hp_opp", "condition", "time_s", "kill",
          "wez_me", "wez_opp", "ata_me", "ata_opp")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write_new(p, value):
    with open(p, "x", encoding="utf-8", newline="\n") as f:
        f.write(value)


def audit(folder):
    import league_scan
    out = []
    for p in sorted(Path(folder).glob("*.acmi")):
        d = league_scan.read(str(p), me_color="Blue")
        transitions, previous = [], None
        for t, m in zip(d["t"], d["me"]):
            if t > 15:
                break
            if m["node"] != previous:
                transitions.append([t, m["node"]])
                previous = m["node"]
        hits = [e for e in d["events"] if e["victim"] == "opp" and e["d"] > 0]
        out.append(dict(file=p.name, sha256=sha(p), result=d["result"], end=d["t"][-1],
                        hp=[d["me"][-1]["hp"], d["op"][-1]["hp"]],
                        first_hit=hits[0] if hits else None,
                        early_dealt=sum(e["d"] for e in hits if e["t"] <= 15),
                        transitions=transitions, node_dmg=league_scan.metrics(d)["node_dmg"],
                        samples=[dict(t=t, me=m, op=o) for t, m, o in zip(d["t"], d["me"], d["op"])
                                 if t <= 15 and abs(t-round(t)) < .025]))
    Path(PREFIX + "_replays.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    for r in out:
        print(r["file"][:15], r["result"], r["end"], r["hp"], "early dealt", round(r["early_dealt"], 2))


def build():
    from aircombat.engine.factory import load_policy
    assert not MANIFEST.exists() and not Path(CAND).exists(), "Frozen experiment already exists"
    b = yaml.safe_load(Path(BASE).read_text(encoding="utf-8"))
    assert sha(BASE).startswith("62a417cc")
    c = copy.deepcopy(b)
    old = c["selector"][23]
    assert old["action"]["name"] == "press_always" and old["action"]["aim_above_ft"] == 500
    high = copy.deepcopy(old)
    high["action"].update(aim_above_ft=0, name="press_high")
    c["selector"][23] = {"selector": [
        {"sequence": [{"inverter": {"condition": {"name": "low_altitude", "floor_ft": 8000,
                                                   "lookahead_s": 0}}}, high]}, old]}
    c["agent_name"] = "t33h8"
    assert c["selector"][:23] == b["selector"][:23]
    assert {k: v for k, v in c.items() if k not in ("agent_name", "selector")} == {
        k: v for k, v in b.items() if k not in ("agent_name", "selector")}
    write_new(CAND, "# t33h8: osp7b2; zero-offset press above 8000 ft, OSP +500 below.\n" +
              yaml.safe_dump(c, sort_keys=False))
    load_policy(CAND)
    # Exclude every historical/registered seed, including compact JSON rows.
    used = {3033519802}
    for p in list(Path("lab/_chk").glob("*.txt")) + list(Path("lab/seeds").glob("*.txt")):
        for ln in p.read_text(encoding="utf-8", errors="replace").splitlines():
            used.update(map(int, re.findall(r"\b\d{5,10}\b", ln.split("#")[0])))
    for p in Path("lab/results").rglob("*.jsonl"):
        with p.open(encoding="utf-8", errors="replace") as f:
            for ln in f:
                used.update(map(int, re.findall(r'"seed"\s*:\s*(\d+)', ln)))
    rng = random.Random(11372)
    def fresh():
        while True:
            s = rng.randrange(1, 2**32)
            if s not in used:
                used.add(s)
                return s
    low = [b.split()[0] for b, _ in league.read_list("lab/archetypes/a27.txt")]
    aim = sorted(str(p).replace("\\", "/") for p in Path("lab/archetypes/fin11_bfadv").glob("*.yaml"))[:8]
    # Generic scripted defensive dive/break/zoom family; no replay-fitted tactician stand-in.
    tac = [f"lab/archetypes/fin11_rf/rf_{i:02d}.yaml" for i in (2, 3, 5, 6, 8, 9, 11, 21)]
    assert len(low) == len(aim) == len(tac) == 8
    fc, groups = [], {}
    for name, opps in (("low", low), ("aimer", aim), ("tactical", tac)):
        for o in opps:
            groups[o] = name
            fc.extend((o, fresh(), "blue", "perch_offense") for _ in range(2))
    plans = {"fresh": fc,
             "low2": league.read_cells("lab/_chk/px2_low2.txt"),
             "broad2": league.read_cells("lab/_chk/px2_broad2.txt"),
             "id": [c for c in league.read_cells("lab/_chk/nx_id.txt")
                    if not (c[2] == "blue" and c[3] == "perch_offense")]}
    assert [len(v) for v in plans.values()] == [48, 72, 180, 45]
    paths = [BASE, CAND, __file__, "lab/battery_v340d.txt", "lab/_chk/px2_low2.txt",
             "lab/_chk/px2_broad2.txt", "lab/_chk/nx_id.txt"]
    for name, cells in plans.items():
        assert all(o.replace("\\", "/").startswith("lab/archetypes/") for o, *_ in cells)
        p = f"lab/_chk/t33h8_{name}.txt"
        write_new(p, f"# t33h8 {name}; frozen; fresh salt 11372 only for fresh panel\n" +
                  "\n".join(" ".join(map(str, row)) for row in cells) + "\n")
        paths.append(p)
        paths.extend(o for o, *_ in cells)
    import battery
    paths.extend(o for o, _, _ in battery.read_battery())
    paths.extend(str(p) for p in Path("my_agents/_checkpoints").glob("*.yaml"))
    manifest = dict(base=BASE, candidate=CAND, salt=11372, groups=groups,
                    env=league.env_fingerprint(), files={p: sha(p) for p in sorted(set(paths))})
    write_new(MANIFEST, json.dumps(manifest, indent=2))
    print("Frozen", {k: len(v) for k, v in plans.items()}, "sha256", sha(CAND))


def verify():
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert m["env"] == league.env_fingerprint(), "Environment changed"
    for p, h in m["files"].items():
        assert sha(p) == h, f"Changed frozen input: {p}"
    return m


def paired(stage):
    rr, stale, legacy = freshrows.load([f"{PREFIX}_{stage}.jsonl"])
    assert not stale and not legacy, (stale, legacy)
    cells = league.read_cells(f"lab/_chk/t33h8_{stage}.txt")
    rows = {(r["cand"].replace("\\", "/"), r["opponent"].replace("\\", "/"), r["seed"], r["side"],
             r["scenario"]): r for r in rr}
    pairs = [(rows[(BASE, *k)], rows[(CAND, *k)]) for k in cells]
    assert len(rows) == len(cells)*2 and all(r["condition"] != "error" for pair in pairs for r in pair)
    return pairs


def stats(pairs):
    points = [sum(r[i]["points"] for r in pairs) for i in (0, 1)]
    hp = [statistics.mean(r[i]["hp_me"]-r[i]["hp_opp"] for r in pairs) for i in (0, 1)]
    return dict(n=len(pairs), points=points, hp=hp,
                wins=[sum(r[i]["tag"] == "W" for r in pairs) for i in (0, 1)],
                deck=[sum(r[i]["tag"] == "L" and r[i]["condition"] == "hard_deck" for r in pairs) for i in (0, 1)],
                regressions=[{k: b[k] for k in ("opponent", "seed", "side", "scenario")} |
                             {"base": [b[k] for k in FIELDS], "cand": [c[k] for k in FIELDS]}
                             for b, c in pairs if c["points"] < b["points"]],
                exact=sum(all(b[k] == c[k] for k in FIELDS) for b, c in pairs))


def score():
    m = verify()
    out = {s: stats(paired(s)) for s in ("fresh", "low2", "broad2", "id")}
    pairs = paired("fresh")
    out["families"] = {g: stats([(b,c) for b,c in pairs if m["groups"][b["opponent"]] == g])
                       for g in ("low", "aimer", "tactical")}
    import battery
    bats = []
    for p in (BASE, CAND):
        name = Path(p).stem
        tag = f"t33h8_batt_{name}"
        prov = json.loads(Path(f"lab/results/{tag}.prov.json").read_text())
        assert prov == battery.stamp(p)
        d = json.loads(Path(f"lab/results/{tag}.json").read_text())
        assert len(d["rows"]) == 40 and all(r["condition"] != "error" for r in d["rows"])
        bats.append(d)
    bk = lambda r: (r["opponent"], r["scenario"], r["seed"])
    bm, cm = ({bk(r):r for r in d["rows"]} for d in bats)
    assert bm.keys() == cm.keys() and len(bm) == 40
    out["battery"] = stats([(bm[k], cm[k]) for k in bm])
    out["eligible"] = (all(not out[s]["regressions"] for s in ("fresh", "low2", "broad2", "battery"))
                       and out["id"]["exact"] == 45 and out["battery"]["points"][1] >= 117
                       and all(out[s]["hp"][1] >= out[s]["hp"][0] for s in ("fresh", "low2", "broad2"))
                       and (out["fresh"]["points"][1] > out["fresh"]["points"][0]
                            or out["fresh"]["hp"][1] > out["fresh"]["hp"][0]))
    Path(PREFIX + "_summary.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps({k:v for k,v in out.items() if k != "families"}, indent=2))


def run():
    verify()
    env = dict(os.environ, PYTHONPATH="lab;lab/r2_tools", PYTHONUTF8="1")
    env.pop("AICOMBAT_WEZ_SCHEDULE", None)
    for s in ("fresh", "low2", "broad2", "id"):
        verify()
        with open(f"{PREFIX}_{s}.log", "a", encoding="utf-8") as f:
            subprocess.run([sys.executable, "lab/league.py", "--cells", f"lab/_chk/t33h8_{s}.txt",
                            "--workers", "8", "--fast", "--out", f"{PREFIX}_{s}.jsonl", BASE, CAND],
                           env=env, stdout=f, stderr=subprocess.STDOUT, check=True)
        print(s, json.dumps(stats(paired(s))), flush=True)
    for p in (BASE, CAND):
        verify()
        tag = f"t33h8_batt_{Path(p).stem}"
        with open(f"lab/results/{tag}.log", "a", encoding="utf-8") as f:
            subprocess.run([sys.executable, "lab/r2_tools/battery.py", p, tag, "--workers", "8"],
                           env=env, stdout=f, stderr=subprocess.STDOUT, check=True)
        print(tag, "done", flush=True)
    score()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("audit", "build", "run", "score"))
    ap.add_argument("folder", nargs="?")
    a = ap.parse_args()
    if a.mode == "audit":
        audit(a.folder)
    else:
        globals()[a.mode]()
