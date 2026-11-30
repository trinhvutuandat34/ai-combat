"""Registered late-fight/lead-transfer search. No games before OSFINAL daemon done.
python lab/r2_tools/cycle2.py prepare|run|check
"""
from pathlib import Path
from datetime import datetime
from collections import Counter,defaultdict
import copy,hashlib,json,os,random,subprocess,sys,time,traceback
import yaml
import os1
import battery
R=Path('lab/results'); C=Path('lab/_chk'); OUT=Path('my_agents/_sweep/finals/cycle2')
os1.LOG=str(R/'cycle2.log')
SALT=11378
OWN={'an':[5],'bf':[4]}
SCEN={'an':'neutral_duel','bf':'butterfly'}
SIG=('tag','points','condition','hp_me','hp_opp','kill','time_s','wez_me','wez_opp','ata_me','ata_opp')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,d):Path(p).write_text(json.dumps(d,indent=2)+'\n',encoding='utf-8')
def append(p,s):
    with Path(p).open('a',encoding='utf-8') as f:f.write('\n'+s+'\n')
def status(s):append(R/'cycle2_status.txt',f'{datetime.now().isoformat(timespec="seconds")} {s}')
def record(s):
    status(s)
    for p in ('lab/FINALS_PLAN.md','lab/FINALS_REPORT.md'):append(p,s)
def path(n):return str((Path('my_agents/_sweep/finals/combo') if n=='cycle2final' else OUT)/(n+'.yaml'))
def write(n,t):
    from aircombat.engine.factory import load_policy
    t=copy.deepcopy(t);t['agent_name']=n
    text=yaml.safe_dump(t,sort_keys=False)
    p=Path(path(n))
    if p.exists():assert p.read_text(encoding='utf-8')==text,p
    else:p.write_text(text,encoding='utf-8')
    load_policy(str(p));return t
def tree(p):return yaml.safe_load(Path(p).read_text(encoding='utf-8'))
def ready():
    p=R/'osfinal_status.txt'
    return p.exists() and 'daemon done' in p.read_text(encoding='utf-8')
def base():
    assert sha('my_agents/_checkpoints/osfinal.yaml')=='5bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17'
    return tree('my_agents/_checkpoints/osfinal.yaml')
def variant(src,group,k):
    t=copy.deepcopy(src);idx=OWN[group][0];sel=t['selector'][idx]['sequence'][1]['selector']
    if group=='an':
        for j in (0,1):
            original=copy.deepcopy(sel[j])
            late=[{'condition':{'name':'elapsed','min_s':120}}, {'inverter':{'condition':{'name':'low_health','hp':100}}}]
            if k==0:
                # Release recovery only with short-horizon altitude and speed margin.
                margin=late+[{'inverter':{'condition':{'name':'low_altitude','floor_ft':1500,'lookahead_s':2}}},
                             {'inverter':{'condition':{'name':'below_fighting_speed','kcas':300}}}]
                sel[j]={'sequence':[{'inverter':{'sequence':margin}},original]}
            else:
                # Shorten stale recovery command, retaining every original guard/action.
                short=copy.deepcopy(original);short['commit']['duration_s']=0.5
                short['commit']['name']='late_short_'+short['commit']['name']
                sel[j]={'selector':[{'sequence':late+[short]},original]}
    else:
        j=next(i for i,(_,_,n) in enumerate(os1.items(sel)) if n=='gun_track')
        original=copy.deepcopy(sel[j]);modified=copy.deepcopy(original)
        action=modified['sequence'][-1]['action']
        if k==0:action['mode']='stable'
        else:action['g_full_ata_deg']=35
        action['name']='headon_track_'+str(k)
        modified['sequence'].insert(0,{'condition':{'name':'is_head_on','hca_deg':120}})
        sel[j]={'selector':[modified,original]}
    assert all(a==b for i,(a,b) in enumerate(zip(src['selector'],t['selector'])) if i not in OWN[group])
    assert len(t['selector'])==len(src['selector']) and t.get('doctrine')==src.get('doctrine')
    return t
