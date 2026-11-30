"""CYCLE7: cell-zero-only OSN/OSB2 racing, frozen before games, one job at a time."""
import copy
import hashlib
import json
import os
from pathlib import Path
import random
import statistics
import subprocess
import sys
import time
import traceback
from datetime import datetime, timedelta
from collections import Counter

import yaml
import os1
import battery
import cycle4
from os1 import apply, stats, rank, play, line, read_cells, used_seeds

BASE = 'my_agents/_checkpoints/osfinal.yaml'
BASESHA = '5bbb2986910087852f98e68537b549614e21fd4a34ceacf95580f725a8b22a17'
BN = 'osfinal'
OUT = Path('my_agents/_sweep/finals/osc')
R = Path('lab/results')
C = Path('lab/_chk')
OUTF = str(R/'osc.jsonl')
CAND = 'my_agents/_sweep/finals/combo/oscf.yaml'
FROZEN = C/'osc_frozen.json'
os1.LOG = str(R/'osc.log')
SALT = 11400
LAUNCH = datetime(2026, 11, 29, 12, 30)
VAL_START = datetime(2026, 11, 29, 14, 30)
SEARCH_END = datetime(2026, 11, 29, 15, 15)
HARD = datetime(2026, 11, 29, 17, 30)
DEADLINE = SEARCH_END-timedelta(seconds=60)
VAR = [
    ('c01', 'a', 'aim_above_ft', -2000),
    ('c02', 'a', 'aim_above_ft', -1500),
    ('c03', 'a', 'aim_above_ft', -3000),
    ('c04', 'a', 'g_full_ata_deg', 35),
    ('c05', ('c', 'nose_far', 0), 'ata_deg', 60),
    ('c06', ('c', 'elapsed', 0), 'min_s', 15.0),
]
ROUNDS = [
    ('r1', ('rf4_v', 'fin2_b2b', 'fin4_b2b'), 24, ('mx4',), 16),
    ('r2', ('rf4_v', 'fin2_b2b', 'fin4_b2b'), 24, ('mx4',), 16),
    ('val', ('rf5_v', 'fin6_b2b', 'adv2_val'), 32, ('hh1', 'hh2'), 16),
]
SIG = ('tag', 'points', 'hp_me', 'hp_opp', 'kill', 'time_s')


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def save(p, obj):
    Path(p).write_text(json.dumps(obj, indent=2)+'\n', encoding='utf-8')


def read(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))


def status(s):
    with (R/'osc_status.txt').open('a', encoding='utf-8') as f:
        f.write(datetime.now().isoformat(timespec='seconds')+' '+s+'\n')
    print(s, flush=True)


def record(s):
    status(s)
    with Path('lab/FINALS_PLAN.md').open('a', encoding='utf-8') as f:
        f.write('\n'+s+'\n')


def vpath(v):
    return str(OUT/(v+'.yaml'))


def cfile(rd):
    return str(C/f'osc_{rd}.txt')


def tree(p):
    return yaml.load(Path(p).read_text(encoding='utf-8'), Loader=yaml.CSafeLoader)


def semantic(p):
    t = tree(p)
    t.pop('agent_name', None)
    return json.dumps(t, sort_keys=True)


def ownership(t, src):
    assert len(t['selector']) == len(src['selector']) == 24
    assert t['selector'][0] != src['selector'][0]
    check = copy.deepcopy(t)
    check['selector'][0] = copy.deepcopy(src['selector'][0])
    check['agent_name'] = src['agent_name']
    assert check == src, 'change outside child 0 / agent_name'


