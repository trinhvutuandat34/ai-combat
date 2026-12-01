"""CYCLE5: FINAL2 first, then frozen perch orbit search; one blocking game job."""
from pathlib import Path
from datetime import datetime,timedelta
from collections import Counter,defaultdict
from statistics import mean
import copy,json,os,random,subprocess,sys,traceback
import cycle4 as c4
import os1,battery
R=c4.R;C=c4.C
sha,read,save,tree,append=c4.sha,c4.read,c4.save,c4.tree,c4.append
BASE=c4.BASE; HARD=datetime(2026,11,29,12); DEADLINE=HARD
ARMS=['c4pa_cutlow','c4pa_cuthigh']
PATHS={'osfinal':BASE,'osp7b2':'my_agents/_checkpoints/osp7b2.yaml',**{n:c4.path(n) for n in ARMS},'cycle5final':'my_agents/_sweep/finals/combo/cycle5final.yaml'}
SIG=c4.old.SIG

def status(s):append(R/'cycle5_status.txt',datetime.now().isoformat(timespec='seconds')+' '+s)
def record(s):
 status(s);append('lab/FINALS_PLAN.md',s)
def cf(rd):return str(C/f'cycle5_{rd}.txt')
def idle():
 c4.idle();assert c4.old.predecessor_done((R/'cycle4_status.txt').read_text(encoding='utf-8'))
def region(c):return ('perch attack' if c[2]=='blue' else 'perch defence') if c[3]=='perch_offense' else c[3]
def fresh(rng,used,mod=None):
 while True:
  s=rng.randrange(100000,2**32)
  if mod is not None:s=s-s%4+mod
  if s not in used:used.add(s);return s

def new_opponents(prefix,seeds):
 opponents=[]
 for family,builder,num,s in zip(('rf','adv','b2b'),('mk_realfam','mk_bfadv','mk_b2bfam'),(6,5,5),seeds):
  out=f'lab/archetypes/{prefix}_{family}';assert not Path(out).exists()
  subprocess.run([os1.PY,f'lab/r2_tools/{builder}.py','--n',str(num),'--seed',str(s),'--out',out],check=True)
  members=[p for p,_ in os1.league.read_list(out+'.txt')];assert len(members)==num
  opponents.extend((p,'G') for p in members)
 def semantic(p):
  t=c4.old.yaml.load(Path(p).read_text(encoding='utf-8'),Loader=c4.old.yaml.CSafeLoader);t.pop('agent_name',None);return json.dumps(t,sort_keys=True)
 selected={Path(p).resolve() for p,_ in opponents};sigs={semantic(p) for p,_ in opponents};assert len(sigs)==16
 assert not any(semantic(p) in sigs for p in Path('lab/archetypes').rglob('*.yaml') if p.resolve() not in selected)
 return opponents

def final_cells(opponents,salt,used):
 rng=random.Random(salt);rows=[]
 for o,label in opponents:
  for sc,count in [('neutral_duel',1),('butterfly',1),('perch_offense',2),('back_to_back',4)]:
   for j in range(count):
    s=fresh(rng,used,j if sc=='back_to_back' else None)
    for side in ('blue','red'):rows.append(((o,s,side,sc),label))
 assert len(rows)==256;return rows

def writecells(f,rows):
 assert not Path(f).exists();Path(f).write_text(''.join(' '.join(map(str,c))+' # '+g+'\n' for c,g in rows),encoding='utf-8')
def freeze(f,paths,extra=None):
 save(f,{'env':os1.league.env_fingerprint(),'sha256':{str(p):sha(p) for p in paths},**(extra or {})})
def verify(f=C/'cycle5_frozen.json'):
 m=read(f);assert 'AICOMBAT_WEZ_SCHEDULE' not in os.environ
 assert m['env']==os1.league.env_fingerprint();assert all(sha(p)==h for p,h in m['sha256'].items()),'frozen input changed'
 return m

