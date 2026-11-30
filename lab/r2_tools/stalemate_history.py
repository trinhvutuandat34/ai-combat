"""Historical diagnostic only: heterogeneous builds/pools, never selection evidence."""
from pathlib import Path
from collections import Counter,defaultdict
import json
counts=defaultdict(Counter); examples=[]
for p in Path('lab/results').glob('*.jsonl'):
    if p.name.startswith('stalemate'):continue
    with p.open(encoding='utf-8',errors='replace') as f:
        for line in f:
            if 'no_contact' not in line:continue
            try:r=json.loads(line)
            except json.JSONDecodeError:continue
            if r.get('condition',r.get('cond'))!='no_contact':continue
            key=(str(r.get('cand','?')),str(r.get('scenario',r.get('scen','?'))),str(r.get('side','?')))
            counts[key][str(r.get('opponent',r.get('opp','?')))]+=1
            if len(examples)<100:examples.append({'source':str(p),'row':r})
rows=[{'cand':k[0],'scenario':k[1],'side':k[2],'no_contact_rows':sum(v.values()),'opponents':dict(v)} for k,v in counts.items()]
Path('lab/results/stalemate_history.json').write_text(json.dumps({'warning':'Historical row counts; duplicate cells and stale builds possible. Not rates.','groups':rows,'examples':examples},indent=2),encoding='utf-8')
print('historical no-contact rows',sum(sum(v.values()) for v in counts.values()),'groups',len(rows))
print(json.dumps([r for r in rows if 'osp7b2' in r['cand']],indent=2))
