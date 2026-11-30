"""Evidence checks shared by the sequential supervisor and offline audit."""
from pathlib import Path
import hashlib,json
import os1,battery
R=Path('lab/results')
def checkpoints():
    frozen=json.loads(Path('lab/_chk/one_step_checkpoints.json').read_text())
    assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in frozen.items()), 'checkpoint modified'
def verify_manifest(path):
    m=json.loads(Path(path).read_text())
    assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in m.items()), 'frozen search input modified'
def gate_evidence(step):
    import importlib
    m=importlib.import_module(step)
    checkpoints()
    winner=(R/f'{step}_winner.txt').read_text().strip()
    result={'winner':winner,'passed':False,'checks':{}}
    if winner=='none': return result
    assert winner in {Path(m.vpath(v)).stem for v,_,_ in m.VAR}
    path=f'{m.OUT}/{winner}.yaml'
    log=(R/f'{step}.log').read_text(encoding='utf-8')
    marker=f'{step.upper()} GATE {winner} clauses '
    gates=[x for x in log.splitlines() if marker in x]
    assert len(gates)==1, 'missing/duplicate one-shot gate'
    cellsfile='lab/_chk/nx_id.txt' if step=='osn' else f'lab/_chk/{step}_id.txt'
    cc=os1.league.read_cells(cellsfile)
    rows=os1.load(R/f'{step}_id.jsonl')
    fields=('tag','points','hp_me','hp_opp','condition','time_s')
    equal=sum((m.BN,c) in rows and (winner,c) in rows and all(rows[(m.BN,c)][f]==rows[(winner,c)][f] for f in fields) for c in cc)
    result['checks']['identity']=equal==len(cc)==(60 if step=='osn' else 45)
    result['identity']=[equal,len(cc)]
    bp=R/f'batt_{winner}.json'; prov=R/f'batt_{winner}.prov.json'
    assert bp.exists() and prov.exists(), 'missing fresh battery or provenance'
    assert json.loads(prov.read_text())==battery.stamp(path), 'stale battery provenance'
    batt=json.loads(bp.read_text()); br=batt['rows']
    assert len(br)==40 and all(r['condition']!='error' for r in br), 'incomplete/error battery'
    pts=sum(r['points'] for r in br)
    assert pts==batt['points']
    result['checks']['battery']=pts>=117
    result['battery']=pts
    if step=='osb2':
        s=os1.stats(os1.load(m.OUTF),winner,os1.read_cells(m.cfile('gate')),m.BN)
        result['broad']=s
        result['checks']['broad']=(s['miss']==0 and s['dpts']>=0 and s['dhp']>=0 and s['deck_v']<=s['deck_b']+1 and s['dn']<=s['up']+1)
    result['passed']=all(result['checks'].values())
    assert result['passed']==('=> PASS' in gates[0]), 'gate log disagrees with evidence'
    result['sha256']=hashlib.sha256(Path(path).read_bytes()).hexdigest()
    return result
