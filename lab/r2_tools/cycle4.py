"""CYCLE4: registered owner-local conversion, sequential bounded game jobs."""
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict
import copy, ctypes, json, os, random, subprocess, sys, time, traceback
import cycle3 as old
import os1
R=Path('lab/results'); C=Path('lab/_chk'); OUT=Path('my_agents/_sweep/finals/cycle4')
BASE='my_agents/_checkpoints/osfinal.yaml'
BASESHA='5bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17'
OWN={'bf':[4],'pa':list(range(7,24))}
ARMS={'bf':['c4bf_press14','c4bf_press60'],'pa':['c4pa_cutlow','c4pa_cuthigh']}
sha,read,save,tree,append=old.sha,old.read,old.save,old.tree,old.append
HARD=datetime(2026,11,29,14,0)
DEADLINE=HARD

def status(s):append(R/'cycle4_status.txt',datetime.now().isoformat(timespec='seconds')+' '+s)
def record(s):
    status(s)
    for p in ('lab/FINALS_PLAN.md','lab/FINALS_REPORT.md'):append(p,s)
def path(n):return str((Path('my_agents/_sweep/finals/combo') if n=='cycle4final' else OUT)/(n+'.yaml'))
def cf(g,rd):return str(C/f'cycle4_{g}_{rd}.txt')
def cond(n,**kw):return {'condition':{'name':n,**kw}}
def inv(n):return {'inverter':n}
def write(n,t):
    from aircombat.engine.factory import load_policy
    t=copy.deepcopy(t);t['agent_name']=n
    txt=old.yaml.safe_dump(t,sort_keys=False);p=Path(path(n));p.parent.mkdir(exist_ok=True)
    if p.exists():assert p.read_text(encoding='utf-8')==txt
    else:p.write_text(txt,encoding='utf-8')
    load_policy(str(p));return t

def variant(src,g,n):
    t=copy.deepcopy(src)
    if g=='bf':
        sel=t['selector'][4]['sequence'][1]['selector']
        neutral=src['selector'][5]['sequence'][1]['selector']
        tail=copy.deepcopy(neutral[6:])
        assert [x[2] for x in os1.items(tail)]==['overshoot_control','one_circle_slow','press_always']
        count=0
        for i,(_,seq,name) in enumerate(os1.items(sel)):
            if name not in ('gun_track','ho_reg2','ho_pure','headon_stable_low','approach_lead5'):continue
            gate=[cond('elapsed',min_s=14),cond('is_head_on',hca_deg=120)]
            if n.endswith('60'):gate.append(cond('low_health',hp=60.000001)) # DSL uses strict <
            original=copy.deepcopy(sel[i])
            sel[i]={'selector':[{'sequence':[*gate,*copy.deepcopy(seq[:-1]),{'selector':copy.deepcopy(tail)}]},original]}
            count+=1
        assert count==5 and sel[:4]==src['selector'][4]['sequence'][1]['selector'][:4]
    else:
        # Late undamaged offensive ATA band is the DSL-observable orbit proxy.
        # No condition history primitive exists; do not claim sustained detection.
        gate=[cond('elapsed',min_s=120),inv(cond('low_health',hp=100)),
              cond('is_offensive',aspect_deg=60),cond('nose_far',ata_deg=30),inv(cond('nose_far',ata_deg=50)),
              inv(cond('low_altitude',floor_ft=4500,lookahead_s=5)),inv(cond('foe_above',min_ft=500))]
        action={'action':{'name':n,'pursuit':'lead','lead_time_s':1.0,'g_burst':1.0,'g_full_ata_deg':20,
                          'aim_above_ft':-500 if n.endswith('low') else 500}}
        original=copy.deepcopy(t['selector'][15])
        t['selector'][15]={'selector':[{'sequence':[*gate,action]},original]}
        assert t['selector'][7:15]==src['selector'][7:15]
    assert len(t['selector'])==len(src['selector']) and t.get('doctrine')==src.get('doctrine')
    assert all(a==b for i,(a,b) in enumerate(zip(src['selector'],t['selector'])) if i not in OWN[g])
    return t

