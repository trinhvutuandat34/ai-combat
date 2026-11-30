"""CYCLE5 resume (Claude, 11-29 03:25). The 45-min FINAL2 budget expired at 485/512 and the timeout taskkill failed
(access denied), so the orphaned league child finished all 512 games at 03:24 (0 errors). This script scores the
complete FINAL2 panel with cycle5's own rule, then runs the registered task B unchanged.
python lab/r2_tools/cycle5_resume.py a|b"""
import json, sys
from collections import defaultdict
import cycle5 as c


def a():
    d = c.os1.load(c.R / 'final2.jsonl')
    cl = c.os1.read_cells(c.cf('final2'))
    assert all((n, x[:4]) in d and d[n, x[:4]]['condition'] != 'error' for n in ('osp7b2', 'osfinal') for x in cl)
    groups = defaultdict(list)
    for x in cl:
        groups[c.region(x)].append(x)
    roles = {g: c.compare(d, v, 'osp7b2', 'osfinal') for g, v in groups.items()}
    total = c.compare(d, cl, 'osp7b2', 'osfinal')
    identity = all(v['identical'] == v['n'] for g, v in roles.items() if g != 'back_to_back')
    result = {'complete': True, 'note': 'budget 45 min exceeded by ~4 min; orphan child completed 512/512; scored by Claude',
              'passed': identity and roles['back_to_back']['dpoints'] >= 0, 'total': total, 'roles': roles,
              'checks': {'non_b2b_identity': identity, 'b2b_points': roles['back_to_back']['dpoints'] >= 0}, 'battery': None}
    c.save(c.R / 'final2_summary.json', result)
    c.record('FINAL2 ' + ('PASS' if result['passed'] else 'FAIL') + ' (scored 03:25 by Claude after budget overrun) ' + json.dumps(result))
    for g, v in sorted(roles.items()):
        print(g, v['n'], 'dpts', v['dpoints'], 'dHP %+.2f' % v['dHP'], 'identical', v['identical'], v['osp7b2']['WDLX'], '->', v['osfinal']['WDLX'])
    print('total dpts', total['dpoints'], 'dHP %+.2f' % total['dHP'], 'passed', result['passed'])


def b():
    import msvcrt
    f = open(c.R / 'cycle5.lock', 'a+b')
    f.seek(0)
    msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
    c.idle()
    c.verify()
    try:
        c.task_b()
    except BaseException:
        import traceback
        c.record('CYCLE5 B stopped; no incomplete promotion: ' + traceback.format_exc())
        raise
    finally:
        c.status('daemon done')


if __name__ == '__main__':
    {'a': a, 'b': b}[sys.argv[1]]()
