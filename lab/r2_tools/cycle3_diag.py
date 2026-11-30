"""Deferred known-cell simulations and recorded-path diagnosis, never selection."""
import sys,json,subprocess
from pathlib import Path
from datetime import datetime
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'lab'),str(ROOT/'lab/r2_tools')]
import cycle3 as chain
import cycle2_trace as traces
def barrier():
    assert chain.ready(),'CYCLE2 still active or terminal status absent'
    assert datetime.now()<datetime(2026,11,29,15,0),'diagnostic launch cutoff'
if __name__=='__main__':
    base,manifest=sys.argv[1:3]
    traces.OUT=ROOT/'lab/results/cycle3_traces';traces.OUT.mkdir(exist_ok=True)
    rows=[json.loads(l) for l in (ROOT/'lab/results/osfinal_final.jsonl').read_text().splitlines()]
    chosen=[r for r in rows if Path(r['cand']).stem=='osfinal' and r.get('scenario')=='perch_offense' and r['side']=='red' and r['tag']!='W']
    assert len(chosen)==3
    for r in chosen:
        barrier();r=dict(r,cand=base)
        target=traces.OUT/(Path(base).stem+'_'+str(r['seed'])+'.json')
        if not target.exists():print(traces.one(r),flush=True)
    selected=[r for r in json.loads(Path(manifest).read_text(encoding='utf-8')) if r['result']==['RED WINS','health_zero'] and any(s in r['file'] for s in ('_headon_','_neutral_'))]
    assert len(selected)==3
    evidence=[]
    for i,r in enumerate(selected):
        barrier();out=traces.OUT/f'playback_{i}.acmi';log=traces.OUT/f'playback_{i}.log'
        if not log.exists():
            with log.open('w',encoding='utf-8') as f:
                done=subprocess.run([sys.executable,'-I','lab/r2_tools/playback.py',base,r['file'],'35',str(out)],stdout=f,stderr=subprocess.STDOUT)
            evidence.append({'file':r['file'],'returncode':done.returncode,'log':str(log)})
        else:evidence.append({'file':r['file'],'log':str(log),'resumed':True})
    Path('lab/results/cycle3_playback_summary.json').write_text(json.dumps(evidence,indent=2),encoding='utf-8')
