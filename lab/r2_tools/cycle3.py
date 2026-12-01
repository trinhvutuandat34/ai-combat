"""Registered late-fight/lead-transfer search. No games before OSFINAL daemon done.
python lab/r2_tools/cycle3.py prepare|run|check
"""
from pathlib import Path
from datetime import datetime
from collections import Counter,defaultdict
import copy,hashlib,json,os,random,subprocess,sys,time,traceback
import yaml
import os1
import battery
R=Path('lab/results'); C=Path('lab/_chk'); OUT=Path('my_agents/_sweep/finals/cycle3')
os1.LOG=str(R/'cycle3.log')
SALT=11380
OWN={'pd':[6],'nu':[5],'pa':list(range(7,24))}
SCEN={'pd':'perch_offense','nu':'neutral_duel','pa':'perch_offense'}
SIG=('tag','points','condition','hp_me','hp_opp','kill','time_s','wez_me','wez_opp','ata_me','ata_opp')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,d):Path(p).write_text(json.dumps(d,indent=2)+'\n',encoding='utf-8')
def append(p,s):
    with Path(p).open('a',encoding='utf-8') as f:f.write('\n'+s+'\n')
def status(s):append(R/'cycle3_status.txt',f'{datetime.now().isoformat(timespec="seconds")} {s}')
def record(s):
    status(s)
    for p in ('lab/FINALS_PLAN.md','lab/FINALS_REPORT.md'):append(p,s)
def path(n):return str((Path('my_agents/_sweep/finals/combo') if n=='cycle3final' else OUT)/(n+'.yaml'))
def write(n,t):
    from aircombat.engine.factory import load_policy
    t=copy.deepcopy(t);t['agent_name']=n
    text=yaml.safe_dump(t,sort_keys=False)
    p=Path(path(n))
    if p.exists():assert p.read_text(encoding='utf-8')==text,p
    else:p.write_text(text,encoding='utf-8')
    load_policy(str(p));return t
def tree(p):return yaml.safe_load(Path(p).read_text(encoding='utf-8'))
def predecessor_done(text):
    lines=[x.strip() for x in text.splitlines() if x.strip()]
    return bool(lines) and lines[-1].split(' ',1)[-1]=='daemon done'
def pid_alive(pid=18364):
    import ctypes
    from ctypes import wintypes
    api=ctypes.WinDLL('kernel32',use_last_error=True)
    api.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD];api.OpenProcess.restype=wintypes.HANDLE
    api.WaitForSingleObject.argtypes=[wintypes.HANDLE,wintypes.DWORD]
    api.CloseHandle.argtypes=[wintypes.HANDLE]
    h=api.OpenProcess(0x100000,False,pid)
    if not h:return ctypes.get_last_error()!=87
    try:return api.WaitForSingleObject(h,0)!=0
    finally:api.CloseHandle(h)
def ready():
    p=R/'cycle2_status.txt'
    return not pid_alive() and p.exists() and predecessor_done(p.read_text(encoding='utf-8'))
def previous_owners():
    p=R/'cycle2_final_summary.json'
    if not p.exists() or not read(p)['passed']:return set()
    import cycle2
    cycle2.verify();os1.LOG=str(R/'cycle3.log')
    final=read(p);assert sha(final['file'])==final['sha256']
    for q,h in read(C/'cycle2_final_frozen.json').items():assert sha(q)==h
    w=read(R/'cycle2_winners.json')
    return {i for g,n in w.items() if n for i in cycle2.OWN[g]}
def base():
    assert ready(),'CYCLE2 process/status barrier not satisfied'
    previous_owners()
    p=R/'cycle2_final_summary.json'
    if p.exists() and read(p)['passed']:return tree(read(p)['file'])
    assert sha('my_agents/_checkpoints/osfinal.yaml')=='5bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17'
    return tree('my_agents/_checkpoints/osfinal.yaml')
