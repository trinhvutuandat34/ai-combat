"""OS3 = OS1 follow-up on the perch-defence extend exit (lab/FINALS_PLAN.md 11-23 09:50 "OS3"; registered before any OS3
game). Own study only. OS1 pd r1: os1p15 (ext_escape until 4000 -> 6000 ft = break from the extension earlier)
F +0.325, flips +6/-1, dHP +23.9 (n 40); the slope (5000 / 7000 / 8000 ft) was never played. Variants os1p17..p19
(pdef_mode ext_escape exit only). Rules = OS1:
  dev = the OS1 pd r2 + r3 cells (80 + 144 = 224; rc3_b2b9 rows from OS1, or played here if OS1 stops after r2);
  dev qualify = OS1 r3 rule, top 2 by F; VAL = lab/_chk/os1_pd_val.txt with the OS1 VAL rule.
  Final pick after chain298 (OS1) and chain299 (OS2) end: bf winner = best VAL F over OS1 + OS2 bf passers, pd winner
  = best VAL F over OS1 + OS3 pd passers (same VAL cells per mode); os1.gate on rc3_b2b9 + those, unless that exact
  final was already gated (lab/results/batt_<name>.json exists).
  python lab/r2_tools/os3.py build | run
"""
import copy
import hashlib
import os
import sys
import time

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import os1  # noqa: E402  (chdir to the repo root)

VAR = [(f"p{17 + i}", f"ext_escape until 4000 -> {x} ft", [("ext_escape", ("c", "merged", 1), "range_ft", x)])
       for i, x in enumerate((5000, 7000, 8000))]
OUTF = "lab/results/os3_pd.jsonl"
DEVC = "lab/_chk/os3_pd_dev.txt"
M = os1.MODES["pd"]