def pool(names):return sorted(set(p for name in names for p,_ in os1.league.read_list('lab/archetypes/'+name+'.txt')))
def cf(g,rd):return str(C/f'cycle2_{g}_{rd}.txt')
def prepare():
    assert ready(),'No preparation dependent on final BASE until OSFINAL is done'
    OUT.mkdir(exist_ok=True)
    if (C/'cycle2_frozen.json').exists():verify();return
    src=write('c2base',base()); arms={}
    for g in OWN:
        arms[g]=[]
        for k in range(2):
            n='c2'+g+str(k);t=variant(src,g,k)
            if t==src:continue
            write(n,t);arms[g].append(n)
    # Self-play and generic BlackMamba lineage, never replay-derived opponents.
    mirrors=[path('c2base'),'my_agents/_checkpoints/osp7b2.yaml','my_agents/_checkpoints/blo_15.yaml','my_agents/_checkpoints/osbv02.yaml']
    used=os1.used_seeds();rng=random.Random(SALT)
    def seed(c=None):
        while True:
            s=rng.randrange(1,2**32)
            if c is not None:s=s-s%4+c
            if s not in used:used.add(s);return s
    files=[]
    for g in OWN:
        taken=set()
        for rd,gp,hp,num in [('r1',['mx10'],['mut10_v' if g=='an' else 'adv10_v'],6),('r2',['mx8'],['mut10_v' if g=='an' else 'adv10_v'],8),
                             ('val',['mx7'],['mut9_v' if g=='an' else 'adv9_v'],12),('gate',['mx6','rf10_v'],['mut8_v' if g=='an' else 'adv8_v'],16)]:
            # Pool fallback is fixed, disclosed and does not inspect outcomes.
            hp=[p if Path('lab/archetypes/'+p+'.txt').exists() else 'mut9_v' for p in hp]
            generic=rng.sample([p for p in pool(gp) if p not in taken],num)
            hard=rng.sample([p for p in pool(hp) if p not in taken],num)
            taken.update(generic+hard)
            rows=[]
            for lab,opps in [('G',generic),('H',hard+mirrors)]:
                for o in opps:
                    for j in range(4 if g=='ab' else 1):
                        s=seed(j if g=='ab' else None)
                        for side in (['blue'] if g=='bp' else ['blue','red']):
                            rows.append(f'{o} {s} {side} {SCEN[g]} # {lab}')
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
    deps=[__file__,'my_agents/_checkpoints/osfinal.yaml','lab/r2_tools/osp7b2_eval.py','lab/r2_tools/battery.py','lab/r2_tools/os1.py','lab/league.py','metadata.json',battery.CELLS,*files,*controls,
          *OUT.glob('*.yaml'),*(c[0] for f in files+controls for c in os1.read_cells(f)),*(o for o,_,_ in battery.read_battery())]
    manifest={'arms':arms,'env':os1.league.env_fingerprint(),'sha256':{str(p):sha(p) for p in deps}}
    save(C/'cycle2_frozen.json',manifest)
    append('lab/FINALS_PLAN.md','\n## CYCLE2 exact inputs frozen before first game\n'+json.dumps({'base_sha256':sha(path('c2base')),'arms':arms,'cells':files,'manifest':'lab/_chk/cycle2_frozen.json'}))
    status('prepared; frozen BASE '+sha(path('c2base')))
def verify():
    d=read(C/'cycle2_frozen.json')
    assert 'AICOMBAT_WEZ_SCHEDULE' not in os.environ
    assert d['env']==os1.league.env_fingerprint()
    assert all(sha(p)==h for p,h in d['sha256'].items()),'frozen input changed'
    return d
def play(cells,names,label):
    assert ready();verify()
    if datetime.now()>=datetime(2026,11,29,17,0):raise RuntimeError('17:00 cutoff: retain BASE; no new panel')
    out=str(R/f'cycle2_{label}.jsonl')
    status('run '+label+' '+','.join(names))
    os1.play(cells,out,[path(n) for n in names])
    verify();d=os1.load(out);cl=os1.read_cells(cells)
    assert all((n,c[:4]) in d and d[n,c[:4]]['condition']!='error' for c in cl for n in names),'incomplete/error panel'
    return d,cl
def metrics(d,cl,n):
    pairs=[(d['c2base',c[:4]],d[n,c[:4]]) for c in cl]
    s=os1.stats(d,n,cl,'c2base')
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
    if datetime.now()>=datetime(2026,11,29,17,0):raise RuntimeError('17:00 cutoff before battery')
    tag='cycle2_batt_'+n
    subprocess.run([os1.PY,'lab/r2_tools/battery.py',path(n),tag,'--workers','8'],check=True)
    assert read(R/(tag+'.prov.json'))==battery.stamp(path(n))
    rows=read(R/(tag+'.json'))['rows']
    assert len(rows)==40 and all(r['condition']!='error' for r in rows)
    verify()
    return sum(r['points'] for r in rows)
