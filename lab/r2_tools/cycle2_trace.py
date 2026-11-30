"""Known-cell diagnostics only; run with -I. One pool is the sole game job."""
import sys,json,contextlib,io
from pathlib import Path
from collections import Counter
from multiprocessing import Pool
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'lab')]
import league_scan as ls
OUT=ROOT/'lab/results/cycle2_traces'
def one(r):
    import aircombat.engine.match as m
    from aircombat.engine.factory import load_policy,make_pilot
    from aircombat.engine.scenarios import initial_conditions,wez_profile
    m.auto_debrief=lambda *a,**kw:None
    sc=r.get('scenario','neutral_duel');ic=initial_conditions(sc,seed=r['seed'])
    paths=[r['cand'],r['opponent']] if r['side']=='blue' else [r['opponent'],r['cand']]
    pilots=[]
    for color,p in zip(('blue','red'),paths):
        policy,doc=load_policy(p);pilots.append(make_pilot(color.title(),ic[color],policy,doc))
    name=Path(r['cand']).stem+'_'+str(r['seed']);p=OUT/(name+'.acmi')
    with contextlib.redirect_stdout(io.StringIO()):
        result=m.Match(*pilots,duration_s=300,acmi_path=str(p),progress=False,log_hz=120,wez=wez_profile(sc)).run()
    d=ls.read(str(p),me_color=r['side'].title(),dt=1/120)
    bins=[]
    for lo,hi in ((0,60),(60,120),(120,150),(150,180),(180,240),(240,301)):
        sides={}
        for side in ('me','op'):
            ss=[s for t,s in zip(d['t'],d[side]) if lo<=t<hi]
            if not ss:continue
            sides[side]={'nodes':Counter(s['node'] for s in ss),'min_alt':min(s['z'] for s in ss),
                         'min_speed':min(s['kcas'] for s in ss),'mean_speed':sum(s['kcas'] for s in ss)/len(ss),
                         'hp_end':ss[-1]['hp'],'min_range_ata':min((s['ata'] for s in ss if 500<=s['rng']<=3000),default=None)}
        bins.append({'time':[lo,hi],'sides':sides})
    hits=[e for e in d['events'] if e['d']>0]
    summary={'input':r,'result':d['result'],'bins':bins,'first_hits':hits[:12], 'damage_by_node':Counter()}
    for e in hits:summary['damage_by_node'][e['victim']+':'+e['my_node']]+=e['d']
    (OUT/(name+'.json')).write_text(json.dumps(summary,indent=2),encoding='utf-8')
    return name,d['result']
if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    rows=[json.loads(l) for l in open(ROOT/'lab/results/stalemate_an_r1.jsonl')]
    chosen=[r for r in rows if r['seed'] in (2202463862,2925823061) and r['side']=='blue' and any(n in r['cand'] for n in ('smbase.yaml','sman3.yaml'))]
    rows=[json.loads(l) for l in open(ROOT/'lab/results/osfinal_final.jsonl')]
    chosen += [r for r in rows if Path(r['cand']).stem=='osfinal' and r['tag']!='W' and r['seed'] in (1957319228,960613001,2556553879)]
    assert len(chosen)==7
    with Pool(7) as p:
        for x in p.imap_unordered(one,chosen):print(x,flush=True)