def prepare():
 idle();assert sha(BASE)==c4.BASESHA
 a,b=tree(PATHS['osp7b2']),tree(BASE)
 assert a['selector'][4:]==b['selector'][4:] and a.get('doctrine')==b.get('doctrine')
 differences=[]
 def diff(x,y,p=''):
  if isinstance(x,dict) and isinstance(y,dict):
   assert x.keys()==y.keys()
   for k in x:diff(x[k],y[k],p+'/'+str(k))
  elif isinstance(x,list) and isinstance(y,list):
   assert len(x)==len(y)
   for i,(u,v) in enumerate(zip(x,y)):diff(u,v,p+'/'+str(i))
  elif x!=y:differences.append((p,x,y))
 aa=copy.deepcopy(a);bb=copy.deepcopy(b);aa.pop('agent_name');bb.pop('agent_name');diff(aa,bb)
 assert len(differences)==4 and all(p.endswith('/lead_time_s') and x==.5 and y==.3 for p,x,y in differences)
 for n in ARMS:
  t=tree(PATHS[n]);assert [i for i,(u,v) in enumerate(zip(b['selector'],t['selector'])) if u!=v]==[15]
  t['selector'][15]=copy.deepcopy(b['selector'][15]);t['agent_name']=b['agent_name'];assert t==b
 used=os1.used_seeds();files=[]
 opps=new_opponents('final2',(261129101,261129102,261129103))
 writecells(cf('final2'),final_cells(opps,11387,used));files.append(cf('final2'))
 rng=random.Random(11388);taken=set();stages={}
 specs={'r1':[('mx12',6),('mx13',6),('sa1',4),('adv_dev',4),('rf_dev',4)],
 'r2':[('mx12',6),('mx13',6),('sa1',4),('adv_dev',4),('rf_dev',4)],
 'val':[('adv_val',8),('rf_val',8),('fin10_bfadv',4),('b2b_val',4),('fin10_rf',4),('mx11',4)],
 'gate':[('adv_test',8),('rf_test',8),('fin9_bfadv',4),('b2b_test',4),('fin9_rf',4),('mx10',4)]}
 for rd,spec in specs.items():
  selected=[]
  for pool,num in spec:
   pp=rng.sample([p for p in c4.old.pool([pool]) if p not in taken],num);taken.update(pp)
   selected.extend((p,'H' if pool.startswith(('mx','sa')) else 'G') for p in pp)
  stages[rd]=selected;rows=[]
  for o,g in selected:
   s=fresh(rng,used)
   for side in ('blue','red'):rows.append(((o,s,side,'perch_offense'),g))
  writecells(cf(rd),rows);files.append(cf(rd))
 rows=[]
 for o,g in stages['gate']:
  for sc in ('neutral_duel','perch_offense','butterfly','back_to_back'):
   for j in range(4 if sc=='back_to_back' else 1):
    s=fresh(rng,used,j if sc=='back_to_back' else None)
    for side in ('blue','red'):rows.append(((o,s,side,sc),g))
 writecells(cf('broad'),rows);files.append(cf('broad'))
 # Preserve CYCLE4 archetype gate battery, but use fresh starts and distinct opponents.
 selected=[]
 for pool,num in [('adv12_v',3),('rf12_v',3),('fin11_b2b',2),('fin11_rf',2)]:
  pp=rng.sample([p for p in c4.old.pool([pool]) if p not in taken],num);taken.update(pp);selected.extend(pp)
 rows=[((o,fresh(rng,used),side,sc),'G') for o in selected for sc,side in [('neutral_duel','blue'),('butterfly','red'),('perch_offense','blue'),('perch_offense','red')]]
 writecells(cf('battery'),rows);files.append(cf('battery'))
 deps=[__file__,'lab/r2_tools/cycle4.py','lab/r2_tools/cycle3.py','lab/r2_tools/os1.py','lab/r2_tools/battery.py','lab/league.py','metadata.json',battery.CELLS,
 *[PATHS[n] for n in ('osfinal','osp7b2',*ARMS)],*files,*[c[0] for f in files for c in os1.read_cells(f)],*[o for o,_,_ in battery.read_battery()],
 *['lab/r2_tools/'+x+'.py' for x in ('mk_realfam','mk_bfadv','mk_b2bfam')]]
 freeze(C/'cycle5_frozen.json',deps,{'stage_opponents':stages,'lineage_diff':differences})
 record('CYCLE5 inputs frozen before games: lab/_chk/cycle5_frozen.json; FINAL2 256 pairs/512 games salt11387; B fresh salt11388, both perch sides, R1/R2 48 cells each, VAL/GATE 64 cells each, broad 448 cells, archetype battery40. Four lead-time-only lineage differences verified; PA child15 only verified.')

def job(args,label,limit=None):
 idle();verify();seconds=(min(DEADLINE,HARD)-datetime.now()).total_seconds()
 if limit is not None:seconds=min(seconds,limit)
 if seconds<=0:raise TimeoutError('deadline '+label)
 with (R/f'cycle5_{label}.log').open('a',encoding='utf-8') as log:
  p=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT);status(f'child {p.pid} {label} timeout {seconds:.0f}s')
  try:code=p.wait(timeout=seconds)
  except subprocess.TimeoutExpired:
   subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],stdout=log,stderr=log,check=True);p.wait();raise TimeoutError('incomplete '+label)
 if code:raise RuntimeError(label+' exit '+str(code))
 verify()
