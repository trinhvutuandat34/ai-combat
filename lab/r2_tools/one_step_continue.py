"""Sequential OSP2 > OSB2 > OSN > gated merge > one final evaluation."""
from pathlib import Path
from datetime import datetime
import hashlib,importlib,json,msvcrt,os,subprocess,sys,time,traceback
ROOT=Path(__file__).resolve().parents[2]
os.chdir(ROOT)
sys.path[:0]=[str(ROOT/'lab'),str(ROOT/'lab/r2_tools')]
import os1
from one_step_verify import checkpoints,verify_manifest
R=Path('lab/results')
ENV=dict(os.environ,PYTHONPATH='lab;lab/r2_tools',PYTHONUTF8='1')
ENV.pop('AICOMBAT_WEZ_SCHEDULE',None)
lock=open(R/'one_step_supervisor.lock','a+b');lock.seek(0)
msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
def stamp(step,msg):
    with (R/f'{step}_status.txt').open('a',encoding='utf-8') as f:f.write(f'{datetime.now().isoformat(timespec="seconds")} {msg}\n')
def append(file,msg):
    with Path(file).open('a',encoding='utf-8') as f:f.write('\n'+msg+'\n')
def run(step,action):
    subprocess.run([sys.executable,'-u','lab/r2_tools/one_step_daemon.py',step,action],env=ENV,check=True)
def summarize(step,d):
    chunks=[]
    for rd in ('r1','r2','r3','val'):
        p=R/f'{step}_{rd}.txt'
        if p.exists():chunks.append(p.read_text(encoding='utf-8'))
    gate='PASS' if d['passed'] else ('not applicable (no VAL winner)' if d['winner']=='none' else 'FAIL')
    result=f'## {datetime.now():%m-%d %H:%M} {step.upper()} results\n- VAL winner {d["winner"]}; GATE {gate}. '+json.dumps(d.get('checks',{}))+f'; battery {d.get("battery","not run")}.\n'
    append('lab/FINALS_PLAN.md',result+'\n'+ '\n'.join(chunks))
    # Last selection round is the meaningful terminal result for eliminated searches.
    terminal=chunks[-1] if chunks else 'No round report.'
    append('lab/FINALS_REPORT.md',result+'\n'+terminal)
