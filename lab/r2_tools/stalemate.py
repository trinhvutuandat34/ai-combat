"""Registered late-fight/lead-transfer search. No games before OSFINAL daemon done.
python lab/r2_tools/stalemate.py prepare|run|check
"""
from pathlib import Path
from datetime import datetime
from collections import Counter,defaultdict
import copy,hashlib,json,os,random,subprocess,sys,time,traceback
import yaml
import os1
import battery
R=Path('lab/results'); C=Path('lab/_chk'); OUT=Path('my_agents/_sweep/finals/stalemate')
os1.LOG=str(R/'stalemate.log')
SALT=11373
OWN={'ab':list(range(4)),'an':[5],'bn':[5],'bp':list(range(7,24))}
SCEN={'ab':'back_to_back','an':'neutral_duel','bn':'neutral_duel','bp':'perch_offense'}
SIG=('tag','points','condition','hp_me','hp_opp','kill','time_s','wez_me','wez_opp','ata_me','ata_opp')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,d):Path(p).write_text(json.dumps(d,indent=2)+'\n',encoding='utf-8')
def append(p,s):
    with Path(p).open('a',encoding='utf-8') as f:f.write('\n'+s+'\n')
def status(s):append(R/'stalemate_status.txt',f'{datetime.now().isoformat(timespec="seconds")} {s}')
def record(s):
    status(s)
    for p in ('lab/FINALS_PLAN.md','lab/FINALS_REPORT.md'):append(p,s)
def path(n):return str(OUT/(n+'.yaml'))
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
    assert ready()
    p=R/'osfinal_final_summary.json'
    if p.exists() and read(p)['passed']:
        import osfinal_eval
        osfinal_eval.verify_frozen()
        return tree('my_agents/_sweep/finals/combo/osfinal.yaml')
    assert read(R/'osb2_decision.json')['passed']
    t=tree('my_agents/_checkpoints/osp7b2.yaml');b=tree('my_agents/_sweep/finals/osb2/osb2w10.yaml')
    t['selector'][:4]=b['selector'][:4]
    return t
def variant(src,group,k):
    t=copy.deepcopy(src)
    for i in OWN[group]:
        if group=='bp':sel=[t['selector'][i]]
        else:sel=t['selector'][i]['sequence'][1]['selector']
        if group.startswith('b'):
            for w,s,n in os1.items(sel):
                if n=='approach_lead5':s[-1]['action']['lead_time_s']=0.3
        else:
            if k==3:
                def recovery(x):
                    if isinstance(x,dict):
                        if 'action' in x and x['action'].get('name','').startswith('recover_'):
                            old=copy.deepcopy(x);a=copy.deepcopy(x['action']);a.pop('aim_above_ft',None)
                            a['aim_alt_ft']=3500;a['name']='late_recover'
                            x.clear();x['selector']=[{'sequence':[{'condition':{'name':'elapsed','min_s':120}},
                                {'inverter':{'condition':{'name':'low_health','hp':100}}},{'action':a}]},old]
                        else:
                            for v in x.values():recovery(v)
                    elif isinstance(x,list):
                        for v in x:recovery(v)
                recovery(sel)
                continue
            # Preserve all higher priority safety, defensive and gun branches.
            idx=next(j for j,(_,_,n) in enumerate(os1.items(sel)) if n=='gun_track')+1
            act=[dict(pursuit='lead',lead_time_s=0.3,g_burst=1.0,aim_above_ft=0),
                 dict(pursuit='lag',lag_dist_ft=1500,g_burst=0.8,aim_above_ft=700),
                 dict(pursuit='pure',g_burst=0.8,aim_alt_ft=3500)][k]
            act['name']='late_'+str(k)
            sel.insert(idx,{'sequence':[{'condition':{'name':'elapsed','min_s':120}},
                {'inverter':{'condition':{'name':'low_health','hp':100}}},
                {'condition':{'name':'merged','range_ft':9000}}, {'action':act}]})
    assert all(a==b for i,(a,b) in enumerate(zip(src['selector'],t['selector'])) if i not in OWN[group])
    assert len(src['selector'])==len(t['selector']) and src.get('doctrine')==t.get('doctrine')
    return t
