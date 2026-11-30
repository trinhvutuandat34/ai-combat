"""Fresh-seed cells: every opponent of the pool files x N seeds never used anywhere (os1.used_seeds rule) x both sides.
  python lab/r2_tools/mk_newcells.py OUT SALT N SCENARIO[@CELLS] POOL.txt [POOL.txt ...]
SCENARIO@13 keeps only seeds with seed % 4 in {1, 3} (back_to_back energy cells), alternating 1, 3, 1, ... per seed.
Refuses to overwrite OUT (cells are registered once drawn)."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from os1 import used_seeds

out, salt, n, scen, pools = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5:]
scen, _, cells = scen.partition("@")
assert not os.path.exists(out), f"{out} exists - registered, refusing to redraw"
opps = [ln.split("#")[0].strip() for p in pools for ln in open(p, encoding="utf-8") if ln.split("#")[0].strip()]
used, rng, seeds = used_seeds(), random.Random(salt), []
while len(seeds) < n:
    s = rng.randrange(1, 2**32)
    if s not in used and s not in seeds and (not cells or str(s % 4) == cells[len(seeds) % len(cells)]):
        seeds.append(s)
with open(out, "w", encoding="utf-8", newline="\n") as f:
    f.write(f"# {' + '.join(pools)} x newseeds {salt} {n} x 2 sides ({scen})\n")
    for o in opps:
        for s in seeds:
            for side in ("blue", "red"):
                f.write(f"{o} {s} {side} {scen}\n")
print(out, len(opps), "opps", n, "seeds ->", 2 * n * len(opps), "cells")