def build():
    from aircombat.engine.factory import load_policy
    assert sha(BASE) == BASESHA
    OUT.mkdir(exist_ok=True)
    src = tree(BASE)
    seq = [s for _, s, n in os1.items(src['selector'][0]['sequence'][1]['selector']) if n == 'b2b_turn_down']
    assert len(seq) == 1
    assert seq[0] == [
        {'inverter': {'condition': {'name': 'elapsed', 'min_s': 30.0}}},
        {'condition': {'name': 'nose_far', 'ata_deg': 45}},
        {'action': {'name': 'b2b_turn_down', 'pursuit': 'pure', 'g_burst': 1.0,
                    'g_full_ata_deg': 20, 'aim_above_ft': -2500}}]
    manifest = []
    for vid, target, key, value in VAR:
        t = copy.deepcopy(src)
        changes = apply(t, 0, 'b2b_c0', [('b2b_turn_down', target, key, value)])
        name = 'osc'+vid
        t['agent_name'] = name
        ownership(t, src)
        p = Path(vpath(name))
        text = yaml.safe_dump(t, sort_keys=False)
        assert not p.exists() or p.read_text(encoding='utf-8') == text
        p.write_text(text, encoding='utf-8')
        load_policy(str(p))
        manifest.append({'name': name, 'sha256': sha(p), 'changes': changes})
    save(OUT/'MANIFEST.json', manifest)
    return manifest


def opps(pools):
    return [p for name in pools for p, _ in os1.league.read_list('lab/archetypes/'+name+'.txt')]


def seed(rng, used, mod=None):
    while True:
        s = rng.randrange(1, 2**32)
        if s not in used and (mod is None or s % 4 == mod):
            used.add(s)
            return s


def writecells(rd, rows):
    p = Path(cfile(rd))
    assert not p.exists(), 'consumed cells: '+str(p)
    p.write_text(''.join(f'{o} {s} {side} {sc} # {g}\n' for o, s, side, sc, g in rows), encoding='utf-8')


def generate(prefix, counts, seeds):
    result = []
    for family, builder, n, s in zip(('rf', 'adv', 'b2b'), ('mk_realfam', 'mk_bfadv', 'mk_b2bfam'), counts, seeds):
        out = 'lab/archetypes/'+prefix+'_'+family
        assert not Path(out).exists() and not Path(out+'.txt').exists()
        subprocess.run([os1.PY, 'lab/r2_tools/'+builder+'.py', '--n', str(n), '--seed', str(s), '--out', out], check=True,
                       stdout=subprocess.DEVNULL)
        members = opps((prefix+'_'+family,))
        assert len(members) == n
        result += members
    return result


