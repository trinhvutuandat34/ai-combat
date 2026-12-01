"""B2BSCAN (11-29 01:15, diagnostic only, no selection): osfinal b2b no-contact / draw rate vs NON-mirror archetypes.
python lab/r2_tools/b2bscan.py cells  -> lab/_chk/b2bscan.txt ; then league.py ; python b2bscan.py report"""
import json, random, sys
from collections import Counter, defaultdict
from pathlib import Path
import os1

POOLS = ['fin11_b2b', 'fin10_b2b', 'mx13', 'mx12', 'fin11_rf', 'fin11_bfadv', 'adv12_v', 'mut12_v', 'fin11_rl', 'fin11_tt']
CELLS = 'lab/_chk/b2bscan.txt'
OUT = 'lab/results/b2bscan.jsonl'


def cells():
    assert not Path(CELLS).exists()
    rng = random.Random(11383)
    used = os1.used_seeds()
    rows = []
    for pool in POOLS:
        opps = sorted({p for p, _ in os1.league.read_list('lab/archetypes/' + pool + '.txt')})
        for o in rng.sample(opps, min(3, len(opps))):
            for c in range(4):
                while True:
                    s = rng.randrange(1, 2**32)
                    s = s - s % 4 + c
                    if s not in used:
                        used.add(s)
                        break
                for side in ('blue', 'red'):
                    rows.append(f'{o} {s} {side} back_to_back # {pool}')
    Path(CELLS).write_text('\n'.join(rows) + '\n', encoding='utf-8')
    print(len(rows))


def report():
    rows = [json.loads(l) for l in open(OUT)]
    tag = {}
    for l in Path(CELLS).read_text().splitlines():
        a = l.split('#')
        f = a[0].split()
        tag[(Path(f[0]).stem, int(f[1]), f[2])] = a[1].strip()
    by = defaultdict(Counter)
    for r in rows:
        by['cell%d' % (r['seed'] % 4)][r['tag']] += 1
        by[tag[(Path(r['opponent']).stem, r['seed'], r['side'])]][r['tag']] += 1
        by['all'][r['tag']] += 1
    for k in sorted(by):
        print(k, dict(by[k]))
    for r in rows:
        if r['tag'] != 'W':
            print(Path(r['opponent']).stem[:30], r['seed'] % 4, r['side'], r['tag'], r['condition'], round(r['hp_me'], 1),
                  round(r['hp_opp'], 1), round(r['time_s'], 1), 'ata', round(r['ata_me'], 1), round(r['ata_opp'], 1))


def cells_all():
    """ALLSCAN (11-29 01:35, diagnostic only): neutral / perch / butterfly, both sides, vs hard non-mirror pools."""
    global CELLS
    CELLS = 'lab/_chk/allscan.txt'
    assert not Path(CELLS).exists()
    rng = random.Random(11384)
    used = os1.used_seeds()
    rows = []
    for pool, k in (('mx12', 14), ('mx13', 14), ('sa1', 8), ('fin11_rf', 6)):
        opps = sorted({p for p, _ in os1.league.read_list('lab/archetypes/' + pool + '.txt')})
        for o in rng.sample(opps, min(k, len(opps))):
            for sc in ('neutral_duel', 'perch_offense', 'butterfly'):
                while True:
                    s = rng.randrange(1, 2**32)
                    if s not in used:
                        used.add(s)
                        break
                for side in ('blue', 'red'):
                    rows.append(f'{o} {s} {side} {sc} # {pool}')
    Path(CELLS).write_text('\n'.join(rows) + '\n', encoding='utf-8')
    print(len(rows))


def report_all():
    global CELLS, OUT
    CELLS, OUT = 'lab/_chk/allscan.txt', 'lab/results/allscan.jsonl'
    rows = [json.loads(l) for l in open(OUT)]
    tag = {}
    for l in Path(CELLS).read_text().splitlines():
        a = l.split('#')
        f = a[0].split()
        tag[(Path(f[0]).stem, int(f[1]), f[2])] = a[1].strip()
    by = defaultdict(Counter)
    for r in rows:
        sc = r.get('scenario') or 'neutral_duel'
        role = sc + ('/' + ('attack' if r['side'] == 'blue' else 'defence') if sc == 'perch_offense' else '/' + r['side'])
        by[role][r['tag']] += 1
        by[tag[(Path(r['opponent']).stem, r['seed'], r['side'])]][r['tag']] += 1
        by['all'][r['tag']] += 1
    for k in sorted(by):
        print(k, dict(by[k]))
    for r in rows:
        if r['tag'] != 'W':
            print(r.get('scenario') or 'neutral_duel', Path(r['opponent']).stem[:24], r['side'], r['tag'], r['condition'],
                  round(r['hp_me'], 1), round(r['hp_opp'], 1), round(r['time_s'], 1), 'ata', round(r['ata_me'], 1), round(r['ata_opp'], 1))


if __name__ == '__main__':
    {'cells': cells, 'report': report, 'cells_all': cells_all, 'report_all': report_all}[sys.argv[1]]()
