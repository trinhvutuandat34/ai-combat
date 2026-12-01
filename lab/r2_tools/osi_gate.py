"""CYCLE6 conditional OSI gate/final. No games before terminal OSI AND PID17732 exit."""
from pathlib import Path
from datetime import datetime,timedelta
from collections import defaultdict
import copy,json,os,random,re,subprocess,sys,time,traceback
import os1,battery,cycle4 as c4,cycle5 as c5
R=c4.R;C=c4.C;BASE=c4.BASE
sha,read,save,tree,append=c4.sha,c4.read,c4.save,c4.tree,c4.append
CAND='my_agents/_sweep/finals/combo/osfbf.yaml'
ARMS={'osfinal':BASE,'osfbf':CAND}
FROZEN=C/'osi_gate_frozen.json';SELECTED=C/'osi_gate_selected.json'
GATE=C/'osi_gate_broad.txt';FINAL=C/'osi_gate_final.txt'
HARD=datetime(2026,11,29,11,30);STOP=HARD-timedelta(minutes=5)
DEADLINE=STOP

def status(s):append(R/'osi_gate_status.txt',datetime.now().isoformat(timespec='seconds')+' '+s)
def record(s):status(s);append('lab/FINALS_PLAN.md',s)
def barrier(ps=None):
 ps=c4.processes() if ps is None else ps
 p=R/'osi_status.txt'
 return 17732 not in ps and p.exists() and any(re.search(r'\bdaemon done\b',s) for s in p.read_text(encoding='utf-8-sig').splitlines())
def other_python(ps):
 allowed={os.getpid()};p=os.getpid()
 while p in ps and ps[p][0] not in allowed:p=ps[p][0];allowed.add(p)
 return {p:e for p,(_,e) in ps.items() if e.startswith('python') and p not in allowed}
def wait_idle():
 while True:
  ps=c4.processes()
  if barrier(ps) and not other_python(ps):return
  if datetime.now()>=DEADLINE:raise TimeoutError('barrier/other Python processes did not clear')
  time.sleep(5)
def semantic(p):
 t=c4.old.yaml.load(Path(p).read_text(encoding='utf-8'),Loader=c4.old.yaml.CSafeLoader);t.pop('agent_name',None)
 return json.dumps(t,sort_keys=True)
def generate(prefix,counts,seeds):
 result=[]
 for family,builder,n,s in zip(('rf','adv','b2b'),('mk_realfam','mk_bfadv','mk_b2bfam'),counts,seeds):
  out=f'lab/archetypes/{prefix}_{family}';assert not Path(out).exists()
  subprocess.run([os1.PY,f'lab/r2_tools/{builder}.py','--n',str(n),'--seed',str(s),'--out',out],check=True)
  members=[p for p,_ in os1.league.read_list(out+'.txt')];assert len(members)==n
  result.extend((p,family) for p in members)
 return result

def prepare():
 assert not FROZEN.exists();assert sha(BASE)==c4.BASESHA
 gate=generate('osi_gate',(12,10,10),(261129121,261129122,261129123))
 final=generate('osfbf_final',(6,5,5),(261129131,261129132,261129133))
 allopps=gate+final;selected={Path(p).resolve() for p,_ in allopps};signatures={semantic(p) for p,_ in allopps}
 assert len(signatures)==48
 assert not any(semantic(p) in signatures for p in Path('lab/archetypes').rglob('*.yaml') if p.resolve() not in selected)
 used=os1.used_seeds();rng=random.Random(11395);rows=[]
 for o,_ in gate:
  for sc in ('neutral_duel','perch_offense','butterfly','back_to_back'):
   for j in range(4 if sc=='back_to_back' else 1):
    s=c5.fresh(rng,used,j if sc=='back_to_back' else None)
    for side in ('blue','red'):rows.append(((o,s,side,sc),'G'))
 assert len(rows)==448;c5.writecells(GATE,rows)
 import osfinal_eval as ev
 ev.SALT=11394;rows=list(ev.final_cells(final,used));assert len(rows)==256
 c5.writecells(FINAL,[(c,'G') for c,_ in rows])
 deps=[__file__,'lab/r2_tools/osi.py','lab/r2_tools/os1.py','lab/r2_tools/cycle3.py','lab/r2_tools/cycle4.py','lab/r2_tools/cycle5.py','lab/r2_tools/osfinal_eval.py',
 'lab/league.py','lab/r2_tools/battery.py','metadata.json',BASE,GATE,FINAL,battery.CELLS,
 *[p for p,_ in allopps],*[o for o,_,_ in battery.read_battery()],
 *[f'lab/r2_tools/{b}.py' for b in ('mk_realfam','mk_bfadv','mk_b2bfam')],
 *[f'my_agents/_sweep/finals/osi/osih0{i}.yaml' for i in (1,2,3)],*['lab/_chk/osi_'+r+'.txt' for r in ('r1','r2','val')]]
 c5.freeze(FROZEN,deps,{'gate_opponents':gate,'final_opponents':final,'gate_salt':11395,'final_salt':11394})
 record('CYCLE6 OSI gate inputs frozen BEFORE games: lab/_chk/osi_gate_frozen.json; 32 NEW non-mx gate archetypes/448 pairs/896 games; independent16 NEW final archetypes/256 pairs/512 games; salts gate11395/final11394; waiting for OSI terminal marker AND PID17732 gone.')

