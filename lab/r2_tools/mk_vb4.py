"""R4 cycle 40 fresh sets (lab/R4_PLAN.md 11-13 23:50): vbroad4 pool list (bf6_v / rf6_v / adv6_v / mut6_v, generator
seeds 20261401-04, + mx7 = mutate seed 1131 --per 2 from mx6_par) and vb4c0_16 seeds (16 fresh c0 starts, side by
index parity -> 8 blue / 8 red). Re-run safe (skips its own outputs when collecting used seeds)."""
import glob, hashlib, os, random, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT); os.chdir(ROOT)
from aircombat.engine.scenarios import initial_conditions

NEW = ["bf6_v", "rf6_v", "adv6_v", "mut6_v", "mx7"]
h = lambda p: hashlib.sha1(open(p, "rb").read()).hexdigest()
old = {h(p) for p in glob.glob("lab/archetypes/**/*.yaml", recursive=True) if p.replace("\\", "/").split("/")[2] not in NEW}
opps = []
for d in NEW:
    for l in open(f"lab/archetypes/{d}.txt", encoding="utf-8"):
        p = l.split("#")[0].strip()
        if p:
            assert h(p) not in old, f"{p} duplicates an old opponent"
            opps.append(l.rstrip("\n"))
open("lab/archetypes/vbroad4.txt", "w", encoding="utf-8").write(
    "# R4 FOURTH fresh broad validation (11-13, cycle 40): bf6_v + rf6_v + adv6_v + mut6_v (generator seeds 20261401-04) "
    "+ mx7 (mutate seed 1131 from mx6_par); never used before\n" + "\n".join(opps) + "\n")
used = set()
for f in glob.glob("lab/**/*.txt", recursive=True):
    if os.path.basename(f) == "vb4c0_16.txt":
        continue  # our own output (re-run safe)
    for l in open(f, encoding="utf-8", errors="ignore"):
        m = re.match(r"\s*(\d{5,10})\b", l)
        if m:
            used.add(int(m.group(1)))
fresh = lambda s: all(abs(s - u) > 4 for u in used)
ic = lambda s: initial_conditions("back_to_back", seed=s)["blue"]
rng = random.Random(20261115)
c0 = []
while len(c0) < 16:
    s = rng.randrange(1, 2**32)
    if s % 4 == 0 and fresh(s):
        c0.append(s); used.add(s)
lines = ["# R4 cycle-40 c0 validation seeds (vbroad4, 11-13); random 20261115, 16 fresh c0 starts (+-4), index parity = side"]
lines += [f"{s}  # c0 {ic(s)['alt']:.0f} ft" for s in c0]
open("lab/_chk/vb4c0_16.txt", "w").write("\n".join(lines) + "\n")
print(len(opps), "opponents; vb4c0_16 written")