def prepare():
    assert datetime.now() < LAUNCH
    idle()
    assert not FROZEN.exists()
    manifest = build()
    prior = [p for p in C.glob('*.txt') if p.name.startswith(('osb', 'b2bscan', 'osf', 'osg', 'osh', 'osi'))]
    prior_opps = {l.split()[0].replace(chr(92), '/') for p in prior
                  for l in p.read_text(encoding='utf-8-sig').splitlines() if l.strip() and not l.lstrip().startswith('#')}
    for _, gp, _, hp, _ in ROUNDS:
        assert not set(opps(gp+hp)) & prior_opps, 'pool already used by excluded study'
    used, rng, taken = used_seeds(), random.Random(SALT), set()
    stages = {}
    for rd, gp, ng, hp, nh in ROUNDS:
        rows = []
        stages[rd] = {}
        for g, pools, count in [('G', gp, ng), ('H', hp, nh)]:
            selected = rng.sample(sorted(set(opps(pools))-taken), count)
            taken.update(selected)
            stages[rd][g] = selected
            for i, o in enumerate(selected):
                for j in range(2):
                    rows.append((o, seed(rng, used, 0), ('blue', 'red')[(i+j) % 2], 'back_to_back', g))
        writecells(rd, rows)
    gate = generate('osc_gate', (12, 10, 10), (261129141, 261129142, 261129143))
    final = generate('osc_final', (6, 5, 5), (261129151, 261129152, 261129153))
    selected = {Path(p).resolve() for p in gate+final}
    signatures = {semantic(p) for p in gate+final}
    assert len(signatures) == 48, 'new pools contain semantic duplicates'
    assert not any(semantic(p) in signatures for p in Path('lab/archetypes').rglob('*.yaml') if p.resolve() not in selected)
    rows = []
    for o in gate:
        for mod in range(4):
            s = seed(rng, used, mod)
            rows += [(o, s, side, 'back_to_back', 'G') for side in ('blue', 'red')]
    writecells('broad', rows)
    rows = []
    for o in gate[::2]:
        for sc in ('neutral_duel', 'perch_offense', 'butterfly'):
            s = seed(rng, used)
            rows += [(o, s, side, sc, 'G') for side in ('blue', 'red')]
    writecells('identity', rows)
    rng = random.Random(11401)
    rows = []
    for o in final:
        for _ in range(8):
            s = seed(rng, used, 0)
            rows += [(o, s, side, 'back_to_back', 'G') for side in ('blue', 'red')]
    assert len(rows) == 256
    writecells('final', rows)
    files = [cfile(rd) for rd in ('r1', 'r2', 'val', 'broad', 'identity', 'final')]
    deps = [__file__, 'lab/r2_tools/osc_chain.ps1', BASE, 'lab/r2_tools/os1.py', 'lab/r2_tools/cycle4.py',
            'lab/league.py', 'lab/r2_tools/battery.py', 'lab/r2_tools/cycle3.py', 'lab/r2_tools/freshrows.py',
            *['lab/r2_tools/'+b+'.py' for b in ('mk_realfam', 'mk_bfadv', 'mk_b2bfam')], battery.CELLS, 'metadata.json',
            *[vpath('osc'+v[0]) for v in VAR], *files, *taken, *gate, *final,
            *[o for o, _, _ in battery.read_battery()]]
    save(FROZEN, {'env': os1.league.env_fingerprint(), 'sha256': {str(p): sha(p) for p in deps},
                  'rounds': ROUNDS, 'stages': stages, 'gate_opps': gate, 'final_opps': final,
                  'excluded_cells': [str(p) for p in prior], 'manifest': manifest})
    registration = '''## CYCLE7 / OSC registration — 2026-11-29, before any OSC game
H7: high-fast b2b cell0 turn-down retuning, motivated by B2BSCAN/OSB2 evidence; no replay fitting.
Read-only BASE my_agents/_checkpoints/osfinal.yaml SHA256 '''+BASESHA+'''. Only child0 changes; children1-23/doctrine/full remaining tree asserted identical.
Variants c01 aim -2000; c02 -1500; c03 -3000; c04 g_full_ata_deg35; c05 nose_far ATA60; c06 elapsed cutoff15s. All modify b2b_turn_down, one scalar each.
SALT11400, used_seeds exclusion, rejection draw seed%4==0, two seeds/opponent, alternating side. r1/r2 disjoint opponents.
r1/r2 G24 from rf4_v+fin2_b2b+fin4_b2b; H16 mx4. VAL held-out pools G32 rf5_v+fin6_b2b+adv2_val; H16 hh1+hh2. Whole pools verified unused by OSB/OSB2/B2BSCAN/OSF-OSI cell files, including osh.txt.
r1 80cells x7 arms=560games: top3 F>0, deckL<=base+1. r2 cumulative 160cells, at most320 new games: top2 F>=.05,dG>=-.02,dHP>=0,deckL<=base+1,flips-<=flips+. Every round must be complete/error-free.
VAL 96cells, at most288games: no missing,F>0,dG>=-.02,dHP>=0,deckL<=base,flips-<=flips++1; winner best F (os1 rank tie-break dHP/name).
Only VAL winner creates combo/oscf.yaml; exact winner tree except agent_name. GATE new32 archetypes osc_gate_rf/adv/b2b (12/10/10; builder seeds261129141/142/143): b2b4cells both sides=256pairs, cells1-3 exact tag/points/both HP/kill/time identity, cell0 dpts>=0,dHP>=-1,deck<=base. Other-scenario identity:16 archetypes, one seed/scenario, neutral/perch/butterfly both sides=96pairs (neutral both sides adds coverage). battery_v340d authorized exception >=117/120 with provenance/error/completeness checks.
FINAL conditional on gate PASS: osc_final_rf/adv/b2b new16 semantic-unique archetypes (6/5/5; builder seeds261129151/152/153), salt11401, eight fresh cell0 seeds/opponent x both sides=256pairs/512games. PROMOTE evidence only if points strictly greater,dHP>=0,deck<=base; report opponent-cluster dpts CI,dHP,W/D/L/X,mean win time. Checkpoints never written.
One detached osc_chain.ps1 via detach.ps1, eight workers, exclusive lock/consumed-run guard; no concurrent game jobs. Launch by12:30 KST; VAL must start before14:30, search end15:15; gate/final end17:30. Stop children60seconds before deadlines for cleanup; taskkill check=False, verify descendants exited, never proceed after incomplete job. r1 throughput logs projected stage ETAs; child jobs receive remaining stage budget (no aggressive per-job timeout). Status lab/results/osc_status.txt ends exact line daemon done.
Frozen hashes/cells/opponents/environment: lab/_chk/osc_frozen.json; candidate manifest my_agents/_sweep/finals/osc/MANIFEST.json. No commits/uploads.
'''
    record(registration)
    verify()
    print('registration_line', next(i for i, s in enumerate(Path('lab/FINALS_PLAN.md').read_text(encoding='utf-8').splitlines(), 1) if s.startswith('## CYCLE7 / OSC')))