def variant(src,group,k):
    assert not set(OWN[group])&previous_owners(),'CYCLE2 ownership conflict'
    t=copy.deepcopy(src)
    for idx in OWN[group]:
        sel=t['selector'][idx]['sequence'][1]['selector'] if group!='pa' else [t['selector'][idx]]
        if group=='pd':
            for j,(_,seq,n) in enumerate(os1.items(sel)):
                if n not in ('press_always','one_circle_slow'):continue
                original=copy.deepcopy(sel[j]);action=copy.deepcopy(seq[-1]['action'])
                action['g_burst' if k==0 else 'g_full_ata_deg']=0.3 if k==0 else 60
                action['name']='slow_def_'+n+str(k)
                sel[j]={'selector':[{'sequence':[{'condition':{'name':'below_fighting_speed','kcas':280}},
                    {'condition':{'name':'is_defensive','aspect_deg':120}},
                    *copy.deepcopy(seq[:-1]),{'action':action}]},original]}
        else:
            for j,(_,seq,n) in enumerate(os1.items(sel)):
                if n!='gun_track':continue
                original=copy.deepcopy(sel[j]);modified=copy.deepcopy(original)
                modified['sequence'].insert(0,{'condition':{'name':'is_head_on','hca_deg':120}})
                modified['sequence'][-1]['action']['mode']='stable'
                modified['sequence'][-1]['action']['name']='headon_stable_track'
                wrapped={'selector':[modified,original]}
                if group=='pa':t['selector'][idx]=wrapped
                else:sel[j]=wrapped
    assert all(a==b for i,(a,b) in enumerate(zip(src['selector'],t['selector'])) if i not in OWN[group])
    assert len(t['selector'])==len(src['selector']) and t.get('doctrine')==src.get('doctrine')
    return t
def pool(names):return sorted(set(p for name in names for p,_ in os1.league.read_list('lab/archetypes/'+name+'.txt')))
def cf(g,rd):return str(C/f'cycle3_{g}_{rd}.txt')
def prepare():
    assert ready(),'No preparation dependent on final BASE until OSFINAL is done'
    OUT.mkdir(exist_ok=True)
    if (C/'cycle3_frozen.json').exists():verify();return
    src=write('c3base',base()); arms={}
    for g in OWN:
        arms[g]=[]
        if set(OWN[g])&previous_owners():
            status('skip '+g+' CYCLE2 owner overlap');continue
        for k in range(2 if g=='pd' else 1):
            n='c3'+g+str(k);t=variant(src,g,k)
            if t==src:continue
            write(n,t);arms[g].append(n)
    used=os1.used_seeds();rng=random.Random(SALT)
    def seed(c=None):
        while True:
            v=rng.randrange(1,2**32)
            if c is not None:v=v-v%4+c
            if v not in used:used.add(v);return v
    files=[]
    for g in OWN:
        taken=set()
        for rd,num,gp,lp,rp in [('r1',8,['mx10'],['low','slow_dev'],['rlfam_dev','rltt_dev']),
                                ('r2',8,['mx8'],['low','slow_dev'],['rlfam_dev','rltt_dev']),
                                ('val',12,['mx7'],['slow_val','a27'],['rlfam_val','rltt_val','fin11_rl']),
                                ('gate',16,['mx6','rf10_v'],['slow_test','a28'],['rlfam_val','rltt_val','fin11_rl'])]:
            groups=[('G',gp),('H',lp)] if g=='pd' else [('G',rp),('H',['sa1'])]
            rows=[]
            for label,pools in groups:
                available=[p for p in pool(pools) if p not in taken]
                # sa1 is a fixed stress pool: fresh starts, explicitly reused if pool exhausted.
                if len(available)<num and pools==['sa1']:available=pool(pools)
                chosen=rng.sample(available,num);taken.update(chosen)
                for o in chosen:
                    for scenario in (['perch_offense','headon'] if g=='pa' else [SCEN[g]]):
                        sn=seed()
                        sides=['red'] if g=='pd' else ['blue','red']
                        for side in sides:rows.append(f'{o} {sn} {side} {scenario} # {label}')
            p=cf(g,rd);Path(p).write_text('\n'.join(rows)+'\n',encoding='utf-8');files.append(p)
    # Freeze fresh broad all-role cells, independent of selection.
    rows=[]
    for o in rng.sample(pool(['mx6','rf10_v']),16):
        for sc in ('neutral_duel','perch_offense','butterfly','back_to_back'):
            for j in range(4 if sc=='back_to_back' else 1):
                s=seed(j if sc=='back_to_back' else None)
                for side in ('blue','red'):rows.append(f'{o} {s} {side} {sc} # G')
    broad=cf('all','gate');Path(broad).write_text('\n'.join(rows)+'\n',encoding='utf-8');files.append(broad)
    controls=['lab/_chk/px2_low2.txt','lab/_chk/px2_broad2.txt','lab/_chk/osb2_val.txt']
    deps=[__file__,'my_agents/_checkpoints/osfinal.yaml','lab/r2_tools/cycle3_diag.py','lab/r2_tools/playback.py','lab/r2_tools/cycle2_trace.py','lab/r2_tools/osp7b2_eval.py','lab/r2_tools/battery.py','lab/r2_tools/os1.py','lab/league.py','metadata.json',battery.CELLS,*files,*controls,
          *OUT.glob('*.yaml'),*(c[0] for f in files+controls for c in os1.read_cells(f)),*(o for o,_,_ in battery.read_battery())]
    manifest={'arms':arms,'env':os1.league.env_fingerprint(),'sha256':{str(p):sha(p) for p in deps}}
    save(C/'cycle3_frozen.json',manifest)
    append('lab/FINALS_PLAN.md','\n## CYCLE3 exact inputs frozen before first game\n'+json.dumps({'base_sha256':sha(path('c3base')),'arms':arms,'cells':files,'manifest':'lab/_chk/cycle3_frozen.json'}))
    status('prepared; frozen BASE '+sha(path('c3base')))
