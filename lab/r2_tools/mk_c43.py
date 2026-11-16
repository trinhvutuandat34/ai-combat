"""R4 cycle 43 fresh set (lab/R4_PLAN.md 11-14 19:00, pre-registered): one pool vbroad8 = bf10_v / rf10_v / adv10_v /
mut10_v (generator seeds 20261801-04) + mx11 (mutate seed 1171 --per 2 from mx6_par) + bf11_v / rf11_v / adv11_v /
mut11_v (20261901-04) + mx12 (mutate seed 1181 --per 2) = 332 opponents; seeds lab/_chk/c0x16.txt = 16 fresh c0
starts (random 20261119, side by index parity -> 8 blue / 8 red). Single-stage test (no V / T split). Asserts no
opponent hash duplicates (vs every older yaml and within the pool). Re-run safe."""
import glob, hashlib, os, random, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT); os.chdir(ROOT)
from aircombat.engine.scenarios import initial_conditions

DIRS = ["bf10_v", "rf10_v", "adv10_v", "mut10_v", "mx11", "bf11_v", "rf11_v", "adv11_v", "mut11_v", "mx12"]
h = lambda p: hashlib.sha1(open(p, "rb").read()).hexdigest()
old = {h(p) for p in glob.glob("lab/archetypes/**/*.yaml", recursive=True) if p.replace("\\", "/").split("/")[2] not in DIRS}
seen, opps = set(), []
for d in DIRS:
    for l in open(f"lab/archetypes/{d}.txt", encoding="utf-8"):
        p = l.split("#")[0].strip()
        if p:
            assert h(p) not in old and h(p) not in seen, f"{p} duplicates another opponent"
            seen.add(h(p)); opps.append(l.rstrip("\n"))
assert len(opps) == 332, len(opps)
open("lab/archetypes/vbroad8.txt", "w", encoding="utf-8").write(
    "# R4 cycle 43 fresh pool vbroad8 (11-14): " + " + ".join(DIRS) + "; never used before\n" + "\n".join(opps) + "\n")
print("vbroad8", len(opps), "opponents")
fn, r = "c0x16.txt", 20261119
used = set()
for f in glob.glob("lab/**/*.txt", recursive=True):
    if os.path.basename(f) == fn:
        continue  # our own output (re-run safe)
    for l in open(f, encoding="utf-8", errors="ignore"):
        m = re.match(r"\s*(\d{5,10})\b", l)
        if m:
            used.add(int(m.group(1)))
alt = lambda s: initial_conditions("back_to_back", seed=s)["blue"]["alt"]
rng, got = random.Random(r), []
while len(got) < 16:
    s = rng.randrange(1, 2**32)
    if s % 4 == 0 and all(abs(s - u) > 4 for u in used):
        got.append(s); used.add(s)
lines = [f"# R4 cycle 43 c0 seeds ({fn}, 11-14); random {r}, 16 fresh c0 starts (+-4), side by index parity "
         "(8 blue / 8 red)"] + [f"{s}  # c0 {alt(s):.0f} ft" for s in got]
open(f"lab/_chk/{fn}", "w").write("\n".join(lines) + "\n")
print(fn, sorted(round(alt(s)) for s in got))