def processes():
    from ctypes import wintypes as w
    class P(ctypes.Structure):
        _fields_=[('size',w.DWORD),('usage',w.DWORD),('pid',w.DWORD),('heap',ctypes.c_size_t),('module',w.DWORD),('threads',w.DWORD),('parent',w.DWORD),('priority',w.LONG),('flags',w.DWORD),('exe',w.WCHAR*260)]
    k=ctypes.WinDLL('kernel32',use_last_error=True)
    k.CreateToolhelp32Snapshot.restype=w.HANDLE
    k.Process32FirstW.argtypes=[w.HANDLE,ctypes.POINTER(P)];k.Process32NextW.argtypes=[w.HANDLE,ctypes.POINTER(P)]
    k.CloseHandle.argtypes=[w.HANDLE]
    h=k.CreateToolhelp32Snapshot(2,0);assert h!=ctypes.c_void_p(-1).value
    p=P();p.size=ctypes.sizeof(P);result={}
    try:
        ok=k.Process32FirstW(h,ctypes.byref(p));assert ok
        while ok:
            result[p.pid]=(p.parent,p.exe.lower());ok=k.Process32NextW(h,ctypes.byref(p))
    finally:k.CloseHandle(h)
    return result

def idle():
    ps=processes();allowed={os.getpid()};p=os.getpid()
    while p in ps and ps[p][0] not in allowed:
        p=ps[p][0];allowed.add(p)
    others={p:e for p,(_,e) in ps.items() if e.startswith('python') and p not in allowed}
    assert not others,('another Python process: no game launch',others)
    assert old.predecessor_done((R/'cycle3_status.txt').read_text(encoding='utf-8'))

def prepare():
    assert sha(BASE)==BASESHA;idle();OUT.mkdir(exist_ok=True)
    assert not (C/'cycle4_frozen.json').exists(),'already registered'
    src=write('c4base',tree(BASE))
    for g,names in ARMS.items():
        for n in names:write(n,variant(src,g,n))
    used=os1.used_seeds();rng=random.Random(11385)
    def seed(mod=None):
        while True:
            s=rng.randrange(100000,2**32)
            if mod is not None:s=s-s%4+mod
            if s not in used:used.add(s);return s
    files=[];taken=set()
    def choose(spec):
        out=[]
        for pool,num in spec:
            available=[p for p in old.pool([pool]) if p not in taken]
            chosen=rng.sample(available,num);taken.update(chosen)
            out.extend((p,'H' if pool.startswith(('mx','sa')) else 'G') for p in chosen)
        return out
    specs={
      'r1':[('mx12',6),('mx13',6),('sa1',4),('adv_dev',4),('rf_dev',4)],
      'r2':[('mx12',6),('mx13',6),('sa1',4),('adv_dev',4),('rf_dev',4)],
      'val':[('adv_val',8),('rf_val',8),('fin10_bfadv',4),('b2b_val',4),('fin10_rf',4),('mx11',4)],
      'gate':[('adv_test',8),('rf_test',8),('fin9_bfadv',4),('b2b_test',4),('fin9_rf',4),('mx10',4)]}
    stages={rd:choose(spec) for rd,spec in specs.items()}
    def cells(p,rows):
        Path(p).write_text(''.join(' '.join(map(str,c))+' # '+label+'\n' for c,label in rows),encoding='utf-8');files.append(p)
    for g in OWN:
        for rd,opps in stages.items():
            rows=[]
            for o,label in opps:
                s=seed()
                for side in (('blue','red') if g=='bf' else ('blue',)):
                    rows.append(((o,s,side,'butterfly' if g=='bf' else 'perch_offense'),label))
            cells(cf(g,rd),rows)
    rows=[]
    for o,label in stages['gate']:
        for sc in ('neutral_duel','perch_offense','butterfly','back_to_back'):
            for j in range(4 if sc=='back_to_back' else 1):
                s=seed(j if sc=='back_to_back' else None)
                for side in ('blue','red'):rows.append(((o,s,side,sc),label))
    cells(cf('all','gate'),rows)
    # 40-game archetype-only replacement, not the replay-fitted historical battery.
    rows=[]
    for o,label in choose([('adv12_v',3),('rf12_v',3),('fin11_b2b',2),('fin11_rf',2)]):
        for sc,side in [('neutral_duel','blue'),('butterfly','red'),('perch_offense','blue'),('perch_offense','red')]:
            rows.append(((o,seed(),side,sc),label))
    cells(cf('battery','gate'),rows)
    deps=[__file__,'lab/r2_tools/cycle3.py','lab/r2_tools/os1.py','lab/league.py','lab/r2_tools/osp7b2_eval.py',
          'lab/r2_tools/mk_realfam.py','lab/r2_tools/mk_bfadv.py','lab/r2_tools/mk_b2bfam.py',BASE,'metadata.json',*files,*OUT.glob('*.yaml'),
          *(c[0] for f in files for c in os1.read_cells(f))]
    save(C/'cycle4_frozen.json',{'arms':ARMS,'env':os1.league.env_fingerprint(),'sha256':{str(p):sha(p) for p in deps},'stage_opponents':stages})
    record('CYCLE4 frozen before first game: salt 11385; BASE '+BASESHA+'; arms '+json.dumps(ARMS)+'; manifest lab/_chk/cycle4_frozen.json; r1 BF 144 games, PA 72 games; r2 same; VAL 64 BF/32 PA pairs (87.5% non-mx); broad GATE 448 pairs; archetype battery 40 games. All stage opponent paths disjoint; all starts fresh.')

