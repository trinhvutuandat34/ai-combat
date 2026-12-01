"""R4 cycle 45 blind set (lab/R4_PLAN.md 11-15, pre-registered): pool test3 = mutate.py --seed 1115 --per 1 from
b2b_gate (168 children, the test 2 recipe with a new seed; non-lineage) + seeds lab/_chk/c2s45.txt = 16 fresh c2
starts (random 20261122): 8 below 6,200 ft (c44 trigger) + 8 at or above (c42 trigger, c44 off), ordered lo lo hi hi
... so each band is played 4 blue / 4 red (side = index parity). Asserts no opponent hash duplicates. Re-run safe."""
import glob, hashlib, os, random, re, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT); os.chdir(ROOT)
from aircombat.engine.scenarios import initial_conditions

subprocess.run([sys.executable, "lab/r2_tools/mutate.py", "--parents", "lab/archetypes/b2b_gate.txt", "--seed", "1115",
                "--per", "1", "--out", "lab/archetypes/test3"], check=True)
h = lambda p: hashlib.sha1(open(p, "rb").read()).hexdigest()
old = {h(p) for p in glob.glob("lab/archetypes/**/*.yaml", recursive=True) if p.replace("\\", "/").split("/")[2] != "test3"}
seen, n = set(), 0
for l in open("lab/archetypes/test3.txt", encoding="utf-8"):
    p = l.split("#")[0].strip()
    if p:
        assert h(p) not in old and h(p) not in seen, f"{p} duplicates another opponent"
        seen.add(h(p)); n += 1
assert n == 168, n
print("test3", n, "opponents")
fn, r = "c2s45.txt", 20261122
used = set()
for f in glob.glob("lab/**/*.txt", recursive=True):
    if os.path.basename(f) == fn:
        continue  # our own output (re-run safe)
    for l in open(f, encoding="utf-8", errors="ignore"):
        m = re.match(r"\s*(\d{5,10})\b", l)
        if m:
            used.add(int(m.group(1)))
alt = lambda s: initial_conditions("back_to_back", seed=s)["blue"]["alt"]
rng, lo, hi = random.Random(r), [], []
while len(lo) < 8 or len(hi) < 8:
    s = rng.randrange(1, 2**32)
    if s % 4 != 2 or not all(abs(s - u) > 4 for u in used):
        continue
    band = lo if alt(s) < 6200 else hi
    if len(band) < 8:
        band.append(s); used.add(s)
got = [x for i in range(0, 8, 2) for x in (lo[i], lo[i + 1], hi[i], hi[i + 1])]
assert sum(alt(s) < 6200 for s in got[0::2]) == 4 and sum(alt(s) < 6200 for s in got[1::2]) == 4
lines = [f"# R4 cycle 45 blind c2 seeds ({fn}, 11-15); random {r}, 16 fresh c2 starts (+-4): 8 below 6,200 ft + 8 at or "
         "above, order lo lo hi hi (each band 4 blue / 4 red by index parity)"] + [f"{s}  # c2 {alt(s):.0f} ft" for s in got]
open(f"lab/_chk/{fn}", "w").write("\n".join(lines) + "\n")
print(fn, [round(alt(s)) for s in got])