def pool(names):return sorted(set(p for name in names for p,_ in os1.league.read_list('lab/archetypes/'+name+'.txt')))
def cf(g,rd):return str(C/f'stalemate_{g}_{rd}.txt')
def prepare():
    assert ready(),'No preparation dependent on final BASE until OSFINAL is done'
    OUT.mkdir(exist_ok=True)
    if (C/'stalemate_frozen.json').exists():verify();return
    src=write('smbase',base()); arms={}
    for g in OWN:
        arms[g]=[]
        for k in range(4 if g.startswith('a') else 1):
            n='sm'+g+str(k);t=variant(src,g,k)
            if t==src:continue
            write(n,t);arms[g].append(n)
    # Self-play and generic BlackMamba lineage, never replay-derived opponents.
    mirrors=[path('smbase'),'my_agents/_checkpoints/osp7b2.yaml','my_agents/_checkpoints/blo_15.yaml','my_agents/_checkpoints/osbv02.yaml']
    used=os1.used_seeds();rng=random.Random(SALT)
    def seed(c=None):
        while True:
            s=rng.randrange(1,2**32)
            if c is not None:s=s-s%4+c
            if s not in used:used.add(s);return s
    files=[]
    for g in OWN:
        taken=set()
        for rd,gp,hp,num in [('r1',['mx10','adv10_v'],['mut10_v'],6),('r2',['mx8','adv10_v'],['mut10_v'],8),
                             ('val',['mx7','adv9_v'],['mut9_v'],12),('gate',['mx6','rf10_v'],['mut8_v'],16)]:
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
    deps=[__file__,'lab/r2_tools/os1.py','lab/league.py','metadata.json',battery.CELLS,*files,*controls,
          *OUT.glob('*.yaml'),*(c[0] for f in files+controls for c in os1.read_cells(f)),*(o for o,_,_ in battery.read_battery())]
    manifest={'arms':arms,'env':os1.league.env_fingerprint(),'sha256':{str(p):sha(p) for p in deps}}
    save(C/'stalemate_frozen.json',manifest)
    append('lab/FINALS_PLAN.md','\n## STALEMATE exact inputs frozen before first game\n'+json.dumps({'base_sha256':sha(path('smbase')),'arms':arms,'cells':files,'manifest':'lab/_chk/stalemate_frozen.json'}))
    status('prepared; frozen BASE '+sha(path('smbase')))
def verify():
    d=read(C/'stalemate_frozen.json')
    assert 'AICOMBAT_WEZ_SCHEDULE' not in os.environ
    assert d['env']==os1.league.env_fingerprint()
    assert all(sha(p)==h for p,h in d['sha256'].items()),'frozen input changed'
    return d
def play(cells,names,label):
    assert ready();verify()
    if datetime.now()>=datetime(2026,11,29,17,0):raise RuntimeError('17:00 cutoff: retain BASE; no new panel')
    out=str(R/f'stalemate_{label}.jsonl')
    status('run '+label+' '+','.join(names))
    os1.play(cells,out,[path(n) for n in names])
    verify();d=os1.load(out);cl=os1.read_cells(cells)
    assert all((n,c[:4]) in d and d[n,c[:4]]['condition']!='error' for c in cl for n in names),'incomplete/error panel'
    return d,cl