def verify():
    d=read(C/'cycle4_frozen.json');assert 'AICOMBAT_WEZ_SCHEDULE' not in os.environ
    assert d['env']==os1.league.env_fingerprint() and all(sha(p)==h for p,h in d['sha256'].items())
    return d

def job(args,label,limit=None):
    idle();verify();seconds=(min(DEADLINE,HARD)-datetime.now()).total_seconds()
    if limit is not None:seconds=min(seconds,limit)
    if seconds<=0:raise TimeoutError('budget exhausted before '+label)
    with (R/f'cycle4_{label}.log').open('a',encoding='utf-8') as log:
        p=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT)
        status(f'child {p.pid} {label} timeout {seconds:.0f}s')
        try:code=p.wait(timeout=seconds)
        except subprocess.TimeoutExpired:
            subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],stdout=log,stderr=log,check=True)
            p.wait();raise TimeoutError(label+' incomplete panel; reject, never promote partial rows')
    if code:raise RuntimeError(label+' failed '+str(code))
    verify()

def play(cells,names,label,limit=None):
    out=str(R/f'cycle4_{label}.jsonl');status('run '+label+' '+','.join(names))
    job([os1.PY,'lab/league.py','--cells',cells,'--out',out,'--workers','8','--fast',*[path(n) for n in names]],label,limit)
    d=os1.load(out);cl=os1.read_cells(cells)
    assert all((n,c[:4]) in d and d[n,c[:4]]['condition']!='error' for n in names for c in cl)
    return d,cl

def metrics(d,cl,n):
    # Reuse audited metrics, remapping only the baseline identifier.
    mapped=dict(d)
    for c in cl:mapped['c3base',c[:4]]=d['c4base',c[:4]]
    s=old.metrics(mapped,cl,n)
    s['ld_base']=sum(d['c4base',c[:4]]['tag'] in ('L','D') for c in cl)
    s['ld_cand']=sum(d[n,c[:4]]['tag'] in ('L','D') for c in cl)
    return s

