"""Static check of the chain*.ps1 / gate*.ps1 wait graph: every script's `while (... -match 'REGEX' ...)` wait must
not match itself or form a cycle with other scripts (a cycle deadlocks when the scripts are launched together).

  python lab/r2_tools/chaincheck.py      # exit 1 and print the cycle / self-wait when there is one
"""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WAIT = re.compile(r"-match '([^']+)'")
names = sorted(os.path.basename(p) for p in glob.glob(os.path.join(HERE, "chain*.ps1")) + glob.glob(os.path.join(HERE, "gate*.ps1")))
graph = {}
for n in names:
    text = open(os.path.join(HERE, n), encoding="utf-8").read()
    pats = [m.group(1) for line in text.splitlines() if line.lstrip().startswith("while") for m in WAIT.finditer(line)]
    deps = {m for p in pats for m in names if re.search(p, m)}
    graph[n] = deps
bad = [n for n, d in graph.items() if n in d]
state, stack, cycle = {}, [], None


def visit(n):
    global cycle
    state[n] = 1
    stack.append(n)
    for m in sorted(graph[n]):
        if cycle:
            return
        if state.get(m) == 1:
            cycle = stack[stack.index(m):] + [m]
            return
        if not state.get(m):
            visit(m)
    stack.pop()
    state[n] = 2


for n in names:
    if not state.get(n) and not cycle:
        visit(n)
for n in bad:
    print(f"self-wait: {n} waits for itself")
if cycle:
    print("cycle: " + " -> ".join(cycle))
print(f"{len(names)} scripts, {sum(len(d) for d in graph.values())} wait edges: "
      + ("OK" if not bad and not cycle else "FAIL"))
sys.exit(1 if bad or cycle else 0)
