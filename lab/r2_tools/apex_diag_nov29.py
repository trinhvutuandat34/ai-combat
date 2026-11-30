"""Freeze and score a baseline-only diagnostic; never a promotion gate."""
import collections
import hashlib
import json
import random
import statistics
import sys
from pathlib import Path

import os1

BASE = Path('my_agents/_checkpoints/osfinal.yaml')
EXPECTED = '5bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17'
CELLS = Path('lab/_chk/apex_diag_nov29.txt')
MANIFEST = Path('lab/_chk/apex_diag_nov29.json')
RESULT = Path('lab/results/apex_diag_nov29.jsonl')
REPORT = Path('lab/results/apex_diag_nov29_summary.json')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def prepare():
    assert sha(BASE) == EXPECTED
    assert os1.league.env_fingerprint() == 'c7f2f552dbe1c590'
    assert not any(p.exists() for p in (CELLS, MANIFEST, RESULT, REPORT))
    pools = ['osd_final_rf', 'osd_final_adv', 'osd_final_b2b']
    opponents = [p.replace('\\', '/') for pool in pools
                 for p, _ in os1.league.read_list('lab/archetypes/' + pool + '.txt')]
    assert len(opponents) == len(set(opponents)) == 16
    used = os1.used_seeds()
    rng = random.Random(2611292201)

    def seed(mod=None):
        while True:
            n = rng.randrange(100000, 2**32)
            if n not in used and (mod is None or n % 4 == mod):
                used.add(n)
                return n

    rows = []
    for opponent in opponents:
        for scenario in ('neutral_duel', 'butterfly', 'perch_offense'):
            s = seed()
            rows.extend((opponent, s, side, scenario) for side in ('blue', 'red'))
        for mod in range(4):
            s = seed(mod)
            rows.extend((opponent, s, side, 'back_to_back') for side in ('blue', 'red'))
    assert len(rows) == len(set(rows)) == 224
    CELLS.write_text(''.join(f'{o} {s} {side} {sc}\n' for o, s, side, sc in rows), encoding='utf-8')
    manifest = {'purpose': 'baseline diagnosis only; opponents consumed for development',
                'env_hash': os1.league.env_fingerprint(), 'base_sha256': sha(BASE),
                'cells_sha256': sha(CELLS), 'n': len(rows),
                'opponents_sha256': {p: sha(p) for p in opponents}}
    MANIFEST.write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'cells': len(rows), 'opponents': len(opponents), 'manifest': str(MANIFEST)}))


def report():
    import freshrows
    manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))
    assert sha(BASE) == manifest['base_sha256'] and sha(CELLS) == manifest['cells_sha256']
    assert os1.league.env_fingerprint() == manifest['env_hash']
    assert all(sha(p) == h for p, h in manifest['opponents_sha256'].items())
    rows, stale, legacy = freshrows.load([str(RESULT)])
    assert not stale and not legacy
    expected = {tuple([o, str(s), side, sc]) for o, s, side, sc, _ in os1.read_cells(CELLS)}
    actual = {(r['opponent'].replace('\\', '/'), str(r['seed']), r['side'], os1.league.scen(r)) for r in rows}
    assert len(rows) == len(expected) == len(actual) == 224 and expected == actual
    err = Path(str(RESULT) + '.errors.jsonl')
    assert not err.exists() or not err.read_text(encoding='utf-8').strip()
    groups = collections.defaultdict(list)
    for r in rows:
        scenario = os1.league.scen(r)
        role = ('perch attack' if r['side'] == 'blue' else 'perch defence') if scenario == 'perch_offense' else scenario
        groups[role].append(r)
    def profile(rs):
        tags = collections.Counter(r['tag'] for r in rs)
        return {'n': len(rs), 'WDLX': [tags[k] for k in 'WDLX'],
                'points': sum(r['points'] for r in rs),
                'hp_margin': statistics.mean(r['hp_me'] - r['hp_opp'] for r in rs)}

    summary = {}
    for role, rs in groups.items():
        tags = collections.Counter(r['tag'] for r in rs)
        wins = [r['time_s'] for r in rs if r['tag'] == 'W']
        summary[role] = {'n': len(rs), 'WDLX': [tags[k] for k in 'WDLX'],
                         'points': sum(r['points'] for r in rs),
                         'mean_own_hp': statistics.mean(r['hp_me'] for r in rs),
                         'mean_hp_margin': statistics.mean(r['hp_me'] - r['hp_opp'] for r in rs),
                         'mean_win_time': statistics.mean(wins) if wins else None,
                         'kills': sum(bool(r.get('kill')) for r in rs),
                         'wins_at_or_below_25_hp': sum(r['tag'] == 'W' and r['hp_me'] <= 25 for r in rs),
                         'safety_nonwins': dict(collections.Counter(r['condition'] for r in rs
                              if r['tag'] != 'W' and r['condition'] in ('hard_deck', 'stall', 'disqualified'))),
                         'deck_losses': sum(r['tag'] == 'L' and r['condition'] == 'hard_deck' for r in rs),
                         'by_side': {s: profile([r for r in rs if r['side'] == s])
                                     for s in sorted({r['side'] for r in rs})},
                         'by_family': {f: profile([r for r in rs if Path(r['opponent']).parent.name == f])
                                       for f in sorted({Path(r['opponent']).parent.name for r in rs})},
                         'by_b2b_cell': {str(i): profile([r for r in rs if int(r['seed']) % 4 == i])
                                         for i in range(4)} if role == 'back_to_back' else {},
                         'nonwins': [{'opponent': r['opponent'], 'seed': r['seed'], 'side': r['side'],
                                      'tag': r['tag'], 'condition': r['condition'], 'hp_opp': r['hp_opp'],
                                      'time_s': r['time_s']} for r in rs if r['tag'] != 'W']}
    REPORT.write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    {'prepare': prepare, 'report': report}[sys.argv[1]]()
