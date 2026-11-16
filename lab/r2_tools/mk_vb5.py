"""R4 post-selection check sets (lab/R4_PLAN.md 11-14 06:02): vbroad5 pool list (bf7_v / rf7_v / adv7_v / mut7_v,
generator seeds 20261501-04, + mx8 = mutate seed 1141 --per 2 from mx6_par) and vb5s16 seeds (4 fresh starts per
cell, side by index parity -> 2 blue / 2 red per cell). Re-run safe (skips its own outputs when collecting seeds)."""
import glob, hashlib, os, random, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT); os.chdir(ROOT)
from aircombat.engine.scenarios import initial_conditions

NEW = ["bf7_v", "rf7_v", "adv7_v", "mut7_v", "mx8"]
h = lambda p: hashlib.sha1(open(p, "rb").read()).hexdigest()
old = {h(p) for p in glob.glob("lab/archetypes/**/*.yaml", recursive=True) if p.replace("\\", "/").split("/")[2] not in NEW}
opps = []
for d in NEW:
    for l in open(f"lab/archetypes/{d}.txt", encoding="utf-8"):
        p = l.split("#")[0].strip()
        if p:
            assert h(p) not in old, f"{p} duplicates an old opponent"
            opps.append(l.rstrip("\n"))
open("lab/archetypes/vbroad5.txt", "w", encoding="utf-8").write(
    "# R4 FIFTH fresh broad set (11-14, post-selection check of the final pick): bf7_v + rf7_v + adv7_v + mut7_v "
    "(generator seeds 20261501-04) + mx8 (mutate seed 1141 from mx6_par); never used before\n" + "\n".join(opps) + "\n")
used = set()
for f in glob.glob("lab/**/*.txt", recursive=True):
    if os.path.basename(f) == "vb5s16.txt":
        continue  # our own output (re-run safe)
    for l in open(f, encoding="utf-8", errors="ignore"):
        m = re.match(r"\s*(\d{5,10})\b", l)
        if m:
            used.add(int(m.group(1)))
fresh = lambda s: all(abs(s - u) > 4 for u in used)
ic = lambda s: initial_conditions("back_to_back", seed=s)["blue"]
rng = random.Random(20261116)
cells = {c: [] for c in range(4)}
while any(len(v) < 4 for v in cells.values()):
    s = rng.randrange(1, 2**32)
    if fresh(s) and len(cells[s % 4]) < 4:
        cells[s % 4].append(s); used.add(s)
order = [cells[c][i] for i in range(4) for c in ((0, 1, 2, 3) if i % 2 == 0 else (1, 0, 3, 2))]  # sides alternate per cell
lines = ["# R4 post-selection check seeds (vbroad5, 11-14); random 20261116, 4 fresh starts per cell (+-4), "
         "2 blue / 2 red per cell"]
lines += [f"{s}  # c{s % 4} {ic(s)['alt']:.0f} ft" for s in order]
open("lab/_chk/vb5s16.txt", "w").write("\n".join(lines) + "\n")
print(len(opps), "opponents; vb5s16 written")