def metrics(d,cl,n):
    pairs=[(d['smbase',c[:4]],d[n,c[:4]]) for c in cl]
    s=os1.stats(d,n,cl,'smbase')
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
    tag='stalemate_batt_'+n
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
        d,cl=play(cells,['smbase',n],n+'_'+label);s=metrics(d,cl,n);details[label]=s
        checks[label]=s['losses']==0 and s['dhp']>=0 and s['deck_v']<=s['deck_b']
        untouched=[c for c in cl if not changed(g,c)]
        if untouched:checks[label+'_identity']=metrics(d,untouched,n)['identical']
    points=batt(n);checks['battery']=points>=117
    result={'passed':all(checks.values()),'checks':checks,'battery':points,'details':details}
    save(R/f'stalemate_{n}_gate.json',result)
    record(f'STALEMATE {n} GATE '+('PASS' if result['passed'] else 'FAIL')+f'; battery {points}/120; '+json.dumps(checks))
    return result['passed']
def search(g,names):
    for rd in ('r1','r2','val'):
        d,cl=play(cf(g,rd),['smbase']+names,g+'_'+rd)
        scores={n:metrics(d,cl,n) for n in names}
        save(R/f'stalemate_{g}_{rd}_summary.json',scores)
        buckets=defaultdict(list)
        for c in cl:
            family='mutant' if '/mut' in c[0] else 'lineage' if ('_checkpoints/' in c[0] or c[0]==path('smbase')) else 'generic'
            buckets[f'{family}/{c[2]}'+(f'/cell{c[1]%4}' if g=='ab' else '')].append(c)
        save(R/f'stalemate_{g}_{rd}_strata.json',{k:{n:metrics(d,v,n) for n in names} for k,v in buckets.items()})
        record(f'STALEMATE {g} {rd}: '+'; '.join(f"{n}: n={v['n']}, points {v['points_base']}->{v['points_cand']}, W {v['wb']}->{v['wv']}, X {v['xbase']}->{v['xcand']}, dHP {v['dhp']:+.2f}, deck {v['deck_b']}->{v['deck_v']}" for n,v in scores.items()))
        names=sorted([n for n,s in scores.items() if good(s) and (not g.startswith('a') or s['xcand']<s['xbase'])],
                     key=lambda n:(-scores[n]['F'],-scores[n]['dhp'],n))[:2 if rd=='r1' else 1]
        if not names:return None
    n=names[0]
    d,cl=play(cf(g,'gate'),['smbase',n],g+'_gate')
    s=metrics(d,cl,n)
    if s['losses'] or s['dhp']<0 or s['deck_v']>s['deck_b']:return None
    return n if gate(g,n) else None