def register(step):
    m=importlib.import_module(step)
    files=[Path(m.__file__),Path(m.BASE),*[Path(m.vpath(v)) for v,_,_ in m.VAR],*[Path(m.cfile(rd)) for rd,*_ in m.ROUNDS]]
    manifest={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    mp=Path(f'lab/_chk/{step}_execution_frozen.json')
    if mp.exists():assert json.loads(mp.read_text())==manifest
    else:mp.write_text(json.dumps(manifest,indent=2)+'\n')
    body=f'## {datetime.now():%m-%d %H:%M} {step.upper()} execution registration (before first game)\n- Question: further improve '+('back-to-back vs osbv02' if step=='osb2' else 'neutral vs blo_15')+'. Original registration and every selection/gate rule unchanged.\n- Variants: '+ '; '.join(v+': '+note for v,note,_ in m.VAR)+'.\n- Cells: '+ ', '.join(m.cfile(rd) for rd,*_ in m.ROUNDS)+f'; salt {m.SALT}; saved pools/counts/seeds unchanged. All paired against {m.BN}; eight CPU workers, sequential.\n- Exact source/arms/cells SHA256: lab/_chk/{step}_execution_frozen.json. Original identity and >=117 battery rules apply, with the user-authorized battery_v340d exception.'
    append('lab/FINALS_PLAN.md',body)
def finish(decisions):
    from osfinal_merge import build
    merged=build(decisions)
    if merged is None:
        msg='No GATE winner; no merged file or final evaluation required. Retain my_agents/_checkpoints/osp7b2.yaml.'
        for p in ('lab/FINALS_PLAN.md','lab/FINALS_REPORT.md'):append(p,f'## {datetime.now():%m-%d %H:%M} final disposition\n- '+msg)
        stamp('osfinal','winner none; gate FAIL (no candidate); daemon done')
        return
    path,digest=merged
    registration=f'''## {datetime.now():%m-%d %H:%M} OSFINAL registration (before first game)
- Question: do all independently gated component improvements retain owner behavior and improve osp7b2 together? Candidate {path}, SHA256 {digest}; baseline read-only osp7b2 (62a417cc).
- Merge only GATE winners, with explicit non-overlapping ownership: b2b 0-3, neutral 5, perch attack 7-23. Exact owners/affected roles in lab/_chk/osfinal_owners.json; unchanged children and metadata asserted.
- Integration: every observed component win flip in either direction plus controls per owner/role/side/b2b energy cell, compared exactly with frozen owner rows (tag, points, condition, HP, kills, time, WEZ, ATA). Controls are diagnostic known cells, not fresh final games.
- Final: 16 NEW archetype opponents, four each from mk_realfam (seed 26112841), mk_bfadv (26112842), mk_b2bfam (26112843), and newly parameterized generic low turners. No replay-fitted stand-ins. New generator seeds/parameters fixed in osfinal_eval.py before results; no adaptive choice.
- Salt 11371, historical seeds excluded. 256 paired starts / 512 games, 16 cells per opponent per arm: four per scenario; balanced sides, perch seeds shared across sides, b2b energy cells 0-3. Inputs frozen with SHA256 before first game at lab/_chk/osfinal_frozen.json.
- Promotion EXACTLY as osp7b2_eval.py: complete valid coverage and integration identity; strictly better official ranking tuple (points, mean HP difference, kill wins); no net point loss or extra deck losses in EACH changed role; exact outcomes in all unaffected roles; unchanged battery_v340d >=117/120. Complete tie retains osp7b2. Battery is the explicit user-authorized replay-fitted-opponent exception.
- Report opponent-bootstrap 95% intervals, role/side/b2b-cell regressions and matched kill time. One final evaluation only; failure retains osp7b2. Eight CPU workers, no concurrent search. Completion deadline 11-29 16:00 KST.
'''
    append('lab/FINALS_PLAN.md',registration)
    stamp('osfinal','run start')
    with (R/'osfinal_run.log').open('a',encoding='utf-8') as log:
        subprocess.run([sys.executable,'-u','lab/r2_tools/osfinal_eval.py','freeze'],env=ENV,stdout=log,stderr=subprocess.STDOUT,check=True)
        subprocess.run([sys.executable,'-u','lab/r2_tools/osfinal_eval.py','run','--workers','8'],env=ENV,stdout=log,stderr=subprocess.STDOUT,check=True)
    checkpoints()
    summary=json.loads((R/'osfinal_final_summary.json').read_text())
    verdict='PASS' if summary['passed'] else 'FAIL; retain osp7b2'
    total=summary['total'];a=total['osp7b2'];b=total['osfinal']
    result=f'## {datetime.now():%m-%d %H:%M} OSFINAL results\n- {path}; SHA256 {digest}; evaluation {verdict}.\n- 512/512 final games, integration {summary["identity_cells"]} cells; checks '+json.dumps(summary['checks'])+f'.\n- Points {a["points"]}->{b["points"]}, W-D-L-X {a["record"]}->{b["record"]}, HP difference {a["hp_diff"]:.3f}->{b["hp_diff"]:.3f}, flips +{total["win_flips"][0]}/-{total["win_flips"][1]}, deck {a["deck"]}->{b["deck"]}; battery {summary["battery_points"]}/120.\n- Full role/side/family/energy-cell statistics and intervals: lab/results/osfinal_final_summary.json.\n'
    for p in ('lab/FINALS_PLAN.md','lab/FINALS_REPORT.md'):append(p,result)
    stamp('osfinal','winner '+('osfinal' if summary['passed'] else 'osp7b2'))
    stamp('osfinal','gate '+verdict)
    stamp('osfinal','daemon done')
def main():
    # Original OSP2 daemon is still active; wait for its completion without touching it.
    while True:
        text=(R/'osp2_status.txt').read_text(encoding='utf-8')
        if 'daemon ERROR' in text:raise RuntimeError('OSP2 daemon failed')
        if 'daemon done' in text:break
        time.sleep(10)
    decisions={}
    skip_lower=False
    for step in ('osp2','osb2','osn'):
        checkpoints()
        if step!='osp2':
            # Reserve at least six hours for final evaluation; lower-priority OSN is skipped first.
            cutoff=datetime(2026,11,29,6 if step=='osb2' else 10)
            if skip_lower or datetime.now()>=cutoff:
                skip_lower=True
                decisions[step]={'winner':'none','passed':False,'skipped':'deadline reserve'}
                stamp(step,'skipped for merged-eval deadline; daemon done')
                append('lab/FINALS_PLAN.md',f'- {datetime.now():%m-%d %H:%M} {step} skipped for deadline reserve.')
                continue
            register(step);run(step,'run')
        verify_manifest(f'lab/_chk/{step}_execution_frozen.json')
        run(step,'gate')
        decisions[step]=json.loads((R/f'{step}_decision.json').read_text())
        summarize(step,decisions[step])
        (R/'one_step_decisions.json').write_text(json.dumps(decisions,indent=2)+'\n')
    finish(decisions)
try:main()
except BaseException:
    stamp('osfinal','supervisor ERROR '+traceback.format_exc())
    raise
