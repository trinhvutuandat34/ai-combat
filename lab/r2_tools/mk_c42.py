"""R4 cycle 42 fresh sets (lab/R4_PLAN.md 11-14 15:40, pre-registered): vbroad6 (validation V) = bf8_v / rf8_v /
adv8_v / mut8_v (generator seeds 20261601-04) + mx9 (mutate seed 1151 --per 2 from mx6_par); vbroad7 (one-shot test T)
= bf9_v / rf9_v / adv9_v / mut9_v (20261701-04) + mx10 (mutate seed 1161 --per 2). Seeds: c2v16 / c2t16 = 16 fresh c2
starts each (random 20261117 / 20261118, natural altitudes, side by index parity -> 8 blue / 8 red). Asserts no
opponent hash duplicates (vs every older yaml and between the two pools). Re-run safe."""
import glob, hashlib, os, random, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT); os.chdir(ROOT)
from aircombat.engine.scenarios import initial_conditions

POOLS = {"vbroad6": ["bf8_v", "rf8_v", "adv8_v", "mut8_v", "mx9"], "vbroad7": ["bf9_v", "rf9_v", "adv9_v", "mut9_v", "mx10"]}
NEW = {d for v in POOLS.values() for d in v}
h = lambda p: hashlib.sha1(open(p, "rb").read()).hexdigest()
old = {h(p) for p in glob.glob("lab/archetypes/**/*.yaml", recursive=True) if p.replace("\\", "/").split("/")[2] not in NEW}
seen = set()
for name, dirs in POOLS.items():
    opps = []
    for d in dirs:
        for l in open(f"lab/archetypes/{d}.txt", encoding="utf-8"):
            p = l.split("#")[0].strip()
            if p:
                assert h(p) not in old and h(p) not in seen, f"{p} duplicates another opponent"
                seen.add(h(p)); opps.append(l.rstrip("\n"))
    open(f"lab/archetypes/{name}.txt", "w", encoding="utf-8").write(
        f"# R4 cycle 42 fresh pool {name} (11-14): " + " + ".join(dirs) + "; never used before\n" + "\n".join(opps) + "\n")
    print(name, len(opps), "opponents")
OUT = {"c2v16.txt": 20261117, "c2t16.txt": 20261118}
used = set()
for f in glob.glob("lab/**/*.txt", recursive=True):
    if os.path.basename(f) in OUT:
        continue  # our own outputs (re-run safe)
    for l in open(f, encoding="utf-8", errors="ignore"):
        m = re.match(r"\s*(\d{5,10})\b", l)
        if m:
            used.add(int(m.group(1)))
alt = lambda s: initial_conditions("back_to_back", seed=s)["blue"]["alt"]
for fn, r in OUT.items():
    rng, got = random.Random(r), []
    while len(got) < 16:
        s = rng.randrange(1, 2**32)
        if s % 4 == 2 and all(abs(s - u) > 4 for u in used):
            got.append(s); used.add(s)
    lines = [f"# R4 cycle 42 c2 seeds ({fn}, 11-14); random {r}, 16 fresh c2 starts (+-4), natural altitude, side by index "
             "parity (8 blue / 8 red)"] + [f"{s}  # c2 {alt(s):.0f} ft" for s in got]
    open(f"lab/_chk/{fn}", "w").write("\n".join(lines) + "\n")
    print(fn, sorted(round(alt(s)) for s in got))