def play(f,names,label,limit=None):
 status('run '+label+' '+','.join(names));out=R/('final2.jsonl' if label=='final2' else f'cycle5_{label}.jsonl')
 job([os1.PY,'lab/league.py','--cells',f,'--out',str(out),'--workers','8','--fast',*[PATHS[n] for n in names]],label,limit)
 d=os1.load(out);cl=os1.read_cells(f);assert all((n,c[:4]) in d and d[n,c[:4]]['condition']!='error' for n in names for c in cl)
 return d,cl

def compare(d,cl,a,b):
 def measure(n):
  rows=[d[n,c[:4]] for c in cl];cnt=Counter(r['tag'] for r in rows)
  return {'points':sum(r['points'] for r in rows),'WDLX':{t:cnt[t] for t in 'WDLX'},'hp_margin':mean(os1.hp(r) for r in rows),'own_hp':mean(r['hp_me'] for r in rows),'kills':sum(r['kill'] for r in rows),'deck':sum(os1.deck(r) for r in rows)}
 x,y=measure(a),measure(b)
 return {'n':len(cl),a:x,b:y,'dpoints':y['points']-x['points'],'dHP':y['hp_margin']-x['hp_margin'],
 'identical':sum(all(d[a,c[:4]][f]==d[b,c[:4]][f] for f in SIG) for c in cl),
 'point_CI_per_game':os1.boot_opp(cl,lambda c:d[b,c[:4]]['points']-d[a,c[:4]]['points'])}
def historic(n,label):
 job([os1.PY,'lab/r2_tools/battery.py',PATHS[n],label,'--workers','8'],label)
 assert read(R/(label+'.prov.json'))==battery.stamp(PATHS[n])
 rows=read(R/(label+'.json'))['rows'];assert len(rows)==40 and all(x['condition']!='error' for x in rows)
 return sum(x['points'] for x in rows)
def task_a():
 global DEADLINE
 DEADLINE=min(HARD,datetime.now()+timedelta(minutes=45))
 try:
  d,cl=play(cf('final2'),['osp7b2','osfinal'],'final2');groups=defaultdict(list)
  for c in cl:groups[region(c)].append(c)
  roles={g:compare(d,v,'osp7b2','osfinal') for g,v in groups.items()};total=compare(d,cl,'osp7b2','osfinal')
  identity=all(v['identical']==v['n'] for g,v in roles.items() if g!='back_to_back')
  result={'complete':True,'passed':identity and roles['back_to_back']['dpoints']>=0,'total':total,'roles':roles,'checks':{'non_b2b_identity':identity,'b2b_points':roles['back_to_back']['dpoints']>=0},'battery':None}
  save(R/'final2_summary.json',result)
  if not identity:result['battery']=historic('osfinal','final2_batt_osfinal');save(R/'final2_summary.json',result)
  record('FINAL2 '+('PASS' if result['passed'] else 'FAIL')+' '+json.dumps(result))
 except TimeoutError as e:
  save(R/'final2_summary.json',{'complete':False,'passed':False,'reason':str(e)});record('FINAL2 incomplete within45min; no confirmation; '+str(e))

def metrics(d,cl,n):
 dd=dict(d)
 for c in cl:dd['c4base',c[:4]]=d['osfinal',c[:4]]
 return c4.metrics(dd,cl,n)
