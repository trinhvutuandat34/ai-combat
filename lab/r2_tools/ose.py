"""CYCLE11: deck recovery racing, frozen before games, one job at a time."""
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
OUT = Path('my_agents/_sweep/finals/ose')
R = Path('lab/results')
C = Path('lab/_chk')
OUTF = str(R/'ose.jsonl')
CAND = 'my_agents/_sweep/finals/combo/osef.yaml'
FROZEN = C/'ose_frozen.json'
os1.LOG = str(R/'ose.log')
SALT = 11430
LAUNCH = datetime(2026, 11, 29, 20, 15)
VAL_START = datetime(2026, 11, 29, 20, 50)
SEARCH_END = datetime(2026, 11, 29, 21, 5)
HARD = datetime(2026, 11, 29, 22, 15)
DEADLINE = SEARCH_END-timedelta(seconds=60)
VAR = [('f01',), ('f02',), ('f03',)]
ROUNDS = [
    ('r1', ('rf9_v', 'fin11_abt', 'fin9_rl'), 24, ('a17','a18','a19','a20'), 16),
    ('val', ('rf7_v', 'fin11_rl', 'fin9_tt'), 32, ('a21','a22','a23','a24'), 16),
]
SIG = ('tag', 'points', 'condition', 'hp_me', 'hp_opp', 'kill', 'time_s', 'wez_me', 'wez_opp', 'ata_me', 'ata_opp')


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def save(p, obj):
    Path(p).write_text(json.dumps(obj, indent=2)+'\n', encoding='utf-8')


def read(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))


def status(s):
    with (R/'ose_status.txt').open('a', encoding='utf-8') as f:
        f.write(datetime.now().isoformat(timespec='seconds')+' '+s+'\n')
    print(s, flush=True)


def record(s):
    status(s)
    with Path('lab/FINALS_PLAN.md').open('a', encoding='utf-8') as f:
        f.write('\n'+s+'\n')


def vpath(v):
    return str(OUT/(v+'.yaml'))


def cfile(rd):
    return str(C/f'ose_{rd}.txt')


def tree(p):
    return yaml.load(Path(p).read_text(encoding='utf-8'), Loader=yaml.CSafeLoader)


def semantic(p):
    t = tree(p)
    t.pop('agent_name', None)
    return json.dumps(t, sort_keys=True)


def ownership(t, src):
    assert len(t['selector']) == len(src['selector']) == 24
    check = copy.deepcopy(t)
    for i in (6,):
        assert t['selector'][i] != src['selector'][i]
        check['selector'][i] = copy.deepcopy(src['selector'][i])
    check['agent_name'] = src['agent_name']
    assert check == src, 'change outside children 0-3,6 / agent_name'


def walk(x):
    if isinstance(x, dict):
        yield x
        for v in x.values():
            yield from walk(v)
    elif isinstance(x, list):
        for v in x:
            yield from walk(v)


def variant(src, vid):
    # CYCLE11 STEP0: osdd02 flips/crashes were ALL perch defence (child 6); b2b rows unchanged -> child 6 only.
    t = copy.deepcopy(src)
    changes = []
    i = 6
    guards = [x['commit'] for x in walk(t['selector'][i]) if isinstance(x.get('commit'), dict) and x['commit'].get('name') == 'deck_guard']
    assert len(guards) == 1
    guard = guards[0]
    def change(obj, key, old, new):
        assert obj[key] == old, (i, vid, key, obj)
        obj[key] = new
        changes.append((i, key, old, new))
    hits = [x for x in walk(guard) if x.get('name') == 'recover_hard_deck']
    assert len(hits) == 1
    change(hits[0], 'aim_above_ft', 4000, {'f01': 3000, 'f02': 2500, 'f03': 3000}[vid])
    if vid in ('f02', 'f03'):
        first = guard['child']['sequence'][0]
        trigger = first['condition'] if 'condition' in first else first['selector'][0]['condition']
        assert trigger['name'] == 'low_altitude'
        change(trigger, 'floor_ft', 1500, 1800)
    t['agent_name'] = 'ose'+vid
    ownership(t, src)
    return t, changes