def verify():
    m = read(FROZEN)
    assert 'AICOMBAT_WEZ_SCHEDULE' not in os.environ
    assert os1.league.env_fingerprint() == m['env']
    assert all(sha(p) == h for p, h in m['sha256'].items()), 'frozen input changed'
    if (C/'osc_selected.json').exists():
        s = read(C/'osc_selected.json')
        assert sha(CAND) == s['sha256']


def idle():
    ps = cycle4.processes()
    allowed = {os.getpid()}
    p = os.getpid()
    while p in ps and ps[p][0] not in allowed:
        p = ps[p][0]
        allowed.add(p)
    others = {p: e for p, (_, e) in ps.items() if e.startswith('python') and p not in allowed}
    assert not others, ('other Python job; refusing launch', others)


def descendants(ps, root):
    found = {root}
    while True:
        new = found | {p for p, (parent, _) in ps.items() if parent in found}
        if new == found:
            return found
        found = new


def job(args, label):
    idle()
    verify()
    seconds = (DEADLINE-datetime.now()).total_seconds()
    if seconds <= 0:
        raise TimeoutError('deadline before '+label)
    if label == 'val' and datetime.now() >= VAL_START:
        raise TimeoutError('VAL not started before14:30; no winner')
    start = time.monotonic()
    with (R/f'osc_{label}_child.log').open('a', encoding='utf-8') as log:
        p = subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT)
        tracked = {p.pid}
        status(f'child {p.pid} {label}; generous timeout {seconds:.0f}s to {DEADLINE.isoformat()}')
        try:
            while True:
                ps = cycle4.processes()
                tracked.update(descendants(ps, p.pid))
                if p.poll() is not None and not tracked.intersection(ps):
                    break
                if time.monotonic()-start >= seconds:
                    raise TimeoutError(label+' incomplete at deadline')
                time.sleep(2)
        finally:
            # Also drain on an unexpected error. No later job is allowed after a timeout.
            ps = cycle4.processes()
            tracked.update(descendants(ps, p.pid))
            live = tracked.intersection(ps)
            if p.poll() is None or live:
                for pid in sorted(live):
                    subprocess.run(['taskkill', '/PID', str(pid), '/T', '/F'], stdout=log, stderr=log, check=False)
                cleanup = time.monotonic()+50
                while tracked.intersection(cycle4.processes()) and time.monotonic() < cleanup:
                    time.sleep(1)
                assert not tracked.intersection(cycle4.processes()), 'child cleanup unconfirmed; abort chain'
        assert p.returncode == 0, (label, p.returncode)
    verify()
    return time.monotonic()-start


