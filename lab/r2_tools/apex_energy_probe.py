"""Development-only screen for low-speed climbing-target pursuit."""
import copy
import hashlib
import json
import statistics
import sys
from pathlib import Path
import yaml
import os1

BASE = Path('my_agents/_checkpoints/osfinal.yaml')
CAND = Path('my_agents/_sweep/finals/apex_energy/energy05.yaml')
CELLS = Path('lab/_chk/apex_energy_dev.txt')
MANIFEST = Path('lab/_chk/apex_energy_frozen.json')
RESULT = Path('lab/results/apex_energy_dev.jsonl')


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def prepare():
    from aircombat.engine.factory import load_policy
    m = json.loads(Path('lab/_chk/apex_survival_frozen.json').read_text(encoding='utf-8'))
    assert sha(BASE) == m['base_sha256'] and os1.league.env_fingerprint() == m['env_hash']
    assert not any(p.exists() for p in (CAND, CELLS, MANIFEST, RESULT))
    src = yaml.safe_load(BASE.read_text(encoding='utf-8'))
    t = copy.deepcopy(src)
    original = t['selector'][15]
    seq = original['sequence']
    assert seq[-1]['action']['name'] == 'rd_gun' and seq[-1]['action']['g_burst'] == 1.0
    modified = copy.deepcopy(seq)
    modified.insert(-1, {'condition': {'name': 'below_fighting_speed', 'kcas': 260}})
    modified.insert(-1, {'condition': {'name': 'foe_climbing', 'min_fps': 50}})
    modified[-1]['action']['g_burst'] = 0.5
    modified[-1]['action']['name'] = 'rd_gun_energy'
    t['selector'][15] = {'selector': [{'sequence': modified}, original]}
    t['agent_name'] = 'energy05'
    check = copy.deepcopy(t)
    check['selector'][15] = src['selector'][15]
    check['agent_name'] = src['agent_name']
    assert check == src
    CAND.parent.mkdir(parents=True, exist_ok=True)
    CAND.write_text(yaml.safe_dump(t, sort_keys=False), encoding='utf-8')
    load_policy(str(CAND))
    source = Path('lab/_chk/apex_survival_gate.txt')
    assert sha(source) == m['cell_sha256']['gate']
    cells = [c for c in os1.read_cells(source) if c[3] == 'perch_offense']
    assert len(cells) == 64 and len({c[0] for c in cells}) == 32
    CELLS.write_text(''.join(f'{o} {s} {side} {sc}\n' for o,s,side,sc,_ in cells), encoding='utf-8')
    obj = {'base_sha256': sha(BASE), 'candidate_sha256': sha(CAND), 'env_hash': m['env_hash'],
           'cells_sha256': sha(CELLS), 'opponents_sha256': {o: sha(o) for o in sorted({c[0] for c in cells})}}
    MANIFEST.write_text(json.dumps(obj, indent=2)+'\n', encoding='utf-8')
    print('64 paired cells, candidate sha256', sha(CAND))


def score():
    import freshrows
    m = json.loads(MANIFEST.read_text(encoding='utf-8'))
    assert sha(BASE) == m['base_sha256'] and sha(CAND) == m['candidate_sha256'] and sha(CELLS) == m['cells_sha256']
    assert os1.league.env_fingerprint() == m['env_hash'] and all(sha(o) == h for o,h in m['opponents_sha256'].items())
    rows, stale, legacy = freshrows.load([str(RESULT)])
    assert not stale and not legacy
    err = Path(str(RESULT)+'.errors.jsonl')
    assert not err.exists() or not err.read_text(encoding='utf-8').strip()
    cells = os1.read_cells(CELLS)
    by = {(os1.nm(r), os1.key(r)):r for r in rows}
    assert len(rows) == len(by) == 2*len(cells) == 128
    pairs = [(c,by[('osfinal',c[:4])],by[('energy05',c[:4])]) for c in cells]
    d = [v['points']-b['points'] for _,b,v in pairs]
    dh = [(v['hp_me']-v['hp_opp'])-(b['hp_me']-b['hp_opp']) for _,b,v in pairs]
    bad = [list(c[:4]) for c,b,v in pairs if v['points']<b['points']]
    safety = [list(c[:4]) for c,b,v in pairs if v['tag']!='W' and v['condition'] in ('hard_deck','stall','disqualified') and not (b['tag']!='W' and b['condition']==v['condition'])]
    sig=('tag','points','condition','hp_me','hp_opp','kill','time_s','wez_me','wez_opp','ata_me','ata_opp')
    identity = [list(c[:4]) for c,b,v in pairs if c[2]=='red' and any(b.get(k)!=v.get(k) for k in sig)]
    obj={'n':len(cells),'base_points':sum(b['points'] for _,b,_ in pairs),'candidate_points':sum(v['points'] for _,_,v in pairs),
         'dpoints':sum(d),'mean_dhp':statistics.mean(dh),'upflips':sum(x>0 for x in d),'downflips':bad,
         'new_safety_failures':safety,'defence_nonidentical':identity}
    obj['pass']=sum(d)>0 and statistics.mean(dh)>=0 and not bad and not safety and not identity
    Path('lab/results/apex_energy_dev_summary.json').write_text(json.dumps(obj,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(obj,indent=2))


if __name__=='__main__':
    {'prepare':prepare,'score':score}[sys.argv[1]]()
