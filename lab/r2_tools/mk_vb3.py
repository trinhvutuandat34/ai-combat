"""R4 cycle 36 fresh sets (lab/R4_PLAN.md 11-13 19:45): vbroad3 pool list, vb3_40 opponent subset, vb3s16 seeds
(4 per cell, side by index parity -> 2 blue / 2 red per cell), c2lo36 seeds (36 c2 starts < 6,500 ft, natural)."""
import glob, hashlib, os, random, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT); os.chdir(ROOT)
from aircombat.engine.scenarios import initial_conditions

NEW = ["bf5_v", "rf5_v", "adv5_v", "mut5_v", "mx6"]
h = lambda p: hashlib.sha1(open(p, "rb").read()).hexdigest()
old = {h(p) for p in glob.glob("lab/archetypes/**/*.yaml", recursive=True) if p.replace("\\", "/").split("/")[2] not in NEW}
opps = []
for d in NEW:
    for l in open(f"lab/archetypes/{d}.txt", encoding="utf-8"):
        p = l.split("#")[0].strip()
        if p:
            assert h(p) not in old, f"{p} duplicates an old opponent"
            opps.append(l.rstrip("\n"))
open("lab/archetypes/vbroad3.txt", "w", encoding="utf-8").write(
    "# R4 THIRD fresh broad validation (11-13, cycle 36): bf5_v + rf5_v + adv5_v + mut5_v (generator seeds 20261301-04) "
    "+ mx6 (mutate seed 1121 from mx6_par); never used before\n" + "\n".join(opps) + "\n")
rng = random.Random(20261113)
sub = rng.sample(opps, 40)
open("lab/archetypes/vb3_40.txt", "w", encoding="utf-8").write(
    "# 40 opponents drawn at random (20261113) from vbroad3 for the c30 replication slice\n" + "\n".join(sub) + "\n")
used = set()
for f in glob.glob("lab/**/*.txt", recursive=True):
    if os.path.basename(f) in ("vb3s16.txt", "c2lo36.txt"):
        continue  # our own outputs (re-run safe)
    for l in open(f, encoding="utf-8", errors="ignore"):
        m = re.match(r"\s*(\d{5,10})\b", l)
        if m:
            used.add(int(m.group(1)))
fresh = lambda s: all(abs(s - u) > 4 for u in used)
alt = lambda s: initial_conditions("back_to_back", seed=s)["blue"]["alt"]
cells = {c: [] for c in range(4)}
while any(len(v) < 4 for v in cells.values()):
    s = rng.randrange(1, 2**32)
    if fresh(s) and len(cells[s % 4]) < 4:
        cells[s % 4].append(s); used.add(s)
order = [cells[c][i] for i in range(4) for c in ((0, 1, 2, 3) if i % 2 == 0 else (1, 0, 3, 2))]  # parity alternates within each cell
lines = ["# R4 cycle-36 validation seeds (vbroad3, 11-13); random 20261113, 4 per cell, fresh (+-4), 2 blue / 2 red per cell"]
lines += [f"{s}  # c{s % 4} {alt(s):.0f} ft" for s in order]
open("lab/_chk/vb3s16.txt", "w").write("\n".join(lines) + "\n")
lo = []
while len(lo) < 36:
    s = rng.randrange(1, 2**32)
    if s % 4 == 2 and fresh(s) and alt(s) < 6500:
        lo.append(s); used.add(s)
lines = ["# R4 c30 replication slice (11-13): 36 fresh c2 seeds, start < 6,500 ft, natural altitude, random 20261113; "
         "index parity = side"] + [f"{s}  # c2 {alt(s):.0f} ft" for s in lo]
open("lab/_chk/c2lo36.txt", "w").write("\n".join(lines) + "\n")
print(len(opps), "opponents;", "vb3s16 + c2lo36 written; c2lo36 below 6,200 ft:", sum(alt(s) < 6200 for s in lo))
