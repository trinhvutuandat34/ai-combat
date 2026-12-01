"""Screen a post-hoc, narrower trigger on previously unplayed cells."""
import copy
import hashlib
import json
import statistics
import sys
from pathlib import Path

import yaml
import os1

BASE = Path('my_agents/_checkpoints/osfinal.yaml')
PREV = Path('my_agents/_sweep/finals/apex_survival/survive50.yaml')
CAND = Path('my_agents/_sweep/finals/apex_survival/survive45.yaml')
MANIFEST = Path('lab/_chk/apex_survive45_frozen.json')
OUT = Path('lab/results/apex_survive45_dev.jsonl')


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def prepare():
    from aircombat.engine.factory import load_policy
    old = json.loads(Path('lab/_chk/apex_survival_frozen.json').read_text(encoding='utf-8'))
    assert sha(BASE) == old['base_sha256'] and sha(PREV) == old['candidate_sha256']
    assert os1.league.env_fingerprint() == old['env_hash']
    assert not any(p.exists() for p in (CAND, MANIFEST, OUT))
    src = yaml.safe_load(PREV.read_text(encoding='utf-8'))
    t = copy.deepcopy(src)
    sel = t['selector'][4]['sequence'][1]['selector']
    node = next(x for x in sel if x.get('sequence') and x['sequence'][-1].get('action', {}).get('name') == 'damaged_avoid')
    cond = next(x['condition'] for x in node['sequence'] if x.get('condition', {}).get('name') == 'nose_far')
    assert cond['ata_deg'] == 8
    cond['ata_deg'] = 45
    t['agent_name'] = 'survive45'
    check = copy.deepcopy(t)
    check['agent_name'] = src['agent_name']
    n = next(x for x in check['selector'][4]['sequence'][1]['selector'] if x.get('sequence') and x['sequence'][-1].get('action', {}).get('name') == 'damaged_avoid')
    next(x['condition'] for x in n['sequence'] if x.get('condition', {}).get('name') == 'nose_far')['ata_deg'] = 8
    assert check == src
    CAND.write_text(yaml.safe_dump(t, sort_keys=False), encoding='utf-8')
    load_policy(str(CAND))
    files = {'dev': 'lab/_chk/apex_survival_val.txt', 'gate': 'lab/_chk/apex_survival_gate.txt',
             'final': 'lab/_chk/apex_survival_final.txt'}
    for s, p in files.items():
        old_stage = 'val' if s == 'dev' else s
        assert sha(p) == old['cell_sha256'][old_stage]
    all_opponents = {c[0] for p in files.values() for c in os1.read_cells(p)}
    assert all(sha(o) == old['opponents_sha256'][o] for o in all_opponents)
    m = {'base_sha256': sha(BASE), 'previous_sha256': sha(PREV), 'candidate_sha256': sha(CAND),
         'env_hash': old['env_hash'], 'files': files, 'cell_sha256': {s: sha(p) for s, p in files.items()},
         'opponents_sha256': {o: sha(o) for o in sorted(all_opponents)}}
    MANIFEST.write_text(json.dumps(m, indent=2) + '\n', encoding='utf-8')
    print('candidate SHA256', sha(CAND), 'dev paired cells', len(os1.read_cells(files['dev'])))


def score():
    import freshrows
    m = json.loads(MANIFEST.read_text(encoding='utf-8'))
    assert sha(BASE) == m['base_sha256'] and sha(CAND) == m['candidate_sha256']
    assert os1.league.env_fingerprint() == m['env_hash']
    assert all(sha(p) == m['cell_sha256'][s] for s, p in m['files'].items())
    assert all(sha(o) == h for o, h in m['opponents_sha256'].items())
    cells = os1.read_cells(m['files']['dev'])
    rows, stale, legacy = freshrows.load([str(OUT)])
    assert not stale and not legacy
    errors = Path(str(OUT) + '.errors.jsonl')
    assert not errors.exists() or not errors.read_text(encoding='utf-8').strip()
    by = {(os1.nm(r), os1.key(r)): r for r in rows}
    assert len(cells) == 32 and len(by) == len(rows) == 64
    pairs = [(by[('osfinal', x[:4])], by[('survive45', x[:4])]) for x in cells]
    diffs = [c['points'] - b['points'] for b, c in pairs]
    hps = [(c['hp_me']-c['hp_opp'])-(b['hp_me']-b['hp_opp']) for b, c in pairs]
    regress = [list(x[:4]) for x, (b, c) in zip(cells, pairs) if c['points'] < b['points']]
    safety = [list(x[:4]) for x, (b, c) in zip(cells, pairs) if c['tag'] != 'W' and c['condition'] in ('hard_deck', 'stall', 'disqualified') and not (b['tag'] != 'W' and b['condition'] == c['condition'])]
    obj = {'n': len(cells), 'base_points': sum(b['points'] for b, _ in pairs),
           'candidate_points': sum(c['points'] for _, c in pairs), 'dpoints': sum(diffs),
           'mean_dhp': statistics.mean(hps), 'upflips': sum(c['points'] > b['points'] for b, c in pairs),
           'downflips': regress, 'new_safety_failures': safety,
           'mean_win_time_base': statistics.mean(b['time_s'] for b, _ in pairs if b['tag'] == 'W'),
           'mean_win_time_candidate': statistics.mean(c['time_s'] for _, c in pairs if c['tag'] == 'W')}
    obj['pass'] = sum(diffs) > 0 and statistics.mean(hps) >= 0 and not regress and not safety
    Path('lab/results/apex_survive45_dev_summary.json').write_text(json.dumps(obj, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(obj, indent=2))


if __name__ == '__main__':
    {'prepare': prepare, 'score': score}[sys.argv[1]]()