def build():
    from aircombat.engine.factory import load_policy
    assert sha(BASE) == BASESHA
    OUT.mkdir(exist_ok=True)
    src = tree(BASE)
    manifest = []
    for (vid,) in VAR:
        t, changes = variant(src, vid)
        name = t['agent_name']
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
    prior = [p for p in C.glob('*.txt') if p.name.startswith(('osc', 'osi', 'osb2', 'osd'))]
    prior_opps = {l.split()[0].replace(chr(92), '/') for p in prior
                  for l in p.read_text(encoding='utf-8-sig').splitlines() if l.strip() and not l.lstrip().startswith('#')}
    for _, gp, _, hp, _ in ROUNDS:
        assert not set(opps(gp+hp)) & prior_opps, 'pool already used by excluded study'
    used, rng, taken = used_seeds(), random.Random(SALT), set()
    # Include small seeds and nested cell files as well as os1's historical scan.
    for p in Path('lab').rglob('*.txt'):
        for ln in p.read_text(encoding='utf-8-sig', errors='replace').splitlines():
            fields = ln.split('#')[0].split()
            if len(fields) >= 4 and fields[1].isdigit() and fields[2] in ('blue', 'red'):
                used.add(int(fields[1]))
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
                    rows.append((o, seed(rng, used), 'red', 'perch_offense', g))
        writecells(rd, rows)
    gate = generate('ose_gate', (9, 8, 7), (261129301, 261129302, 261129303))
    final = generate('ose_final', (5, 4, 3), (261129311, 261129312, 261129313))
    selected = {Path(p).resolve() for p in gate+final}
    signatures = {semantic(p) for p in gate+final}
    assert len(signatures) == 36, 'new pools contain semantic duplicates'
    assert not any(semantic(p) in signatures for p in Path('lab/archetypes').rglob('*.yaml') if p.resolve() not in selected)
    rows = []
    for o in gate:
        for mod in range(4):
            s = seed(rng, used, mod)
            rows += [(o, s, side, 'back_to_back', 'G') for side in ('blue', 'red')]
    for o in gate:
        rows.append((o, seed(rng, used), 'red', 'perch_offense', 'G'))
    writecells('broad', rows)
    rows = []
    for o in gate:
        for sc in ('neutral_duel', 'perch_offense', 'butterfly'):
            s = seed(rng, used)
            rows += [(o, s, side, sc, 'G') for side in (('blue',) if sc == 'perch_offense' else ('blue','red'))]
    writecells('identity', rows)
    rng = random.Random(11431)
    rows = []
    for i, o in enumerate(final):
        for sc in ('neutral_duel','butterfly','perch_offense','back_to_back'):
            for j in range(2 if sc == 'perch_offense' else 4):
                s = seed(rng, used, j if sc == 'back_to_back' else None)
                for side in ('blue','red') if sc == 'perch_offense' else (('blue','red')[(i+j)%2],):
                    rows.append((o,s,side,sc,'G'))
    assert len(rows) == 192
    writecells('final', rows)
    files = [cfile(rd) for rd in ('r1', 'val', 'broad', 'identity', 'final')]
    for rd, expected in [('r1',80),('val',96)]:
        cl = read_cells(cfile(rd))
        assert len(cl) == len({c[:4] for c in cl}) == expected
        assert all(c[3] == 'perch_offense' and c[2] == 'red' for c in cl)
    deps = [__file__, 'lab/r2_tools/ose_chain.ps1', BASE, 'lab/r2_tools/os1.py', 'lab/r2_tools/cycle4.py',
            'lab/league.py', 'lab/r2_tools/battery.py', 'lab/r2_tools/cycle3.py', 'lab/r2_tools/freshrows.py',
            *['lab/r2_tools/'+b+'.py' for b in ('mk_realfam', 'mk_bfadv', 'mk_b2bfam')], battery.CELLS, 'metadata.json',
            *[vpath('ose'+v[0]) for v in VAR], *files, *taken, *gate, *final,
            *[o for o, _, _ in battery.read_battery()]]
    save(FROZEN, {'env': os1.league.env_fingerprint(), 'sha256': {str(p): sha(p) for p in deps},
                  'rounds': ROUNDS, 'stages': stages, 'gate_opps': gate, 'final_opps': final,
                  'excluded_cells': [str(p) for p in prior], 'manifest': manifest})
    registration = """## CYCLE11 / OSE registration - 2026-11-29 before games (Claude; Codex unavailable: model not in account catalog)
- STEP0 (osd.jsonl r1): every osdd02 flip and every osdd02 own crash is perch defence (child 6); b2b rows unchanged. H9: softer EMERGENCY recovery (recover_hard_deck +4000) in pd frees pursuit time; crashes need a milder aim or earlier trigger.
- BASE osfinal sha256 5bbb2986; child 6 only (ownership asserted). f01 recover_hard_deck aim 4000->3000; f02 aim 4000->2500 + deck_guard trigger floor 1500->1800; f03 aim 4000->3000 + floor 1500->1800.
- SALT 11430 fresh seeds. All search cells perch defence (we defend, red), 2 seeds/opp. r1 G24 rf9_v/fin11_abt/fin9_rl + H16 a17-a20 (80 cells, 320 games): keep top1 with F>=0.05, dG>=-0.02, dHP>=0, deckL<=base, flips-<=flips+. VAL held-out G32 rf7_v/fin11_rl/fin9_tt + H16 a21-a24 (96 cells): PASS F>0, dG>=-0.02, dHP>=0, deckL<=base, flips-<=flips+ +1. Pools disjoint from OSC/OSI/OSB2/OSD cells (asserted).
- GATE (VAL winner only, combo/osef.yaml agent_name osef): new24 ose_gate_rf/adv/b2b (9/8/7, seeds 261129301-303): b2b 4 cells both sides + pd red; b2b/pd dpts>=0, dHP>=-1, deck<=base; neutral/bf/pa exact identity; battery_v340d >= 117/120 (user-authorized exception).
- FINAL (GATE PASS only): new12 ose_final (5/4/3, seeds 261129311-313), salt 11431, 192 pairs/384 games all scenarios paired vs osfinal; PROMOTE only if points > osfinal, dHP>=0, deck<=base.
- Launch<20:15; VAL start<20:50 else no winner; search end 21:05; all games end 22:15 KST; else osfinal stays. Same daemon/cleanup as OSD."""+BASESHA+""" read-only. Only children0-3 and6; all other children/doctrine identical. deck_stab unchanged.
d01 recover_hard_deck_lo aim1500->800; d02 recover_hard_deck aim4000->2500; d03 deck_guard commit3->1.5; d04 primary trigger floor1500/lookahead5->1200/4; d05 d01+d03. Same edits in all five owned children.
SALT11420 fresh against all previous cell seeds/results. r1/r2 G24 from rf6_v/fin7_rf/fin7_b2b; H16 a25/a26/a27/a28. Disjoint opponents. VAL held-out G32 rf8_v/fin10_rf/fin9_b2b; H16 a13/a14/a15/a16. Full pools excluded against OSC/OSI/OSB2 cell files. Each opponent two seeds; half opponents b2b (all four energy cells evenly, both sides), half perch defence (red).
r1 80cells*6arms=480games: top3 F>0,deck<=base. r2 cumulative160cells,<=320new games: top1 F>=.05,dG>=-.02,dHP>=0,deck<=base,flips-<=flips+. VAL96cells*2arms=192games: complete,F>0,dG>=-.02,dHP>=0,deck<=base,flips-<=flips++1. F=(dG+dH)/2; HP is mean HP margin; opponent-bootstrap CI diagnostic.
VAL winner only -> combo/osef.yaml, agent_name osef; exact winner except name; owned-child assertion. GATE new32 ose_gate_rf/adv/b2b (12/10/10, seeds261129201/202/203), b2b4cells both sides plus pd red =288pairs; separately aggregate b2b and pd must dpts>=0,dHP>=-1,deck<=base. Identity neutral/bf both sides and pa blue for all32 =160pairs; exact gameplay signature. battery_v340d user-authorized exception40games >=117/120 with provenance/completeness.
FINAL only after GATE PASS: new16 semantic-unique ose_final_rf/adv/b2b (6/5/5,seeds261129211/212/213), salt11421,256pairs/512games. Each scenario64pairs, b2b all4 cells, sides balanced; perch32pa+32pd. PROMOTE eligible only points strictly greater,dHP>=0,deck<=base. Report dpts opponent-CI,dHP,W/D/L/X,mean win time. Checkpoint untouched.
Launch<17:00; VAL start<19:00 or no winner; search end19:30; all games end21:30 KST. Stop jobs60s early for cleanup. One job/eight workers, exclusive lock, frozen hashes/environment, complete stages only; taskkill check=False and verify descendants gone. Child budgets scale from measured throughput, capped by absolute deadlines. Detached ose_chain.ps1; status lab/results/ose_status.txt ends exact daemon done. No commits/uploads.
Frozen: lab/_chk/ose_frozen.json; manifest my_agents/_sweep/finals/ose/MANIFEST.json.
"""
    record(registration)
    verify()
    print('registration_line', next(i for i, s in enumerate(Path('lab/FINALS_PLAN.md').read_text(encoding='utf-8').splitlines(), 1) if s.startswith('## CYCLE11 / OSD')))