def verify():
    d=read(C/'cycle3_frozen.json')
    assert 'AICOMBAT_WEZ_SCHEDULE' not in os.environ
    assert d['env']==os1.league.env_fingerprint()
    assert all(sha(p)==h for p,h in d['sha256'].items()),'frozen input changed'
    return d
def job(args,label):
    """One blocking child tree, bounded so no CYCLE3 worker survives 15:55."""
    assert ready()
    seconds=(datetime(2026,11,29,15,55)-datetime.now()).total_seconds()
    if seconds<=0:raise RuntimeError('15:55 completion deadline')
    with (R/f'cycle3_{label}.log').open('a',encoding='utf-8') as log:
        child=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT)
        try:code=child.wait(timeout=seconds)
        except subprocess.TimeoutExpired:
            # PID is the exact child created above, never the CYCLE2 supervisor.
            subprocess.run(['taskkill','/PID',str(child.pid),'/T','/F'],check=False,stdout=log,stderr=subprocess.STDOUT)
            child.wait();raise RuntimeError('deadline stopped own incomplete panel; retain BASE')
    if code:raise RuntimeError(f'{label} exited {code}; see log')
def play(cells,names,label):
    assert ready();verify()
    if datetime.now()>=datetime(2026,11,29,15,0):raise RuntimeError('15:00 reserve cutoff: retain BASE; no new panel')
    out=str(R/f'cycle3_{label}.jsonl')
    status('run '+label+' '+','.join(names))
    job([os1.PY,'lab/league.py','--cells',cells,'--out',out,'--workers','8','--fast',*[path(n) for n in names]],label)
    verify();d=os1.load(out);cl=os1.read_cells(cells)
    assert all((n,c[:4]) in d and d[n,c[:4]]['condition']!='error' for c in cl for n in names),'incomplete/error panel'
    return d,cl
def metrics(d,cl,n):
    pairs=[(d['c3base',c[:4]],d[n,c[:4]]) for c in cl]
    s=os1.stats(d,n,cl,'c3base')
    s.update(xbase=sum(a['condition']=='no_contact' for a,b in pairs),xcand=sum(b['condition']=='no_contact' for a,b in pairs),
             points_base=sum(a['points'] for a,b in pairs),points_cand=sum(b['points'] for a,b in pairs),
             losses=sum(b['points']<a['points'] for a,b in pairs),
             identical=all(all(a[f]==b[f] for f in SIG) for a,b in pairs),
             own_hp_base=sum(a['hp_me'] for a,b in pairs)/len(pairs),own_hp_cand=sum(b['hp_me'] for a,b in pairs)/len(pairs),
             mean_time_base=sum(a['time_s'] for a,b in pairs)/len(pairs),mean_time_cand=sum(b['time_s'] for a,b in pairs)/len(pairs))
    return s
