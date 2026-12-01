"""Read-only replay parsing; python -I script DIRECTORY (data path argument)."""
import sys,json,re
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import league_scan as ls
rows=[]
for p in sorted(Path(sys.argv[1]).glob('*red_rl*.acmi')):
    header=[];calls=[]
    with p.open(encoding='utf-8',errors='replace') as f:
        for i,line in enumerate(f):
            if i>400:break
            if 'Comments=' in line:header.append(line.strip())
            if 'CallSign=' in line:calls+=re.findall(r'CallSign=([^,\n]+)',line)
    own=next((x for x in calls if x.lower().startswith('blackmamba')),None)
    if not own:continue
    d=ls.read(str(p),me_callsign=own,dt=0.05)
    damage=Counter()
    for e in d['events']:
        if e['d']>0:damage[e['victim']+':'+e['my_node']]+=e['d']
    hits=[e for e in d['events'] if e['d']>0]
    r={'file':str(p),'header':header,'result':d['result'],'hp':[d[x][-1]['hp'] for x in ('me','op')],
       'first_hits':hits[:4],'damage_nodes':damage,'passes':ls.metrics(d)['passes'],
       'min_alt':min(s['z'] for s in d['me']),'min_speed':min(s['kcas'] for s in d['me'])}
    rows.append(r)
    print(p.name,r['result'],r['hp'],dict(damage),'first',hits[:1],flush=True)
Path('lab/results/cycle3_real_static.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
