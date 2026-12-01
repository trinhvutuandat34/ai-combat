"""Pre-registered damaged-aircraft head-on avoidance experiment."""
import collections
import copy
import hashlib
import json
import random
import statistics
import sys
from pathlib import Path

import yaml
import os1

BASE = Path('my_agents/_checkpoints/osfinal.yaml')
EXPECTED = '5bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17'
CAND = Path('my_agents/_sweep/finals/apex_survival/survive50.yaml')
MANIFEST = Path('lab/_chk/apex_survival_frozen.json')
SIG = ('tag', 'points', 'condition', 'hp_me', 'hp_opp', 'kill', 'time_s', 'wez_me', 'wez_opp', 'ata_me', 'ata_opp')


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def cellfile(stage):
    return Path(f'lab/_chk/apex_survival_{stage}.txt')


def resultfile(stage):
    return Path(f'lab/results/apex_survival_{stage}.jsonl')


def prepare():
    from aircombat.engine.factory import load_policy
    assert sha(BASE) == EXPECTED and os1.league.env_fingerprint() == 'c7f2f552dbe1c590'
    assert not any(p.exists() for p in [CAND, MANIFEST] + [cellfile(s) for s in ('dev', 'val', 'gate', 'final')])
    src = yaml.safe_load(BASE.read_text(encoding='utf-8'))
    t = copy.deepcopy(src)
    sel = t['selector'][4]['sequence'][1]['selector']
    entries = os1.items(sel)
    idx = next(i for i, (_, _, name) in enumerate(entries) if name == 'ho_reg2')
    assert idx > 4 and entries[idx - 1][2] == 'gun_track'
    c = lambda name, **kw: {'condition': {'name': name, **kw}}
    avoid = {'sequence': [c('elapsed', min_s=20), c('low_health', hp=50),
                         c('is_head_on', hca_deg=120), c('foe_threat', aspect_deg=150),
                         c('nose_far', ata_deg=8), c('merged', range_ft=6500),
                         {'inverter': c('merged', range_ft=3000)},
                         {'action': {'pursuit': 'extend', 'aim_above_ft': 1000, 'name': 'damaged_avoid'}}]}
    sel.insert(idx, avoid)
    t['agent_name'] = 'survive50'
    chk = copy.deepcopy(t)
    del chk['selector'][4]['sequence'][1]['selector'][idx]
    chk['agent_name'] = src['agent_name']
    assert chk == src and len(t['selector']) == 24
    CAND.parent.mkdir(parents=True, exist_ok=True)
    CAND.write_text(yaml.safe_dump(t, sort_keys=False), encoding='utf-8')
    load_policy(str(CAND))

    def members(prefix):
        return [p.replace('\\', '/') for f in ('rf', 'adv', 'b2b')
                for p, _ in os1.league.read_list(f'lab/archetypes/{prefix}_{f}.txt')]

    devval = members('osd_gate')
    gate, final = members('osc_gate'), members('osc_final')
    # osd_gate is stratified 12/10/10, split each family evenly and deterministically.
    dev = devval[:6] + devval[12:17] + devval[22:27]
    val = devval[6:12] + devval[17:22] + devval[27:32]
    stages = {'dev': dev, 'val': val, 'gate': gate, 'final': final}
    assert [len(stages[s]) for s in stages] == [16, 16, 32, 16]
    all_opps = [o for v in stages.values() for o in v]
    assert len(all_opps) == len(set(all_opps)) == 80
    used, rng = os1.used_seeds(), random.Random(2611292202)

    def seed(mod=None):
        while True:
            n = rng.randrange(100000, 2**32)
            if n not in used and (mod is None or n % 4 == mod):
                used.add(n)
                return n

    counts = {}
    for stage, opponents in stages.items():
        rows = []
        for o in opponents:
            scenarios = ('butterfly',) if stage in ('dev', 'val') else ('neutral_duel', 'butterfly', 'perch_offense')
            for sc in scenarios:
                n = seed()
                rows.extend((o, n, side, sc) for side in ('blue', 'red'))
            if stage in ('gate', 'final'):
                for mod in range(4):
                    n = seed(mod)
                    rows.extend((o, n, side, 'back_to_back') for side in ('blue', 'red'))
        assert len(rows) == len(set(rows))
        cellfile(stage).write_text(''.join(f'{o} {n} {side} {sc}\n' for o, n, side, sc in rows), encoding='utf-8')
        counts[stage] = len(rows)
    assert counts == {'dev': 32, 'val': 32, 'gate': 448, 'final': 224}
    obj = {'base_sha256': sha(BASE), 'candidate_sha256': sha(CAND), 'env_hash': os1.league.env_fingerprint(),
           'candidate_diff': 'BF only: low-health, poorly aligned incoming second pass -> extend',
           'cell_sha256': {s: sha(cellfile(s)) for s in stages}, 'counts': counts,
           'opponents_sha256': {o: sha(o) for o in all_opps}}
    MANIFEST.write_text(json.dumps(obj, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'counts': counts, 'candidate_sha256': sha(CAND)}))