def complete(out, cl, names):
    d = os1.load(out)
    assert all((n, c[:4]) in d and d[n, c[:4]]['condition'] != 'error' for n in names for c in cl), 'missing/error rows'
    return d


def run_panel(rd, names, search=True):
    out = OUTF if search else str(R/f'osc_{rd}.jsonl')
    paths = [BASE if n == BN else CAND if n == 'oscf' else vpath(n) for n in names]
    elapsed = job([os1.PY, __file__, '_play', cfile(rd), out, *paths], rd)
    cl = read_cells(cfile(rd))
    return complete(out, cl, names), cl, elapsed


def eligible(s, rd):
    if s['miss']:
        return False
    if rd == 'r1':
        return s['F'] > 0 and s['deck_v'] <= s['deck_b']+1
    common = s['dG'] >= -.02 and s['dhp'] >= 0
    if rd == 'r2':
        return common and s['F'] >= .05 and s['deck_v'] <= s['deck_b']+1 and s['dn'] <= s['up']
    return common and s['F'] > 0 and s['deck_v'] <= s['deck_b'] and s['dn'] <= s['up']+1


def search():
    keep = ['osc'+v[0] for v in VAR]
    cumulative = []
    winner = 'none'
    for rd, *_ in ROUNDS:
        if not keep:
            break
        if rd == 'val' and datetime.now() >= VAL_START:
            status('VAL not started by14:30: no winner')
            break
        d, cl, elapsed = run_panel(rd, [BN]+keep)
        if rd == 'r1':
            rate = 560/elapsed
            eta = datetime.now()
            projections = {}
            for stage, games in [('r2', 320), ('val', 288), ('gate', 744), ('final', 512)]:
                eta += timedelta(seconds=games/rate)
                projections[stage] = eta.isoformat(timespec='seconds')
            save(R/'osc_throughput.json', {'games': 560, 'seconds': elapsed, 'games_per_second': rate, 'projected_stage_end': projections})
            status('r1 measured throughput '+json.dumps(read(R/'osc_throughput.json')))
        cumulative = cl if rd == 'val' else cumulative+cl
        complete(OUTF, cumulative, [BN]+keep)
        scores = {v: stats(d, v, cumulative, BN) for v in keep}
        keep = [v for v in rank(scores) if eligible(scores[v], rd)][:3 if rd == 'r1' else 2 if rd == 'r2' else 1]
        report = '\n'.join(line(scores[v], 'KEEP' if v in keep else '') for v in rank(scores))
        (R/f'osc_{rd}.txt').write_text(report+'\nsurvivors: '+(' '.join(keep) or 'none')+'\n', encoding='utf-8')
        save(R/f'osc_{rd}_scores.json', scores)
        record('CYCLE7 '+rd+'\n'+report+'\nsurvivors: '+(' '.join(keep) or 'none'))
        if rd == 'val':
            winner = keep[0] if keep else 'none'
    (R/'osc_winner.txt').write_text(winner+'\n', encoding='utf-8')
    return winner


def summary(d, cl):
    s = stats(d, 'oscf', cl, BN)
    for name in (BN, 'oscf'):
        rows = [d[name, c[:4]] for c in cl]
        counts = Counter(r['tag'] for r in rows)
        wins = [r['time_s'] for r in rows if r['tag'] == 'W']
        s[name] = {'points': sum(r['points'] for r in rows), 'WDLX': {t: counts[t] for t in 'WDLX'},
                   'win_time_s': statistics.mean(wins) if wins else None}
    s['identical'] = sum(all(d[BN, c[:4]][k] == d['oscf', c[:4]][k] for k in SIG) for c in cl)
    return s


