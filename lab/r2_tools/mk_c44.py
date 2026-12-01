"""R4 cycle 44 fresh set (lab/R4_PLAN.md 11-14 20:10, pre-registered): pool vbroad10 = bf12_v / rf12_v / adv12_v /
mut12_v (generator seeds 20262001-04) + mx13 (mutate seed 1191 --per 2 from mx6_par) = 166 opponents; seeds
lab/_chk/c2lo16.txt = 16 fresh c2 starts below 6,200 ft (the c44 trigger; random 20261120, side by index parity ->
8 blue / 8 red). Asserts no opponent hash duplicates (vs every older yaml and within the pool). Re-run safe."""
import glob, hashlib, os, random, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT); os.chdir(ROOT)
from aircombat.engine.scenarios import initial_conditions

DIRS = ["bf12_v", "rf12_v", "adv12_v", "mut12_v", "mx13"]
h = lambda p: hashlib.sha1(open(p, "rb").read()).hexdigest()
old = {h(p) for p in glob.glob("lab/archetypes/**/*.yaml", recursive=True) if p.replace("\\", "/").split("/")[2] not in DIRS}
seen, opps = set(), []
for d in DIRS:
    for l in open(f"lab/archetypes/{d}.txt", encoding="utf-8"):
        p = l.split("#")[0].strip()
        if p:
            assert h(p) not in old and h(p) not in seen, f"{p} duplicates another opponent"
            seen.add(h(p)); opps.append(l.rstrip("\n"))
assert len(opps) == 166, len(opps)
open("lab/archetypes/vbroad10.txt", "w", encoding="utf-8").write(
    "# R4 cycle 44 fresh pool vbroad10 (11-14): " + " + ".join(DIRS) + "; never used before\n" + "\n".join(opps) + "\n")
print("vbroad10", len(opps), "opponents")
fn, r = "c2lo16.txt", 20261120
used = set()
for f in glob.glob("lab/**/*.txt", recursive=True):
    if os.path.basename(f) in (fn, "c2b8.txt"):
        continue  # our own outputs (re-run safe)
    for l in open(f, encoding="utf-8", errors="ignore"):
        m = re.match(r"\s*(\d{5,10})\b", l)
        if m:
            used.add(int(m.group(1)))
alt = lambda s: initial_conditions("back_to_back", seed=s)["blue"]["alt"]
rng, got = random.Random(r), []
while len(got) < 16:
    s = rng.randrange(1, 2**32)
    if s % 4 == 2 and alt(s) < 6200 and all(abs(s - u) > 4 for u in used):
        got.append(s); used.add(s)
lines = [f"# R4 cycle 44 low c2 seeds ({fn}, 11-14); random {r}, 16 fresh c2 starts below 6,200 ft (+-4), side by "
         "index parity (8 blue / 8 red)"] + [f"{s}  # c2 {alt(s):.0f} ft" for s in got]
open(f"lab/_chk/{fn}", "w").write("\n".join(lines) + "\n")
print(fn, sorted(round(alt(s)) for s in got))
# 11-14 20:25 (Codex, cycle 44): boundary panel - 8 fresh c2 starts just above the trigger (6,200-6,400 ft) where the
# twin must play exactly like the pick (the gate reads the current altitude, not the start altitude)
fb, rb = "c2b8.txt", 20261121
rng, got = random.Random(rb), []
while len(got) < 8:
    s = rng.randrange(1, 2**32)
    if s % 4 == 2 and 6200 <= alt(s) < 6400 and all(abs(s - u) > 4 for u in used):
        got.append(s); used.add(s)
lines = [f"# R4 cycle 44 boundary c2 seeds ({fb}, 11-14); random {rb}, 8 fresh c2 starts 6,200-6,400 ft (+-4), side by "
         "index parity (4 blue / 4 red); the twin must play exactly like the pick"] + [f"{s}  # c2 {alt(s):.0f} ft" for s in got]
open(f"lab/_chk/{fb}", "w").write("\n".join(lines) + "\n")
print(fb, sorted(round(alt(s)) for s in got))
