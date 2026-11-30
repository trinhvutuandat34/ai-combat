from pathlib import Path
from collections import defaultdict,Counter
from statistics import median
import json
import os1
sources=['allscan','b2bscan','osfinal_final','final2','osh']
out={}
for src in sources:
 d=os1.load('lab/results/'+src+'.jsonl');rs=[r for (n,c),r in d.items() if n=='osfinal']
 groups=defaultdict(list);den=Counter()
 for r in rs:
  sc=r.get('scenario','neutral_duel');role=('perch attack' if r['side']=='blue' else 'perch defence') if sc=='perch_offense' else sc
  den[role]+=1
  if r['tag']=='W':continue
  fam=Path(r['opponent']).parent.name
  groups[role,r['side'],fam,r['condition'],r['tag']].append(r)
 table=[]
 for (role,side,fam,condition,tag),rows in groups.items():
  w=.125 if role.startswith('perch') else .25
  deficit=sum(3-r['points'] for r in rows)*w/den[role]
  q=dict(role=role,side=side,family=fam,condition=condition,tag=tag,n=len(rows),den=den[role],weighted_ceiling=deficit,
         hp=median(r['hp_me'] for r in rows),foehp=median(r['hp_opp'] for r in rows),time=median(r['time_s'] for r in rows),
         ata=median(r['ata_me'] for r in rows),foeata=median(r['ata_opp'] for r in rows),opponents=sorted({Path(r['opponent']).stem for r in rows}),
         seeds=[r['seed'] for r in rows])
  table.append(q)
 out[src]={'n':len(rs),'roles':dict(den),'nonwins':table}
 print(src,len(rs),dict(den))
 for q in sorted(table,key=lambda x:(x['role'],x['family'],x['side'])):print(json.dumps(q))
Path('lab/results/cycle6_cluster_data.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