def score(stage):
    import freshrows
    m = json.loads(MANIFEST.read_text(encoding='utf-8'))
    assert sha(BASE) == m['base_sha256'] and sha(CAND) == m['candidate_sha256']
    assert sha(cellfile(stage)) == m['cell_sha256'][stage] and os1.league.env_fingerprint() == m['env_hash']
    assert all(sha(o) == h for o, h in m['opponents_sha256'].items())
    rows, stale, legacy = freshrows.load([str(resultfile(stage))])
    assert not stale and not legacy
    err = Path(str(resultfile(stage)) + '.errors.jsonl')
    assert not err.exists() or not err.read_text(encoding='utf-8').strip()
    cells = os1.read_cells(cellfile(stage))
    by = {(os1.nm(r), os1.key(r)): r for r in rows}
    assert len(by) == len(rows) == 2 * len(cells)
    diffs, hps, flipped, safety, untouched_bad = [], [], [], [], []
    roles = collections.defaultdict(list)
    for cell in cells:
        key = cell[:4]
        b, c = by[('osfinal', key)], by[('survive50', key)]
        delta = c['points'] - b['points']
        dhp = (c['hp_me'] - c['hp_opp']) - (b['hp_me'] - b['hp_opp'])
        diffs.append(delta); hps.append(dhp)
        if delta < 0: flipped.append(key)
        if c['tag'] != 'W' and c['condition'] in ('hard_deck', 'stall', 'disqualified') and not (b['tag'] != 'W' and b['condition'] == c['condition']): safety.append(key)
        if cell[3] != 'butterfly' and any(b.get(k) != c.get(k) for k in SIG): untouched_bad.append(key)
        role = ('perch attack' if cell[2] == 'blue' else 'perch defence') if cell[3] == 'perch_offense' else cell[3]
        roles[role].append((delta, dhp))
    out = {'stage': stage, 'n': len(cells), 'dpoints': sum(diffs), 'mean_dhp': statistics.mean(hps),
           'point_regressions': flipped, 'new_safety_failures': safety, 'untouched_nonidentical': untouched_bad,
           'by_role': {k: {'n': len(v), 'dpoints': sum(x for x, _ in v),
                            'mean_dhp': statistics.mean(y for _, y in v)} for k, v in roles.items()}}
    out['screen_pass'] = (sum(diffs) > 0 and statistics.mean(hps) >= 0 and not flipped and not safety and not untouched_bad)
    Path(f'lab/results/apex_survival_{stage}_summary.json').write_text(json.dumps(out, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    if sys.argv[1] == 'prepare': prepare()
    elif sys.argv[1] == 'score': score(sys.argv[2])
    else: raise SystemExit('prepare | score STAGE')
