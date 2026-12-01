"""OSH (11-29 06:00, diagnostic only, NO selection / adoption): butterfly turn-in aim shift cost vs broad NON-mx families.
osgg03 (aim -750) and osgg04 (aim -500) vs osfinal on fresh seeds; decides whether the mx-mirror gain has a real
non-mx price. python lab/r2_tools/osh.py cells | report"""
import random
import sys
from collections import defaultdict
from pathlib import Path

import os1

POOLS = ['bf4_v', 'bf5_v', 'bf6_v', 'bf7_v', 'bf8_v', 'bf9_v', 'adv4_v', 'adv5_v', 'adv6_v', 'adv7_v', 'adv8_v', 'adv9_v',
         'fin2_bfadv', 'fin3_bfadv', 'fin4_bfadv', 'fin5_bfadv', 'fin6_bfadv', 'fin7_bfadv', 'fin3_rf', 'fin5_rf',
         'fin3_rl', 'fin5_rl', 'fin3_tt', 'fin5_tt']
CELLS, OUT = 'lab/_chk/osh.txt', 'lab/results/osh.jsonl'
ARMS = ['osgg03', 'osgg04']


def cells():
    assert not Path(CELLS).exists()
    rng, used, rows, seen = random.Random(11392), os1.used_seeds(), [], set()
    for i, pool in enumerate(POOLS):
        opps = sorted({p for p, _ in os1.league.read_list('lab/archetypes/' + pool + '.txt')} - seen)
        for j, o in enumerate(rng.sample(opps, min(4, len(opps)))):
            seen.add(o)
            while True:
                s = rng.randrange(1, 2 ** 32)
                if s not in used:
                    used.add(s)
                    break
            rows.append(f'{o} {s} {("blue", "red")[(i + j) % 2]} butterfly  # {pool}')
    Path(CELLS).write_text('\n'.join(rows) + '\n', encoding='utf-8')
    print(len(rows), 'cells')


def report():
    D, cl = os1.load(OUT), os1.read_cells(CELLS)
    fam = defaultdict(list)
    for c in cl:
        fam[Path(c[0]).parent.name.rstrip('0123456789_v') or Path(c[0]).parent.name].append(c)
    for arm in ARMS:
        s = os1.stats(D, arm, cl, 'osfinal')
        print(arm, 'ALL n', s['n'], 'dpts %+.3f' % s['dpts'], 'CI', [round(x, 3) for x in s['ci']], 'dHP %+.1f' % s['dhp'],
              'W', s['wb'], '->', s['wv'], 'flips +%d/-%d' % (s['up'], s['dn']), 'deck', s['deck_b'], '->', s['deck_v'])
        for f, cc in sorted(fam.items()):
            q = os1.stats(D, arm, cc, 'osfinal')
            print('   ', f.ljust(10), 'n', q['n'], 'dpts %+.3f' % q['dpts'], 'dHP %+.1f' % q['dhp'], 'flips +%d/-%d' % (q['up'], q['dn']))


if __name__ == '__main__':
    {'cells': cells, 'report': report}[sys.argv[1]]()