def good(s):return c4.good(s,'pa')
def split(cl):return [c for c in cl if region(c)=='perch attack'],[c for c in cl if region(c)!='perch attack']
def task_b():
 global DEADLINE
 DEADLINE=min(HARD-timedelta(minutes=90),datetime.now()+timedelta(hours=3));status('B started; search/gate deadline '+DEADLINE.isoformat())
 names=ARMS[:]
 for rd in ('r1','r2','val','gate'):
  d,cl=play(cf(rd),['osfinal']+names,'pa_'+rd,1500 if rd=='r1' else None);attack,other=split(cl)
  scores={n:metrics(d,attack,n) for n in names};checks={}
  for n in names:
   checks[n]=good(scores[n]) and metrics(d,other,n)['identical'] and (rd not in ('val','gate') or metrics(d,[c for c in attack if c[4]=='G'],n)['dpts']>0)
  save(R/f'cycle5_pa_{rd}_summary.json',{'scores':scores,'passed':checks,'defence_identity':{n:metrics(d,other,n)['identical'] for n in names}})
  record('CYCLE5 PA '+rd+' '+json.dumps(scores)+' eligible '+json.dumps(checks))
  names=sorted([n for n in names if checks[n]],key=lambda n:(-scores[n]['dpts'],-scores[n]['dhp'],n))[:2 if rd=='r1' else 1]
  if not names:save(R/'cycle5_winner.json',{'winner':None,'rejected_stage':rd});return
 n=names[0];d,cl=play(cf('broad'),['osfinal',n],n+'_broad');attack,other=split(cl);groups=defaultdict(list)
 for c in cl:groups[region(c)].append(c)
 roles={g:metrics(d,v,n) for g,v in groups.items()}
 checks={'attack':good(metrics(d,attack,n)),'identity':metrics(d,other,n)['identical'],'roles':all(s['dpts']>=0 and s['dhp']>=0 and s['deck_v']<=s['deck_b'] for s in roles.values())}
 pts=None
 if all(checks.values()):
  bd,bc=play(cf('battery'),[n],'archetype_battery_'+n);pts=sum(bd[n,c[:4]]['points'] for c in bc)
 checks['archetype_battery']=pts is not None and pts>=117
 save(R/f'cycle5_{n}_gate.json',{'checks':checks,'roles':roles,'battery':pts,'passed':all(checks.values())})
 save(R/'cycle5_winner.json',{'winner':n if all(checks.values()) else None})
 if all(checks.values()):final(n)

def final(n):
 global DEADLINE
 DEADLINE=min(HARD,datetime.now()+timedelta(minutes=90));t=tree(BASE);arm=tree(PATHS[n]);t['selector'][15]=copy.deepcopy(arm['selector'][15]);t['agent_name']='cycle5final'
 p=Path(PATHS['cycle5final']);assert not p.exists();p.write_text(c4.old.yaml.safe_dump(t,sort_keys=False),encoding='utf-8')
 from aircombat.engine.factory import load_policy
 load_policy(str(p));opps=new_opponents('cycle5_final',(261129111,261129112,261129113));f=cf('final');writecells(f,final_cells(opps,11389,os1.used_seeds()))
 manifest=C/'cycle5_final_frozen.json';freeze(manifest,[p,f,*[o for o,_ in opps]])
 record('CYCLE5 final frozen: salt11389; 16 NEW semantic-unique archetypes; 512 games; '+sha(p))
 d,cl=play(f,['osfinal','cycle5final'],'final');s=compare(d,cl,'osfinal','cycle5final');attack,other=split(cl);groups=defaultdict(list)
 for c in cl:groups[region(c)].append(c)
 roles={g:metrics(d,v,'cycle5final') for g,v in groups.items()}
 a,b=s['osfinal'],s['cycle5final'];checks={'rank':(b['points'],b['hp_margin'],b['kills'])>(a['points'],a['hp_margin'],a['kills']),
 'roles':all(v['dpts']>=0 and v['deck_v']<=v['deck_b'] for v in roles.values()),'identity':metrics(d,other,'cycle5final')['identical']}
 md,mc=play(cf('broad'),['cycle5final'],'merge_identity');ref=os1.load(R/f'cycle5_{n}_broad.jsonl')
 checks['owner_identity']=all(all(md['cycle5final',c[:4]][f]==ref[n,c[:4]][f] for f in SIG) for c in mc)
 pts=historic('cycle5final','cycle5_batt_final');checks['historic_battery']=pts>=117;verify(manifest)
 result={'passed':all(checks.values()),'checks':checks,'total':s,'roles':roles,'battery':pts,'file':str(p),'sha256':sha(p)}
 save(R/'cycle5_final_summary.json',result);record('CYCLE5 FINAL '+json.dumps(result))

def run():
 import msvcrt
 handles=[]
 for name in ('cycle5','cycle4','cycle4_game'):
  f=open(R/(name+'.lock'),'a+b');f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1);handles.append(f)
 assert not (R/'cycle5_started.json').exists(),'consumed run'
 idle();verify();save(R/'cycle5_started.json',{'pid':os.getpid(),'start':datetime.now().isoformat()})
 try:task_a();task_b()
 except BaseException:
  record('CYCLE5 stopped; no incomplete promotion: '+traceback.format_exc());raise
 finally:status('daemon done')
if __name__=='__main__':
 if sys.argv[1]=='prepare':prepare()
 else:run()