def gate(winner):
    global DEADLINE
    DEADLINE = HARD-timedelta(seconds=60)
    src, base = tree(vpath(winner)), tree(BASE)
    ownership(src, base)
    val = read_cells(cfile('val'))
    d = complete(OUTF, val, [BN, winner])
    assert eligible(stats(d, winner, val, BN), 'val')
    assert not Path(CAND).exists()
    candidate = copy.deepcopy(src)
    candidate['agent_name'] = 'oscf'
    Path(CAND).write_text(yaml.safe_dump(candidate, sort_keys=False), encoding='utf-8')
    from aircombat.engine.factory import load_policy
    load_policy(CAND)
    check = tree(CAND)
    check['agent_name'] = winner
    assert check == src
    save(C/'osc_selected.json', {'winner': winner, 'sha256': sha(CAND)})
    record('CYCLE7 VAL winner '+winner+'; candidate '+CAND+' SHA256 '+sha(CAND))
    d, cl, _ = run_panel('broad', [BN, 'oscf'], False)
    cells = {i: summary(d, [c for c in cl if c[1] % 4 == i]) for i in range(4)}
    c0 = cells[0]
    checks = {'cells1_3_identity': all(cells[i]['identical'] == cells[i]['n'] for i in (1, 2, 3)),
              'cell0_points': c0['dpts'] >= 0, 'cell0_hp': c0['dhp'] >= -1, 'cell0_deck': c0['deck_v'] <= c0['deck_b']}
    result = {'passed': False, 'checks': checks, 'cells': cells}
    if all(checks.values()):
        d, cl, _ = run_panel('identity', [BN, 'oscf'], False)
        identity = summary(d, cl)
        result['identity'] = identity
        checks['other_scenarios_identity'] = identity['identical'] == identity['n']
    if all(checks.values()):
        job([os1.PY, 'lab/r2_tools/battery.py', CAND, 'osc_battery', '--workers', '8'], 'battery')
        assert read(R/'osc_battery.prov.json') == battery.stamp(CAND)
        rows = read(R/'osc_battery.json')['rows']
        assert len(rows) == 40 and all(r['condition'] != 'error' for r in rows)
        result['battery'] = sum(r['points'] for r in rows)
        checks['battery'] = result['battery'] >= 117
    result['passed'] = all(checks.values()) and 'battery' in checks
    save(R/'osc_gate_summary.json', result)
    record('CYCLE7 GATE '+json.dumps(result))
    if not result['passed']:
        return
    d, cl, _ = run_panel('final', [BN, 'oscf'], False)
    s = summary(d, cl)
    passed = s['oscf']['points'] > s[BN]['points'] and s['dhp'] >= 0 and s['deck_v'] <= s['deck_b']
    result = {'passed': passed, 'summary': s, 'file': CAND, 'sha256': sha(CAND)}
    save(R/'osc_final_summary.json', result)
    record('CYCLE7 FINAL '+('PROMOTE eligible' if passed else 'REJECT; retain osfinal')+' '+json.dumps(result))


def run():
    import msvcrt
    lock = (R/'osc.lock').open('a+b')
    lock.seek(0)
    msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
    assert not (R/'osc_started.json').exists(), 'consumed chain: do not duplicate'
    save(R/'osc_started.json', {'pid': os.getpid(), 'time': datetime.now().isoformat()})
    try:
        assert datetime.now() < LAUNCH, 'missed12:30 launch deadline'
        verify()
        status('daemon start PID '+str(os.getpid()))
        winner = search()
        if winner != 'none':
            gate(winner)
        else:
            record('CYCLE7 no winner; retain osfinal')
    except BaseException:
        if not (R/'osc_winner.txt').exists():
            (R/'osc_winner.txt').write_text('none\n', encoding='utf-8')
        record('CYCLE7 stopped; no promotion; retain osfinal\n'+traceback.format_exc())
        raise
    finally:
        with (R/'osc_status.txt').open('a', encoding='utf-8') as f:
            f.write('daemon done\n')


if __name__ == '__main__':
    if sys.argv[1] == '_play':
        play(sys.argv[2], sys.argv[3], sys.argv[4:])
    else:
        {'prepare': prepare, 'run': run, 'verify': verify}[sys.argv[1]]()