def verify():
 c5.verify(FROZEN)
 if SELECTED.exists():c5.verify(SELECTED)
def select():
 p=R/'osi_winner.txt';assert p.exists(),'terminal OSI lacks winner file'
 name=p.read_text(encoding='utf-8-sig').strip()
 if name.lower()=='none':return None
 assert name in ('osih01','osih02','osih03'),('unexpected winner',name)
 source=f'my_agents/_sweep/finals/osi/{name}.yaml';src=tree(source);base=tree(BASE)
 assert len(src['selector'])==len(base['selector'])
 assert [i for i,(a,b) in enumerate(zip(src['selector'],base['selector'])) if a!=b]==[4]
 check=copy.deepcopy(src);check['selector'][4]=copy.deepcopy(base['selector'][4]);check['agent_name']=base['agent_name'];assert check==base
 # Verify complete VAL evidence against OSI's registered selection rule.
 d=os1.load(R/'osi.jsonl');cl=os1.read_cells('lab/_chk/osi_val.txt');s=os1.stats(d,name,cl,'osfinal')
 assert all((n,c[:4]) in d and d[n,c[:4]]['condition']!='error' for n in ('osfinal',name) for c in cl)
 assert s['miss']==0 and s['F']>0 and s['dG']>=-.02 and s['dhp']>=0 and s['deck_v']<=s['deck_b'] and s['dn']<=s['up']+1
 assert not Path(CAND).exists(),'consumed candidate path; manual audit required'
 candidate=copy.deepcopy(src);candidate['agent_name']='osfbf';Path(CAND).write_text(c4.old.yaml.safe_dump(candidate,sort_keys=False),encoding='utf-8')
 from aircombat.engine.factory import load_policy
 load_policy(CAND);check=tree(CAND);check['agent_name']=src['agent_name'];assert check==src
 c5.freeze(SELECTED,[CAND,source,p,R/'osi.jsonl'],{'winner':name,'val':s})
 record('CYCLE6 selected '+name+'; osfbf only agent_name differs from winner; only child4 differs from osfinal; candidate SHA256 '+sha(CAND))
 return name

def descendants(ps,root):
 found={root}
 while True:
  new=found|{p for p,(parent,_) in ps.items() if parent in found}
  if new==found:return found
  found=new

def drain(p,tracked,log):
 # A non-zero taskkill is benign if the exact child already exited. Never check=True.
 if p.poll() is None:
  subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],stdout=log,stderr=log,check=False)
 while True:
  ps=c4.processes();live=tracked.intersection(ps)
  if p.poll() is not None and not live:return
  if datetime.now()>=HARD:
   raise RuntimeError('timeout cleanup could not prove child tree stopped; no further jobs allowed')
  # Only exact captured descendants, never the OSI predecessor or unrelated jobs.
  for pid in live:
   if pid!=17732:subprocess.run(['taskkill','/PID',str(pid),'/T','/F'],stdout=log,stderr=log,check=False)
  time.sleep(2)

def job(args,label):
 wait_idle();verify();seconds=(min(DEADLINE,STOP)-datetime.now()).total_seconds()
 if seconds<=0:raise TimeoutError('stage budget exhausted before '+label)
 with (R/f'osi_gate_{label}.log').open('a',encoding='utf-8') as log:
  p=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT);tracked={p.pid};status(f'child {p.pid} {label}; remaining stage budget {seconds:.0f}s')
  end=time.monotonic()+seconds
  while p.poll() is None:
   tracked.update(descendants(c4.processes(),p.pid))
   if time.monotonic()>=end:
    status('timeout '+label+'; stopping only captured child tree');drain(p,tracked,log)
    raise TimeoutError(label+' exceeded registered stage budget; incomplete panels never pass')
   time.sleep(2)
  # Some Windows launchers exit before descendants. Wait rather than start a second job.
  while tracked.intersection(c4.processes()):
   if time.monotonic()>=end:drain(p,tracked,log);raise TimeoutError(label+' descendant overrun')
   time.sleep(2)
  if p.returncode:raise RuntimeError(label+' exited '+str(p.returncode))
 verify()