def changed(g,c):return c[3]==SCEN[g] and (g!='bp' or c[2]=='blue')
def gate(g,n):
    checks={};details={}
    for label,cells in [('broad',cf('all','gate')),('low','lab/_chk/px2_low2.txt'),('perch','lab/_chk/px2_broad2.txt'),('b2b','lab/_chk/osb2_val.txt')]:
        d,cl=play(cells,['c2base',n],n+'_'+label);s=metrics(d,cl,n);details[label]=s
        byrole=defaultdict(list)
        for c in cl:byrole[(c[3],c[2] if c[3]=='perch_offense' else 'both')].append(c)
        checks[label]=all((q:=metrics(d,cc,n))['dpts']>=0 and q['dhp']>=0 and q['deck_v']<=q['deck_b'] for cc in byrole.values())
        untouched=[c for c in cl if not changed(g,c)]
        if untouched:checks[label+'_identity']=metrics(d,untouched,n)['identical']
    points=batt(n);checks['battery']=points>=117
    result={'passed':all(checks.values()),'checks':checks,'battery':points,'details':details}
    save(R/f'cycle2_{n}_gate.json',result)
    record(f'CYCLE2 {n} GATE '+('PASS' if result['passed'] else 'FAIL')+f'; battery {points}/120; '+json.dumps(checks))
    return result['passed']
def search(g,names):
    for rd in ('r1','r2','val'):
        d,cl=play(cf(g,rd),['c2base']+names,g+'_'+rd)
        scores={n:metrics(d,cl,n) for n in names}
        save(R/f'cycle2_{g}_{rd}_summary.json',scores)
        buckets=defaultdict(list)
        for c in cl:
            family='mutant' if '/mut' in c[0] else 'lineage' if ('_checkpoints/' in c[0] or c[0]==path('c2base')) else 'generic'
            buckets[f'{family}/{c[2]}'+(f'/cell{c[1]%4}' if g=='ab' else '')].append(c)
        save(R/f'cycle2_{g}_{rd}_strata.json',{k:{n:metrics(d,v,n) for n in names} for k,v in buckets.items()})
        record(f'CYCLE2 {g} {rd}: '+'; '.join(f"{n}: n={v['n']}, points {v['points_base']}->{v['points_cand']}, W {v['wb']}->{v['wv']}, X {v['xbase']}->{v['xcand']}, dHP {v['dhp']:+.2f}, deck {v['deck_b']}->{v['deck_v']}" for n,v in scores.items()))
        names=sorted([n for n,s in scores.items() if good(s) and (not g.startswith('a') or s['xcand']<s['xbase'])],
                     key=lambda n:(-scores[n]['F'],-scores[n]['dhp'],n))[:2 if rd=='r1' else 1]
        if not names:return None
    n=names[0]
    d,cl=play(cf(g,'gate'),['c2base',n],g+'_gate')
    s=metrics(d,cl,n)
    if s['dpts']<0 or s['dhp']<0 or s['deck_v']>s['deck_b']:return None
    return n if gate(g,n) else None
