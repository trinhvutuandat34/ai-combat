"""Run exactly one search action, with exclusive process lock and verified gate evidence."""
from datetime import datetime
from pathlib import Path
import json,msvcrt,os,subprocess,sys,traceback
ROOT=Path(__file__).resolve().parents[2]
os.chdir(ROOT)
sys.path[:0]=[str(ROOT/'lab'),str(ROOT/'lab/r2_tools')]
from one_step_verify import checkpoints,gate_evidence,verify_manifest
step,action=sys.argv[1:3]
assert step in ('osp2','osb2','osn') and action in ('run','gate')
lock=open('lab/results/one_step_action.lock','a+b');lock.seek(0)
msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
status=Path(f'lab/results/{step}_status.txt')
def stamp(s):
    with status.open('a',encoding='utf-8') as f:f.write(f'{datetime.now().isoformat(timespec="seconds")} {s}\n')
env=dict(os.environ,PYTHONPATH='lab;lab/r2_tools',PYTHONUTF8='1')
env.pop('AICOMBAT_WEZ_SCHEDULE',None)
try:
    checkpoints();verify_manifest(f'lab/_chk/{step}_execution_frozen.json')
    if action=='run':
        assert not Path(f'lab/results/{step}_winner.txt').exists(), 'search already completed'
    else:
        log=Path(f'lab/results/{step}.log').read_text(encoding='utf-8')
        assert f'{step.upper()} GATE ' not in log,'gate already consumed'
    stamp(f'{action} start')
    with open(f'lab/results/{step}_run.log','a',encoding='utf-8') as log:
        subprocess.run([sys.executable,'-u',f'lab/r2_tools/{step}.py',action],env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
    checkpoints();verify_manifest(f'lab/_chk/{step}_execution_frozen.json')
    if action=='run':
        stamp('winner '+Path(f'lab/results/{step}_winner.txt').read_text().strip())
    else:
        decision=gate_evidence(step)
        Path(f'lab/results/{step}_decision.json').write_text(json.dumps(decision,indent=2)+'\n',encoding='utf-8')
        stamp('gate '+('PASS' if decision['passed'] else 'FAIL')+(' (no VAL winner)' if decision['winner']=='none' else ' '+json.dumps(decision['checks'])))
    stamp('daemon done')
except BaseException:
    stamp('daemon ERROR '+traceback.format_exc())
    raise
