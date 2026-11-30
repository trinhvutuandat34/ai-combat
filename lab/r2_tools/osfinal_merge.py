"""Create a disjoint-owner merge from verified gate decisions; never edit checkpoints."""
from pathlib import Path
import copy,hashlib,json,yaml
import os1
from aircombat.engine.factory import load_policy

def build(decisions):
    basepath=Path('my_agents/_checkpoints/osp7b2.yaml')
    base=yaml.safe_load(basepath.read_text(encoding='utf-8'))
    merged=copy.deepcopy(base)
    config={'owners':{},'affected':[],'references':['lab/results/osp7b2_final.jsonl']}
    layouts={'osp2':(list(range(7,24)),'perch attack','ospp07'),
             'osb2':(list(range(4)),'back_to_back','osbv02'),
             'osn':([5],'neutral_duel','blo_15')}
    claimed=set()
    for step,d in decisions.items():
        if not d['passed']: continue
        name=d['winner']; indices,region,bn=layouts[step]
        path=Path(f'my_agents/_sweep/finals/{step}/{name}.yaml')
        tree=yaml.safe_load(path.read_text(encoding='utf-8'))
        origin=yaml.safe_load(Path(f'my_agents/_checkpoints/{bn}.yaml').read_text(encoding='utf-8'))
        assert tree['agent_name']==name
        assert len(tree['selector'])==len(origin['selector'])==len(base['selector'])
        changed=[i for i,(a,b) in enumerate(zip(origin['selector'],tree['selector'])) if a!=b]
        assert changed and set(changed)<=set(indices)
        a=copy.deepcopy(tree);a['agent_name']=origin['agent_name'];a['selector']=origin['selector']
        assert a==origin
        assert not claimed.intersection(indices), 'overlapping subtree ownership'
        claimed.update(indices)
        for i in indices: merged['selector'][i]=copy.deepcopy(tree['selector'][i])
        config['owners'][name]={'path':path.as_posix(),'children':indices,'region':region,'base':f'my_agents/_checkpoints/{bn}.yaml'}
        config['affected'].append(region)
        config['references'].append(f'lab/results/{step}.jsonl')
    if not config['owners']: return None
    assert all(merged['selector'][i]==base['selector'][i] for i in range(len(base['selector'])) if i not in claimed)
    merged['agent_name']='osfinal'
    out=Path('my_agents/_sweep/finals/combo/osfinal.yaml')
    out.parent.mkdir(parents=True,exist_ok=True)
    body='# osfinal: osp7b2 plus independently gated disjoint subtree owners\n'+yaml.safe_dump(merged,sort_keys=False)
    if out.exists(): assert out.read_text(encoding='utf-8')==body
    else: out.write_text(body,encoding='utf-8')
    load_policy(out.as_posix())
    Path('lab/_chk/osfinal_owners.json').write_text(json.dumps(config,indent=2)+'\n',encoding='utf-8')
    return out.as_posix(),hashlib.sha256(out.read_bytes()).hexdigest()

if __name__=='__main__':
    print(build(json.loads(Path('lab/results/one_step_decisions.json').read_text(encoding='utf-8'))))