def final(winners):
    if (R/'cycle2_final_summary.json').exists():return
    src=tree(path('c2base'));t=copy.deepcopy(src);claimed=set()
    for g in ('an','bf'):
        n=winners.get(g)
        if not n:continue
        assert not claimed.intersection(OWN[g]),'overlapping owners'
        claimed.update(OWN[g]);v=tree(path(n))
        for i in OWN[g]:t['selector'][i]=v['selector'][i]
    if not claimed:
        record('CYCLE2 no GATE winner; retain BASE '+path('c2base')+' SHA256 '+sha(path('c2base')));return
    write('cycle2final',t)
    combo=Path(path('cycle2final'))
    import osp7b2_eval as ev
    used=os1.used_seeds();opps=[]
    for fam,builder,count,seed in [('rf','mk_realfam',6,26112981),('adv','mk_bfadv',5,26112982),('b2b','mk_b2bfam',5,26112983)]:
        out='lab/archetypes/cycle2_final_'+fam
        if not Path(out+'.txt').exists():
            subprocess.run([os1.PY,'lab/r2_tools/'+builder+'.py','--n',str(count),'--seed',str(seed),'--out',out],check=True)
        opps.extend((p,fam) for p,_ in os1.league.read_list(out+'.txt'))
    def semantic(p):
        v=tree(p);v.pop('agent_name',None);return json.dumps(v,sort_keys=True)
    selected={Path(p).resolve() for p,_ in opps};signatures={semantic(p) for p,_ in opps}
    assert len(signatures)==16
    assert not any(semantic(p) in signatures for p in Path('lab/archetypes').rglob('*.yaml') if p.resolve() not in selected)
    p=cf('final','heldout')
    if (C/'cycle2_final_frozen.json').exists():
        assert all(sha(q)==h for q,h in read(C/'cycle2_final_frozen.json').items())
    else:
        assert not Path(p).exists(),'partial final freeze; manual audit needed'
        ev.SALT=11379;cells=list(ev.final_cells(opps,used));assert len(cells)==256
        Path(p).write_text(''.join(' '.join(map(str,c))+' # '+fam+'\n' for c,fam in cells),encoding='utf-8')
        save(C/'cycle2_final_frozen.json',{q:sha(q) for q in [p,path('cycle2final'),*[o for o,_ in opps]]})
    append('lab/FINALS_PLAN.md','CYCLE2 final frozen: 16 NEW semantic-unique archetypes, 256 pairs / 512 games; salt 11379; '+sha(path('cycle2final')))
    d,cl=play(p,['c2base','cycle2final'],'final');s=metrics(d,cl,'cycle2final');groups={}
    for c in cl:groups.setdefault(ev.region(c[:4]),[]).append(c)
    results={k:metrics(d,v,'cycle2final') for k,v in groups.items()}
    affected={SCEN[g] if g!='bp' else 'perch attack' for g in winners if winners[g] and set(OWN[g])<=claimed}
    checks={'rank':(s['points_cand'],s['dhp'],sum(d['cycle2final',c[:4]]['kill'] for c in cl))>(s['points_base'],0,sum(d['c2base',c[:4]]['kill'] for c in cl)),
            'roles':all(v['dpts']>=0 and v['deck_v']<=v['deck_b'] if k in affected else v['identical'] for k,v in results.items())}
    # Merged owners must reproduce their full-arm results on known broad controls.
    md,mc=play(cf('all','gate'),['c2base','cycle2final'],'merge_identity')
    for g,n in winners.items():
        if not n:continue
        ref=os1.load(str(R/f'cycle2_{n}_broad.jsonl'))
        checks['owner_'+g]=all(all(md['cycle2final',c[:4]][f]==ref[n,c[:4]][f] for f in SIG) for c in mc if changed(g,c))
    points=batt('cycle2final');checks['battery']=points>=117
    assert all(sha(q)==h for q,h in read(C/'cycle2_final_frozen.json').items())
    result={'passed':all(checks.values()),'checks':checks,'total':s,'roles':results,'battery':points,'file':str(combo),'sha256':sha(combo)}
    save(R/'cycle2_final_summary.json',result)
    record(f"CYCLE2 FINAL {'PASS' if result['passed'] else 'FAIL; retain BASE'}: 512/512 games; points {s['points_base']}->{s['points_cand']}, W {s['wb']}->{s['wv']}, X {s['xbase']}->{s['xcand']}, dHP {s['dhp']:+.2f}, battery {points}/120. File {combo}, SHA256 {sha(combo)}. Full checks/role statistics: lab/results/cycle2_final_summary.json.")
def run():
    import msvcrt
    lock=open(R/'cycle2.lock','a+b');lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    status('waiting for osfinal daemon done; no games')
    while not ready():time.sleep(30)
    prepare();arms=verify()['arms'];winners=read(R/'cycle2_winners.json') if (R/'cycle2_winners.json').exists() else {}
    for g in ('an','bf'):
        if g in winners:continue
        if datetime.now()>=datetime(2026,11,29,12,0):
            status('skip '+g+' to reserve final time');winners[g]=None;continue
        winners[g]=search(g,arms[g]) if arms[g] else None
        save(R/'cycle2_winners.json',winners)
    final(winners);status('daemon done')
if __name__=='__main__':
    try:
        if sys.argv[1]=='prepare':prepare()
        elif sys.argv[1]=='check':
            t=base();OUT.mkdir(exist_ok=True)
            for g in OWN:
                for k in range(2):write('c2check'+g+str(k),variant(t,g,k))
            print('four variants load; ownership assertions pass; no games')
        else:run()
    except BaseException:
        status('ERROR '+traceback.format_exc());raise