def final(winners):
    if (R/'stalemate_final_summary.json').exists():return
    src=tree(path('smbase'));t=copy.deepcopy(src);claimed=set()
    for g in ('ab','an','bn','bp'):
        n=winners.get(g)
        if not n:continue
        if claimed.intersection(OWN[g]):continue
        claimed.update(OWN[g]);v=tree(path(n))
        for i in OWN[g]:t['selector'][i]=v['selector'][i]
    if not claimed:
        record('STALEMATE no GATE winner; retain BASE '+path('smbase')+' SHA256 '+sha(path('smbase')));return
    write('smfinal',t)
    import osp7b2_eval as ev
    used=os1.used_seeds();opps=[]
    for fam,builder,count,seed in [('rf','mk_realfam',6,26112871),('adv','mk_bfadv',5,26112872),('b2b','mk_b2bfam',5,26112873)]:
        out='lab/archetypes/stalemate_final_'+fam
        if not Path(out+'.txt').exists():
            subprocess.run([os1.PY,'lab/r2_tools/'+builder+'.py','--n',str(count),'--seed',str(seed),'--out',out],check=True)
        opps.extend((p,fam) for p,_ in os1.league.read_list(out+'.txt'))
    def semantic(p):
        v=tree(p);v.pop('agent_name',None);return json.dumps(v,sort_keys=True)
    selected={Path(p).resolve() for p,_ in opps};signatures={semantic(p) for p,_ in opps}
    assert len(signatures)==16
    assert not any(semantic(p) in signatures for p in Path('lab/archetypes').rglob('*.yaml') if p.resolve() not in selected)
    p=cf('final','heldout')
    if (C/'stalemate_final_frozen.json').exists():
        assert all(sha(q)==h for q,h in read(C/'stalemate_final_frozen.json').items())
    else:
        assert not Path(p).exists(),'partial final freeze; manual audit needed'
        ev.SALT=11377;cells=list(ev.final_cells(opps,used));assert len(cells)==256
        Path(p).write_text(''.join(' '.join(map(str,c))+' # '+fam+'\n' for c,fam in cells),encoding='utf-8')
        save(C/'stalemate_final_frozen.json',{q:sha(q) for q in [p,path('smfinal'),*[o for o,_ in opps]]})
    append('lab/FINALS_PLAN.md','STALEMATE final frozen: 16 NEW semantic-unique archetypes, 256 pairs / 512 games; salt 11377; '+sha(path('smfinal')))
    d,cl=play(p,['smbase','smfinal'],'final');s=metrics(d,cl,'smfinal');groups={}
    for c in cl:groups.setdefault(ev.region(c[:4]),[]).append(c)
    results={k:metrics(d,v,'smfinal') for k,v in groups.items()}
    affected={SCEN[g] if g!='bp' else 'perch attack' for g in winners if winners[g] and set(OWN[g])<=claimed}
    checks={'rank':(s['points_cand'],s['dhp'],sum(d['smfinal',c[:4]]['kill'] for c in cl))>(s['points_base'],0,sum(d['smbase',c[:4]]['kill'] for c in cl)),
            'roles':all(v['dpts']>=0 and v['deck_v']<=v['deck_b'] if k in affected else v['identical'] for k,v in results.items())}
    # Merged owners must reproduce their full-arm results on known broad controls.
    md,mc=play(cf('all','gate'),['smbase','smfinal'],'merge_identity')
    for g,n in winners.items():
        if not n or (g=='bn' and winners.get('an')):continue
        ref=os1.load(str(R/f'stalemate_{n}_broad.jsonl'))
        checks['owner_'+g]=all(all(md['smfinal',c[:4]][f]==ref[n,c[:4]][f] for f in SIG) for c in mc if changed(g,c))
    points=batt('smfinal');checks['battery']=points>=117
    assert all(sha(q)==h for q,h in read(C/'stalemate_final_frozen.json').items())
    result={'passed':all(checks.values()),'checks':checks,'total':s,'roles':results,'battery':points,'file':path('smfinal'),'sha256':sha(path('smfinal'))}
    save(R/'stalemate_final_summary.json',result)
    record(f"STALEMATE FINAL {'PASS' if result['passed'] else 'FAIL; retain BASE'}: 512/512 games; points {s['points_base']}->{s['points_cand']}, W {s['wb']}->{s['wv']}, X {s['xbase']}->{s['xcand']}, dHP {s['dhp']:+.2f}, battery {points}/120. File {path('smfinal')}, SHA256 {sha(path('smfinal'))}. Full checks/role statistics: lab/results/stalemate_final_summary.json.")
def run():
    import msvcrt
    lock=open(R/'stalemate.lock','a+b');lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    status('waiting for osfinal daemon done; no games')
    while not ready():time.sleep(30)
    prepare();arms=verify()['arms'];winners=read(R/'stalemate_winners.json') if (R/'stalemate_winners.json').exists() else {}
    for g in ('an','ab','bn','bp'):
        if g in winners:continue
        winners[g]=search(g,arms[g]) if arms[g] else None
        save(R/'stalemate_winners.json',winners)
    final(winners);status('daemon done')
if __name__=='__main__':
    try:
        if sys.argv[1]=='prepare':prepare()
        elif sys.argv[1]=='check':
            t=tree('my_agents/_checkpoints/osp7b2.yaml');OUT.mkdir(exist_ok=True)
            for g in OWN:
                for k in range(4 if g.startswith('a') else 1):write('smcheck'+g+str(k),variant(t,g,k))
            print('ten variants load; ownership assertions pass; no games')
        else:run()
    except BaseException:
        status('ERROR '+traceback.format_exc());raise