def good(s):return s['miss']==0 and s['dpts']>0 and s['dhp']>=0 and s['deck_v']<=s['deck_b'] and s['dn']<=s['up']
def batt(n):
    assert ready();verify()
    if datetime.now()>=datetime(2026,11,29,15,0):raise RuntimeError('15:00 reserve cutoff before battery')
    tag='cycle3_batt_'+n
    job([os1.PY,'lab/r2_tools/battery.py',path(n),tag,'--workers','8'],tag)
    assert read(R/(tag+'.prov.json'))==battery.stamp(path(n))
    rows=read(R/(tag+'.json'))['rows']
    assert len(rows)==40 and all(r['condition']!='error' for r in rows)
    verify()
    return sum(r['points'] for r in rows)
def changed(g,c):
    if g=='pa' and c[3]=='headon':return True
    return c[3]==SCEN[g] and (g not in ('pd','pa') or c[2]==('red' if g=='pd' else 'blue'))
def gate(g,n):
    checks={};details={}
    for label,cells in [('broad',cf('all','gate')),('low','lab/_chk/px2_low2.txt'),('perch','lab/_chk/px2_broad2.txt'),('b2b','lab/_chk/osb2_val.txt')]:
        d,cl=play(cells,['c3base',n],n+'_'+label);s=metrics(d,cl,n);details[label]=s
        byrole=defaultdict(list)
        for c in cl:byrole[(c[3],c[2] if c[3]=='perch_offense' else 'both')].append(c)
        checks[label]=all((q:=metrics(d,cc,n))['dpts']>=0 and q['dhp']>=0 and q['deck_v']<=q['deck_b'] for cc in byrole.values())
        untouched=[c for c in cl if not changed(g,c)]
        if untouched:checks[label+'_identity']=metrics(d,untouched,n)['identical']
    points=batt(n);checks['battery']=points>=117
    result={'passed':all(checks.values()),'checks':checks,'battery':points,'details':details}
    save(R/f'cycle3_{n}_gate.json',result)
    record(f'CYCLE3 {n} GATE '+('PASS' if result['passed'] else 'FAIL')+f'; battery {points}/120; '+json.dumps(checks))
    return result['passed']
def search(g,names):
    for rd in ('r1','r2','val'):
        d,cl=play(cf(g,rd),['c3base']+names,g+'_'+rd)
        scores={n:metrics(d,cl,n) for n in names}
        save(R/f'cycle3_{g}_{rd}_summary.json',scores)
        buckets=defaultdict(list)
        for c in cl:
            family='mutant' if '/mut' in c[0] else 'lineage' if ('_checkpoints/' in c[0] or c[0]==path('c3base')) else 'generic'
            buckets[f'{family}/{c[2]}'+(f'/cell{c[1]%4}' if g=='ab' else '')].append(c)
        save(R/f'cycle3_{g}_{rd}_strata.json',{k:{n:metrics(d,v,n) for n in names} for k,v in buckets.items()})
        record(f'CYCLE3 {g} {rd}: '+'; '.join(f"{n}: n={v['n']}, points {v['points_base']}->{v['points_cand']}, W {v['wb']}->{v['wv']}, X {v['xbase']}->{v['xcand']}, dHP {v['dhp']:+.2f}, deck {v['deck_b']}->{v['deck_v']}" for n,v in scores.items()))
        names=sorted([n for n,s in scores.items() if good(s) and (True)],
                     key=lambda n:(-scores[n]['F'],-scores[n]['dhp'],n))[:2 if rd=='r1' else 1]
        if not names:return None
    n=names[0]
    d,cl=play(cf(g,'gate'),['c3base',n],g+'_gate')
    s=metrics(d,cl,n)
    if s['dpts']<0 or s['dhp']<0 or s['deck_v']>s['deck_b']:return None
    roles=defaultdict(list)
    for c in cl:roles[(c[3],c[2] if c[3]=='perch_offense' else 'both')].append(c)
    if any((q:=metrics(d,cc,n))['dpts']<0 or q['dhp']<0 or q['deck_v']>q['deck_b'] for cc in roles.values()):return None
    return n if gate(g,n) else None