def verify():
    m = read(FROZEN)
    assert 'AICOMBAT_WEZ_SCHEDULE' not in os.environ
    assert os1.league.env_fingerprint() == m['env']
    assert all(sha(p) == h for p, h in m['sha256'].items()), 'frozen input changed'
    if (C/'ose_selected.json').exists():
        s = read(C/'ose_selected.json')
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
        raise TimeoutError('VAL not started before20:50; no winner')
    if (R/'ose_throughput.json').exists():
        rate = read(R/'ose_throughput.json')['games_per_second']
        counts = {'val': 192, 'broad': 432, 'identity': 240, 'battery': 40, 'final': 384}
        seconds = min(seconds, max(300, counts.get(label, 480)/rate*2.0+120))
    start = time.monotonic()
    with (R/f'ose_{label}_child.log').open('a', encoding='utf-8') as log:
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
    out = OUTF if search else str(R/f'ose_{rd}.jsonl')
    paths = [BASE if n == BN else CAND if n == 'osef' else vpath(n) for n in names]
    elapsed = job([os1.PY, __file__, '_play', cfile(rd), out, *paths], rd)
    cl = read_cells(cfile(rd))
    return complete(out, cl, names), cl, elapsed


def eligible(s, rd):
    if s['miss']:
        return False
    common = s['dG'] >= -.02 and s['dhp'] >= 0
    if rd == 'r1':
        return common and s['F'] >= .05 and s['deck_v'] <= s['deck_b'] and s['dn'] <= s['up']
    return common and s['F'] > 0 and s['deck_v'] <= s['deck_b'] and s['dn'] <= s['up']+1