def good(s,g):return old.good(s) and (s['ld_cand']<s['ld_base'] if g=='bf' else s['xcand']<s['xbase'])
def changed(g,c):return c[3]=='butterfly' if g=='bf' else c[3]=='perch_offense' and c[2]=='blue'
def battery(n):
    d,cl=play(cf('battery','gate'),[n],'battery_'+n)
    assert len(cl)==40
    return sum(d[n,c[:4]]['points'] for c in cl)
def gate(g,n):
    d,cl=play(cf('all','gate'),['c4base',n],n+'_broad')
    groups=defaultdict(list)
    import osp7b2_eval as ev
    for c in cl:groups[ev.region(c[:4])].append(c)
    scores={k:metrics(d,v,n) for k,v in groups.items()}
    affected=[c for c in cl if changed(g,c)];untouched=[c for c in cl if not changed(g,c)]
    checks={'affected':good(metrics(d,affected,n),g),'roles':all(s['dpts']>=0 and s['dhp']>=0 and s['deck_v']<=s['deck_b'] for s in scores.values()),
            'identity':metrics(d,untouched,n)['identical']}
    pts=battery(n) if all(checks.values()) else None
    checks['battery']=pts is not None and pts>=117
    save(R/f'cycle4_{n}_gate.json',{'passed':all(checks.values()),'checks':checks,'roles':scores,'battery':pts})
    record('CYCLE4 '+n+' GATE '+json.dumps(checks)+' battery '+str(pts))
    return all(checks.values())

def search(g):
    names=ARMS[g]
    for rd in ('r1','r2','val','gate'):
        try:d,cl=play(cf(g,rd),['c4base']+names,g+'_'+rd,1500 if rd=='r1' else None)
        except TimeoutError:
            if rd!='r1':raise
            record('CYCLE4 '+g+' r1 budget rejection: incomplete panel, no winner');return None,'r1'
        scores={n:metrics(d,cl,n) for n in names}
        save(R/f'cycle4_{g}_{rd}_summary.json',scores)
        record('CYCLE4 '+g+' '+rd+': '+json.dumps(scores))
        keep=[]
        for n,s in scores.items():
            nonmx=[c for c in cl if c[4]=='G']
            if good(s,g) and (rd not in ('val','gate') or metrics(d,nonmx,n)['dpts']>0):keep.append(n)
        names=sorted(keep,key=lambda n:(-scores[n]['dpts'],-scores[n]['dhp'],n))[:2 if rd=='r1' else 1]
        if not names:return None,rd
    return (names[0] if gate(g,names[0]) else None),'gate'