def final(winners):
    if (R/'cycle3_final_summary.json').exists():return
    src=tree(path('c3base'));t=copy.deepcopy(src);claimed=set()
    for g in ('pd','nu','pa'):
        n=winners.get(g)
        if not n:continue
        assert not claimed.intersection(OWN[g]),'overlapping owners'
        claimed.update(OWN[g]);v=tree(path(n))
        for i in OWN[g]:t['selector'][i]=v['selector'][i]
    if not claimed:
        record('CYCLE3 no GATE winner; retain BASE '+path('c3base')+' SHA256 '+sha(path('c3base')));return
    write('cycle3final',t)
    combo=Path(path('cycle3final'))
    import osp7b2_eval as ev
    used=os1.used_seeds();opps=[]
    for fam,builder,count,seed in [('rf','mk_realfam',6,26112991),('adv','mk_bfadv',5,26112992),('b2b','mk_b2bfam',5,26112993)]:
        out='lab/archetypes/cycle3_final_'+fam
        if not Path(out+'.txt').exists():
            subprocess.run([os1.PY,'lab/r2_tools/'+builder+'.py','--n',str(count),'--seed',str(seed),'--out',out],check=True)
        opps.extend((p,fam) for p,_ in os1.league.read_list(out+'.txt'))
    def semantic(p):
        v=tree(p);v.pop('agent_name',None);return json.dumps(v,sort_keys=True)
    selected={Path(p).resolve() for p,_ in opps};signatures={semantic(p) for p,_ in opps}
    assert len(signatures)==16
    assert not any(semantic(p) in signatures for p in Path('lab/archetypes').rglob('*.yaml') if p.resolve() not in selected)
    p=cf('final','heldout')
    if (C/'cycle3_final_frozen.json').exists():
        assert all(sha(q)==h for q,h in read(C/'cycle3_final_frozen.json').items())
    else:
        assert not Path(p).exists(),'partial final freeze; manual audit needed'
        ev.SALT=11382;cells=list(ev.final_cells(opps,used));assert len(cells)==256
        Path(p).write_text(''.join(' '.join(map(str,c))+' # '+fam+'\n' for c,fam in cells),encoding='utf-8')
        save(C/'cycle3_final_frozen.json',{q:sha(q) for q in [p,path('cycle3final'),*[o for o,_ in opps]]})
    append('lab/FINALS_PLAN.md','CYCLE3 final frozen: 16 NEW semantic-unique archetypes, 256 pairs / 512 games; salt 11382; '+sha(path('cycle3final')))
    d,cl=play(p,['c3base','cycle3final'],'final');s=metrics(d,cl,'cycle3final');groups={}
    for c in cl:groups.setdefault(ev.region(c[:4]),[]).append(c)
    results={k:metrics(d,v,'cycle3final') for k,v in groups.items()}
    affected={('perch defence' if g=='pd' else 'perch attack' if g=='pa' else SCEN[g]) for g in winners if winners[g] and set(OWN[g])<=claimed}
    checks={'rank':(s['points_cand'],s['dhp'],sum(d['cycle3final',c[:4]]['kill'] for c in cl))>(s['points_base'],0,sum(d['c3base',c[:4]]['kill'] for c in cl)),
            'roles':all(v['dpts']>=0 and v['deck_v']<=v['deck_b'] if k in affected else v['identical'] for k,v in results.items())}
    # Merged owners must reproduce their full-arm results on known broad controls.
    md,mc=play(cf('all','gate'),['c3base','cycle3final'],'merge_identity')
    for g,n in winners.items():
        if not n:continue
        ref=os1.load(str(R/f'cycle3_{n}_broad.jsonl'))
        checks['owner_'+g]=all(all(md['cycle3final',c[:4]][f]==ref[n,c[:4]][f] for f in SIG) for c in mc if changed(g,c))
    points=batt('cycle3final');checks['battery']=points>=117
    assert all(sha(q)==h for q,h in read(C/'cycle3_final_frozen.json').items())
    result={'passed':all(checks.values()),'checks':checks,'total':s,'roles':results,'battery':points,'file':str(combo),'sha256':sha(combo)}
    save(R/'cycle3_final_summary.json',result)
    record(f"CYCLE3 FINAL {'PASS' if result['passed'] else 'FAIL; retain BASE'}: 512/512 games; points {s['points_base']}->{s['points_cand']}, W {s['wb']}->{s['wv']}, X {s['xbase']}->{s['xcand']}, dHP {s['dhp']:+.2f}, battery {points}/120. File {combo}, SHA256 {sha(combo)}. Full checks/role statistics: lab/results/cycle3_final_summary.json.")
