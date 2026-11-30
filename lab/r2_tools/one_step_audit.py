from pathlib import Path
import ast,glob,hashlib,json,random,re,sys
sys.path[:0]=['lab','lab/r2_tools']
import os1,osp2,one_step_verify
one_step_verify.checkpoints()
assert osp2.BASE=='my_agents/_checkpoints/ospp07.yaml' and osp2.BN=='ospp07' and osp2.SALT==11370
# Compare all selection predicates and rank function identity to the original OSP.
def predicates(file):
    tree=ast.parse(Path(file).read_text(encoding='utf-8-sig'))
    fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='run')
    return [ast.dump(test,include_attributes=False) for n in ast.walk(fn) if isinstance(n,ast.comprehension) for test in n.ifs]
assert predicates('lab/r2_tools/osp.py')==predicates('lab/r2_tools/osp2.py')
assert osp2.stats is os1.stats and osp2.rank is os1.rank
current=[]
for rd,count in [('r1',120),('r2',40),('valL',72),('valB',180),('id',45)]:
    cc=os1.league.read_cells(osp2.cf(rd));assert len(cc)==count
    assert all(c[0].replace(chr(92),'/').startswith('lab/archetypes/') for c in cc)
    current += [c[1] for c in cc]
assert len(current)==len(set(current))
used=set()
for p in glob.glob('lab/_chk/*.txt')+glob.glob('lab/seeds/*.txt'):
    if Path(p).name.startswith('osp2_'): continue
    for ln in Path(p).read_text(encoding='utf-8',errors='replace').splitlines():
        used.update(int(x) for x in re.findall(r'\b\d{5,10}\b',ln.split('#')[0]))
assert not set(current)&used,'OSP2 overlaps earlier cell file seeds'
for p in glob.glob('lab/results/**/*.jsonl',recursive=True):
    if Path(p).name.startswith('osp2'):continue
    for ln in open(p,encoding='utf-8',errors='replace'):
        match=re.search(r'"seed": (\d+)',ln)
        if match:used.add(int(match.group(1)))
assert not set(current)&used,'OSP2 overlaps historical result seeds'
rng=random.Random(11370); recreated=[]
while len(recreated)<len(current):
    seed=rng.randrange(1,2**32)
    if seed not in used:
        used.add(seed);recreated.append(seed)
assert recreated==current,'salt draw mismatch'
files=[Path('lab/r2_tools/osp2.py'),Path(osp2.BASE),*[Path(osp2.vpath(v)) for v,_,_ in osp2.VAR],*[Path(osp2.cf(rd)) for rd in ('r1','r2','valL','valB','id')]]
Path('lab/_chk/osp2_execution_frozen.json').write_text(json.dumps({p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2)+'\n')
print('AUDIT PASS: OSP2 base, shared scorer/rank, exact selection predicates, 457 unique fresh seeds, salt replay, archetype paths and unchanged checkpoints')