def final(winners):
    global DEADLINE
    claimed=set();t=tree(path('c4base'))
    for g,n in winners.items():
        if not n:continue
        assert not claimed.intersection(OWN[g]);claimed.update(OWN[g]);v=tree(path(n))
        for i in OWN[g]:t['selector'][i]=v['selector'][i]
    if not claimed:record('CYCLE4 no winner; retain read-only osfinal '+BASESHA);return
    DEADLINE=min(HARD,datetime.now()+timedelta(minutes=90));write('cycle4final',t)
    import osp7b2_eval as ev
    opponents=[]
    for family,builder,count,seed in [('rf','mk_realfam',6,26112995),('adv','mk_bfadv',5,26112996),('b2b','mk_b2bfam',5,26112997)]:
        out='lab/archetypes/cycle4_final_'+family
        assert not Path(out+'.txt').exists()
        subprocess.run([os1.PY,'lab/r2_tools/'+builder+'.py','--n',str(count),'--seed',str(seed),'--out',out],check=True)
        opponents.extend((p,family) for p,_ in os1.league.read_list(out+'.txt'))
    def semantic(p):
        v=tree(p);v.pop('agent_name',None);return json.dumps(v,sort_keys=True)
    selected={Path(p).resolve() for p,_ in opponents};sigs={semantic(p) for p,_ in opponents}
    assert len(sigs)==16
    assert not any(semantic(p) in sigs for p in Path('lab/archetypes').rglob('*.yaml') if p.resolve() not in selected)
    ev.SALT=11386;cells=list(ev.final_cells(opponents,os1.used_seeds()));assert len(cells)==256
    f=cf('final','heldout');assert not Path(f).exists()
    Path(f).write_text(''.join(' '.join(map(str,c))+' # G\n' for c,_ in cells),encoding='utf-8')
    frozen={q:sha(q) for q in [f,path('cycle4final'),*[p for p,_ in opponents]]};save(C/'cycle4_final_frozen.json',frozen)
    record('CYCLE4 final frozen: 16 NEW semantic-unique archetypes; salt 11386; 256 pairs/512 games; '+json.dumps(frozen))
    d,cl=play(f,['c4base','cycle4final'],'final');s=metrics(d,cl,'cycle4final')
    groups=defaultdict(list)
    for c in cl:groups[ev.region(c[:4])].append(c)
    roles={k:metrics(d,v,'cycle4final') for k,v in groups.items()}
    untouched=[c for c in cl if not any(n and changed(g,c) for g,n in winners.items())]
    checks={'rank':(s['points_cand'],s['dhp'],sum(d['cycle4final',c[:4]]['kill'] for c in cl))>(s['points_base'],0,sum(d['c4base',c[:4]]['kill'] for c in cl)),
            'roles':all(v['dpts']>=0 and v['deck_v']<=v['deck_b'] for v in roles.values()),'identity':metrics(d,untouched,'cycle4final')['identical']}
    md,mc=play(cf('all','gate'),['cycle4final'],'merge_identity')
    for g,n in winners.items():
        if not n:continue
        ref=os1.load(str(R/f'cycle4_{n}_broad.jsonl'))
        checks['owner_'+g]=all(all(md['cycle4final',c[:4]][k]==ref[n,c[:4]][k] for k in old.SIG) for c in mc if changed(g,c))
    pts=battery('cycle4final');checks['battery']=pts>=117
    assert all(sha(p)==h for p,h in frozen.items())
    save(R/'cycle4_final_summary.json',{'passed':all(checks.values()),'checks':checks,'total':s,'roles':roles,'battery':pts,'file':path('cycle4final'),'sha256':sha(path('cycle4final'))})
    record('CYCLE4 FINAL '+('PASS' if all(checks.values()) else 'FAIL; retain BASE')+' '+json.dumps(checks))

def run():
    global DEADLINE
    import msvcrt
    handles=[]
    for name in ('cycle4','cycle3','cycle2','cycle4_game'):
        f=open(R/(name+'.lock'),'a+b');f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1);handles.append(f)
    assert not (R/'cycle4_started.json').exists(),'consumed run: audit required, do not restart'
    idle();verify();start=datetime.now();DEADLINE=min(HARD-timedelta(minutes=90),start+timedelta(hours=4))
    save(R/'cycle4_started.json',{'pid':os.getpid(),'started':start.isoformat(),'search_gate_deadline':DEADLINE.isoformat(),'hard_deadline':HARD.isoformat()})
    status('single-job chain started; search/gate deadline '+DEADLINE.isoformat())
    try:
        n,stage=search('bf');winners={'bf':n}
        if n is None and stage=='r1':
            status('automatically queue LEVER2');winners['pa']=search('pa')[0]
        save(R/'cycle4_winners.json',winners);final(winners)
    except BaseException:
        record('CYCLE4 stopped; retain BASE; '+traceback.format_exc());raise
    finally:status('daemon done')

if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare()
    elif sys.argv[1]=='check':
        idle();src=tree(BASE)
        for g,names in ARMS.items():
            for n in names:write(n,variant(src,g,n))
        print('4 arms load; ownership and guards pass; process barrier clear')
    else:run()