def diagnostics():
    if (R/'cycle3_diagnostics_done.json').exists():return
    assert ready()
    if datetime.now()>=datetime(2026,11,29,12,0):raise RuntimeError('too late for diagnostics plus full evaluation')
    src=base();OUT.mkdir(exist_ok=True);write('c3base',src)
    job([os1.PY,'-I','lab/r2_tools/cycle3_diag.py',path('c3base'),'lab/results/cycle3_real_static.json'],'diagnostics')
    # W3: fresh archetype reproduction ONLY. No fix is designed without X evidence.
    rng=random.Random(11381);used=os1.used_seeds();rows=[]
    opponents=rng.sample(pool(['mut9_v','hh5','rlfam_val']),12)+[path('c3base'),'my_agents/_checkpoints/osp7b2.yaml','my_agents/_checkpoints/blo_15.yaml','my_agents/_checkpoints/osbv02.yaml']
    p=cf('w3','repro')
    if not Path(p).exists():
        for o in opponents:
            while True:
                seed=rng.randrange(1,2**32);seed=seed-seed%4+2
                if seed not in used:used.add(seed);break
            for side in ('blue','red'):rows.append(f'{o} {seed} {side} back_to_back # H')
        Path(p).write_text('\n'.join(rows)+'\n',encoding='utf-8')
        save(C/'cycle3_repro_frozen.json',{q:sha(q) for q in [p,path('c3base'),*[c[0] for c in os1.read_cells(p)]]})
    assert all(sha(q)==h for q,h in read(C/'cycle3_repro_frozen.json').items())
    out=str(R/'cycle3_w3_repro.jsonl')
    if datetime.now()>=datetime(2026,11,29,15,0):raise RuntimeError('reproduction launch cutoff')
    job([os1.PY,'lab/league.py','--cells',p,'--out',out,'--workers','8','--fast',path('c3base')],'w3_repro')
    data=os1.load(out);cells=os1.read_cells(p)
    assert all(('c3base',c[:4]) in data and data['c3base',c[:4]]['condition']!='error' for c in cells)
    xs=[c for c in cells if data['c3base',c[:4]]['condition']=='no_contact']
    save(R/'cycle3_diagnostics_done.json',{'w3_cells':len(cells),'w3_x':xs})
    record('CYCLE3 W3 '+(f'REPRODUCED {len(xs)}/{len(cells)}; needs evidence-based variant registration, no automatic replay-fitted arm' if xs else f'UNREPRODUCED 0/{len(cells)}; branch dropped')+'; W1/W2 searches continue.')
def run():
    import msvcrt
    lock=open(R/'cycle3.lock','a+b');lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    status('waiting for PID18364 exit AND exact CYCLE2 terminal daemon done; no games')
    while not ready():
        if datetime.now()>=datetime(2026,11,29,16,0):status('deadline while waiting; daemon done');return
        time.sleep(20)
    predecessor_lock=open(R/'cycle2.lock','a+b');predecessor_lock.seek(0);msvcrt.locking(predecessor_lock.fileno(),msvcrt.LK_NBLCK,1)
    os1.LOG=str(R/'cycle3.log')
    diagnostics()
    prepare();arms=verify()['arms'];winners=read(R/'cycle3_winners.json') if (R/'cycle3_winners.json').exists() else {}
    for g in ('pd','nu','pa'):
        if g in winners:continue
        if datetime.now()>=datetime(2026,11,29,10,0):
            status('skip '+g+' to reserve final time');winners[g]=None;continue
        winners[g]=search(g,arms[g]) if arms[g] else None
        save(R/'cycle3_winners.json',winners)
    final(winners);status('daemon done')
if __name__=='__main__':
    try:
        if sys.argv[1]=='prepare':prepare()
        elif sys.argv[1]=='check':
            t=tree('my_agents/_checkpoints/osfinal.yaml');OUT.mkdir(exist_ok=True)
            for g in OWN:
                for k in range(2 if g=='pd' else 1):write('c3check'+g+str(k),variant(t,g,k))
            print('four variants load; ownership assertions pass; no games')
        else:run()
    except BaseException:
        status('ERROR '+traceback.format_exc());raise