def search():
    keep = ['ose'+v[0] for v in VAR]
    cumulative = []
    winner = 'none'
    for rd, *_ in ROUNDS:
        if not keep:
            break
        if rd == 'val' and datetime.now() >= VAL_START:
            status('VAL not started by20:50: no winner')
            break
        d, cl, elapsed = run_panel(rd, [BN]+keep)
        if rd == 'r1':
            rate = 320/elapsed
            eta = datetime.now()
            projections = {}
            for stage, games in [('val', 192), ('gate', 712), ('final', 384)]:
                eta += timedelta(seconds=games/rate)
                projections[stage] = eta.isoformat(timespec='seconds')
            save(R/'ose_throughput.json', {'games': 320, 'seconds': elapsed, 'games_per_second': rate, 'projected_stage_end': projections})
            status('r1 measured throughput '+json.dumps(read(R/'ose_throughput.json')))
        cumulative = cl if rd == 'val' else cumulative+cl
        complete(OUTF, cumulative, [BN]+keep)
        scores = {v: stats(d, v, cumulative, BN) for v in keep}
        keep = [v for v in rank(scores) if eligible(scores[v], rd)][:1]
        report = '\n'.join(line(scores[v], 'KEEP' if v in keep else '') for v in rank(scores))
        (R/f'ose_{rd}.txt').write_text(report+'\nsurvivors: '+(' '.join(keep) or 'none')+'\n', encoding='utf-8')
        save(R/f'ose_{rd}_scores.json', scores)
        record('CYCLE11 '+rd+'\n'+report+'\nsurvivors: '+(' '.join(keep) or 'none'))
        if rd == 'val':
            winner = keep[0] if keep else 'none'
    (R/'ose_winner.txt').write_text(winner+'\n', encoding='utf-8')
    return winner