def play(cells,label):
 out=R/f'osi_gate_{label}.jsonl'
 job([os1.PY,'lab/league.py','--cells',str(cells),'--out',str(out),'--workers','8','--fast',BASE,CAND],label)
 d=os1.load(out);cl=os1.read_cells(str(cells))
 assert all((n,c[:4]) in d and d[n,c[:4]]['condition']!='error' for n in ARMS for c in cl)
 return d,cl

def report(d,cl):
 groups=defaultdict(list)
 for c in cl:groups[c5.region(c)].append(c)
 roles={g:c5.compare(d,v,'osfinal','osfbf') for g,v in groups.items()}
 total=c5.compare(d,cl,'osfinal','osfbf')
 # Include means and CI explicitly in points per game.
 for s in [total,*roles.values()]:s['dpts']=s['dpoints']/s['n']
 return total,roles

def run():
 global DEADLINE
 import msvcrt
 lock=open(R/'osi_gate.lock','a+b');lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
 assert not (R/'osi_gate_started.json').exists(),'consumed chain'
 save(R/'osi_gate_started.json',{'pid':os.getpid(),'time':datetime.now().isoformat()})
 try:
  verify();status('waiting: OSI daemon done AND PID17732 gone; no games')
  while not barrier():
   if datetime.now()>=STOP:raise TimeoutError('OSI barrier exceeded launch window')
   time.sleep(10)
  verify();winner=select()
  if winner is None:
   save(R/'osi_gate_summary.json',{'passed':False,'reason':'no OSI winner'})
   status('no OSI winner; daemon done');return
  # Reserve full final hour and cleanup margin; do not shorten a late gate silently.
  if datetime.now()+timedelta(minutes=135)>STOP:raise TimeoutError('not enough time for full gate/final budgets before11:30')
  DEADLINE=datetime.now()+timedelta(minutes=75)
  d,cl=play(GATE,'broad');total,roles=report(d,cl);bf=roles['butterfly']
  checks={'non_bf_identity':all(s['identical']==s['n'] for g,s in roles.items() if g!='butterfly'),
          'bf_points':bf['dpts']>=0,'bf_hp':bf['dHP']>=-1,'bf_deck':bf['osfbf']['deck']<=bf['osfinal']['deck']}
  pts=None
  if all(checks.values()):
   tag='osi_gate_battery';job([os1.PY,'lab/r2_tools/battery.py',CAND,tag,'--workers','8'],'battery')
   assert read(R/(tag+'.prov.json'))==battery.stamp(CAND)
   rows=read(R/(tag+'.json'))['rows'];assert len(rows)==40 and all(r['condition']!='error' for r in rows)
   pts=sum(r['points'] for r in rows)
  checks['battery']=pts is not None and pts>=117
  result={'passed':all(checks.values()),'checks':checks,'total':total,'roles':roles,'battery':pts}
  save(R/'osi_gate_summary.json',result);record('CYCLE6 OSI GATE '+json.dumps(result))
  if not result['passed']:return
  DEADLINE=min(STOP,datetime.now()+timedelta(minutes=60));d,cl=play(FINAL,'final');total,roles=report(d,cl);bf=roles['butterfly']
  checks={'points_strict':total['dpoints']>0,'non_bf_identity':all(s['identical']==s['n'] for g,s in roles.items() if g!='butterfly'),
          'bf_deck':bf['osfbf']['deck']<=bf['osfinal']['deck']}
  result={'passed':all(checks.values()),'checks':checks,'total':total,'roles':roles,'file':CAND,'sha256':sha(CAND),'battery':pts}
  save(R/'osfbf_final_summary.json',result);record('CYCLE6 OSFBF FINAL '+json.dumps(result))
 except BaseException:
  record('CYCLE6 OSI gate stopped; retain osfinal; '+traceback.format_exc());raise
 finally:append(R/'osi_gate_status.txt','daemon done')

if __name__=='__main__':
 if sys.argv[1]=='prepare':prepare()
 else:run()