def build():
    from aircombat.engine.factory import load_policy
    src = yaml.safe_load(open(os1.BASE, encoding="utf-8"))
    man = []
    for vid, note, changes in VAR:
        t = copy.deepcopy(src)
        ch = os1.apply(t, M["idx"], M["flag"], changes)
        for i, (a, b) in enumerate(zip(src["selector"], t["selector"])):
            assert (a == b) == (i != M["idx"]), (vid, i)
        assert t.get("doctrine") == src.get("doctrine") and len(t["selector"]) == len(src["selector"])
        name = f"os1{vid}"
        t["agent_name"] = name
        text = (f"# {name}: rc3_b2b9, {M['flag']} {note} (lab/r2_tools/os3.py)\n"
                + yaml.safe_dump(t, sort_keys=False, default_flow_style=False))
        p = os1.vpath(vid)
        if os.path.exists(p) and open(p, encoding="utf-8").read() != text:
            sys.exit(f"{p} exists with other content - refusing to overwrite")
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        load_policy(p)
        man.append(f"{hashlib.sha1(text.encode()).hexdigest()}  {name}.yaml  pd  {note}  |  " + "; ".join(ch))
    open(f"{os1.OUT}/MANIFEST_os3.txt", "w", encoding="utf-8", newline="\n").write("\n".join(man) + "\n")
    lines = ["# OS3 dev cells = lab/_chk/os1_pd_r2.txt + os1_pd_r3.txt (lab/FINALS_PLAN.md 11-23 OS3)"]
    for rd in ("r2", "r3"):
        lines += [ln.rstrip("\n") for ln in open(os1.cfile("pd", rd), encoding="utf-8") if not ln.startswith("#")]
    if not os.path.exists(DEVC):
        open(DEVC, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    print(len(man), "variants;", len(lines) - 1, "dev cells ->", DEVC)


def base_rows(cells, wait_for):
    """rc3_b2b9 rows for `cells`: wait while OS1 may still play them, else play the missing ones here"""
    while True:
        D = os1.load(os1.outf("pd"), OUTF)
        miss = [c for c in cells if (os1.BN, c[:4]) not in D]
        if not miss:
            return
        if not wait_for():
            tmp = "lab/_chk/os3_pd_base_missing.txt"
            open(tmp, "w", encoding="utf-8", newline="\n").write(
                "# OS3: rc3_b2b9 cells OS1 did not play\n" + "\n".join(f"{c[0]} {c[1]} {c[2]} {c[3]}" for c in miss) + "\n")
            os1.play(tmp, OUTF, [os1.BASE])
            return
        time.sleep(120)


def os1_will_play(rd):
    """True while OS1 pd may still produce base rows for round rd"""
    if os.path.exists("lab/results/os1.done"):
        return False
    prev = {"r3": "r2", "val": "r3"}[rd]
    p = f"lab/results/os1_pd_{prev}.txt"
    if not os.path.exists(p):
        return True
    return "survivors: none" not in open(p, encoding="utf-8").read()


def best(mode, tags):
    """best VAL F over the VAL passers of the given searches (same VAL cells)"""
    val = os1.read_cells(os1.cfile(mode, "val"))
    files = [os1.outf(mode)] + [f"lab/results/{t}_{mode}.jsonl" for t in tags]
    D = os1.load(*files)
    cands = []
    for t in ("os1",) + tuple(tags):
        p = f"lab/results/{t}_{mode}_winner.txt"
        w = open(p).read().split()[0] if os.path.exists(p) else "none"
        if w != "none":
            cands.append((os1.stats(D, w, val)["F"], w))
    return max(cands)[1] if cands else "none"


def run():
    os1.WORKERS, os1.LOG = 4, "lab/results/os3.log"
    vs = [f"os1{v}" for v, _, _ in VAR]
    os1.log(f"OS3 start, {len(vs)} variants")
    dev = os1.read_cells(DEVC)
    os1.play(DEVC, OUTF, [f"{os1.OUT}/{v}.yaml" for v in vs])
    base_rows(dev, lambda: os1_will_play("r3"))
    D = os1.load(os1.outf("pd"), OUTF)
    S = {v: os1.stats(D, v, dev) for v in vs}
    q = [v for v in os1.rank(S) if S[v]["F"] >= 0.05 and S[v]["dG"] >= -0.02 and S[v]["dhp"] >= 0
         and S[v]["deck_v"] <= S[v]["deck_b"] + 1 and S[v]["dn"] <= S[v]["up"] and S[v]["miss"] <= 0.01 * len(dev)][:2]
    txt = [f"OS3 pd dev (OS1 r2 + r3 cells, {len(dev)}) - VAL qualify = OS1 r3 rule, top 2"]
    txt += [os1.line(S[v], "QUALIFY" if v in q else "") for v in os1.rank(S)]
    open("lab/results/os3_pd_dev.txt", "w", encoding="utf-8").write("\n".join(txt) + "\n")
    os1.log("\n".join(txt))
    win = "none"
    if q:
        val = os1.read_cells(os1.cfile("pd", "val"))
        os1.play(os1.cfile("pd", "val"), OUTF, [f"{os1.OUT}/{v}.yaml" for v in q])
        base_rows(val, lambda: os1_will_play("val"))
        D = os1.load(os1.outf("pd"), OUTF)
        S = {v: os1.stats(D, v, val) for v in q}
        ok = [v for v in os1.rank(S) if S[v]["F"] > 0 and S[v]["dG"] >= -0.02 and S[v]["dhp"] >= 0
              and S[v]["deck_v"] <= S[v]["deck_b"] and S[v]["dn"] <= S[v]["up"] + 2 and S[v]["miss"] <= 0.01 * len(val)]
        txt = ["OS3 pd VAL (lab/_chk/os1_pd_val.txt) - OS1 VAL PASS rule"]
        txt += [os1.line(S[v], "PASS" if v in ok else "") for v in os1.rank(S)]
        open("lab/results/os3_pd_val.txt", "w", encoding="utf-8").write("\n".join(txt) + "\n")
        os1.log("\n".join(txt))
        win = ok[0] if ok else "none"
    open("lab/results/os3_pd_winner.txt", "w").write(win + "\n")
    os1.log(f"OS3 pd winner: {win}")
    while not (os.path.exists("lab/results/os1.done") and os.path.exists("lab/results/os2.done")):
        time.sleep(120)
    ch = {mo: w for mo, w in (("bf", best("bf", ("os2",))), ("pd", best("pd", ("os3",)))) if w != "none"}
    if not ch:
        os1.log("OS3 final pick: no winner in any mode - rc3_b2b9 stays")
        return
    name = "os1f_" + "".join(ch.get(mo, "os1x")[3:] for mo in os1.MODES)
    if os.path.exists(f"lab/results/batt_{name}.json"):
        os1.log(f"OS3 final pick {ch} = {name}, already gated")
        return
    os1.log(f"OS3 final pick {ch} -> gate {name}")
    os1.WORKERS = 8  # OS1 and OS2 have ended: the machine is free
    os1.gate(ch)


if __name__ == "__main__":
    {"build": build, "run": run}[sys.argv[1]]()