def summary(d, cl):
    s = stats(d, 'osef', cl, BN)
    for name in (BN, 'osef'):
        rows = [d[name, c[:4]] for c in cl]
        counts = Counter(r['tag'] for r in rows)
        wins = [r['time_s'] for r in rows if r['tag'] == 'W']
        s[name] = {'points': sum(r['points'] for r in rows), 'WDLX': {t: counts[t] for t in 'WDLX'},
                   'win_time_s': statistics.mean(wins) if wins else None}
    s['identical'] = sum(all(d[BN, c[:4]][k] == d['osef', c[:4]][k] for k in SIG) for c in cl)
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
    candidate['agent_name'] = 'osef'
    Path(CAND).write_text(yaml.safe_dump(candidate, sort_keys=False), encoding='utf-8')
    from aircombat.engine.factory import load_policy
    load_policy(CAND)
    check = tree(CAND)
    check['agent_name'] = winner
    assert check == src
    save(C/'ose_selected.json', {'winner': winner, 'sha256': sha(CAND)})
    record('CYCLE11 VAL winner '+winner+'; candidate '+CAND+' SHA256 '+sha(CAND))
    d, cl, _ = run_panel('broad', [BN, 'osef'], False)
    cells = {str(i): summary(d, [c for c in cl if c[3] == 'back_to_back' and c[1] % 4 == i]) for i in range(4)}
    cells['pd'] = summary(d, [c for c in cl if c[3] == 'perch_offense'])
    cells['b2b'] = summary(d, [c for c in cl if c[3] == 'back_to_back'])
    checks = {key: s['dpts'] >= 0 and s['dhp'] >= -1 and s['deck_v'] <= s['deck_b'] for key,s in cells.items() if key in ('b2b','pd')}
    result = {'passed': False, 'checks': checks, 'cells': cells}
    if all(checks.values()):
        d, cl, _ = run_panel('identity', [BN, 'osef'], False)
        identity = summary(d, cl)
        result['identity'] = identity
        checks['other_scenarios_identity'] = identity['identical'] == identity['n']
    if all(checks.values()):
        job([os1.PY, 'lab/r2_tools/battery.py', CAND, 'ose_battery', '--workers', '8'], 'battery')
        assert read(R/'ose_battery.prov.json') == battery.stamp(CAND)
        rows = read(R/'ose_battery.json')['rows']
        assert len(rows) == 40 and all(r['condition'] != 'error' for r in rows)
        result['battery'] = sum(r['points'] for r in rows)
        checks['battery'] = result['battery'] >= 117
    result['passed'] = all(checks.values()) and 'battery' in checks
    save(R/'ose_gate_summary.json', result)
    record('CYCLE11 GATE '+json.dumps(result))
    if not result['passed']:
        return
    d, cl, _ = run_panel('final', [BN, 'osef'], False)
    s = summary(d, cl)
    passed = s['osef']['points'] > s[BN]['points'] and s['dhp'] >= 0 and s['deck_v'] <= s['deck_b']
    result = {'passed': passed, 'summary': s, 'file': CAND, 'sha256': sha(CAND)}
    save(R/'ose_final_summary.json', result)
    record('CYCLE11 FINAL '+('PROMOTE eligible' if passed else 'REJECT; retain osfinal')+' '+json.dumps(result))


def run():
    import msvcrt
    lock = (R/'ose.lock').open('a+b')
    lock.seek(0)
    msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
    assert not (R/'ose_started.json').exists(), 'consumed chain: do not duplicate'
    save(R/'ose_started.json', {'pid': os.getpid(), 'time': datetime.now().isoformat()})
    try:
        assert datetime.now() < LAUNCH, 'missed17:00 launch deadline'
        verify()
        status('daemon start PID '+str(os.getpid()))
        winner = search()
        if winner != 'none':
            gate(winner)
        else:
            record('CYCLE11 no winner; retain osfinal')
    except BaseException:
        if not (R/'ose_winner.txt').exists():
            (R/'ose_winner.txt').write_text('none\n', encoding='utf-8')
        record('CYCLE11 stopped; no promotion; retain osfinal\n'+traceback.format_exc())
        raise
    finally:
        with (R/'ose_status.txt').open('a', encoding='utf-8') as f:
            f.write('daemon done\n')


if __name__ == '__main__':
    if sys.argv[1] == '_play':
        play(sys.argv[2], sys.argv[3], sys.argv[4:])
    else:
        {'prepare': prepare, 'run': run, 'verify': verify}[sys.argv[1]]()
