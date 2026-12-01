"""Regression checks for disjoint merges, final cells and one-shot decision evidence."""
import copy,itertools,json,os,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
sys.path[:0]=[str(Path(__file__).resolve().parents[1]),str(Path(__file__).resolve().parents[1]/'r2_tools')]
import yaml
import osfinal_merge as merge
import osfinal_eval as final
ROOT=Path.cwd()
class OneStepTests(unittest.TestCase):
    def test_all_seven_nonempty_merge_combinations(self):
        candidates={'osp2':'osp2p04','osb2':'osb2w01','osn':'osnn01'}
        paths=[f'my_agents/_checkpoints/{x}.yaml' for x in ('osp7b2','ospp07','osbv02','blo_15')]
        paths += [f'my_agents/_sweep/finals/{s}/{n}.yaml' for s,n in candidates.items()]
        sources={p:(ROOT/p).read_text(encoding='utf-8') for p in paths}
        for n in range(1,4):
            for selected in itertools.combinations(candidates,n):
                with self.subTest(selected=selected),tempfile.TemporaryDirectory() as td:
                    try:
                        os.chdir(td)
                        Path('lab/_chk').mkdir(parents=True)
                        for p,s in sources.items():
                            Path(p).parent.mkdir(parents=True,exist_ok=True);Path(p).write_text(s,encoding='utf-8')
                        out,_=merge.build({s:{'winner':candidates[s],'passed':True} for s in selected})
                        config=json.loads(Path('lab/_chk/osfinal_owners.json').read_text())
                        arms={'osp7b2':Path('my_agents/_checkpoints/osp7b2.yaml'),'osfinal':Path(out),**{k:Path(v['path']) for k,v in config['owners'].items()}}
                        with patch.object(final,'CONFIG',config),patch.object(final,'ARMS',arms):
                            final.verify_trees()
                            # Corruption outside claimed children must fail even if YAML loads.
                            tree=yaml.safe_load(Path(out).read_text());tree['selector'][4]={'action':{'name':'corrupt'}}
                            Path(out).write_text(yaml.safe_dump(tree))
                            with self.assertRaises(AssertionError):final.verify_trees()
                    finally:os.chdir(ROOT)
    def test_no_winners_produce_no_candidate(self):
        with tempfile.TemporaryDirectory() as td:
            try:
                os.chdir(td);p=Path('my_agents/_checkpoints/osp7b2.yaml');p.parent.mkdir(parents=True)
                p.write_bytes((ROOT/p).read_bytes())
                self.assertIsNone(merge.build({'osp2':{'winner':'none','passed':False}}))
                self.assertFalse(Path('my_agents/_sweep/finals/combo/osfinal.yaml').exists())
            finally:os.chdir(ROOT)
    def test_final_layout_and_salt(self):
        opponents=[(f'lab/archetypes/test{i}.yaml','test') for i in range(16)]
        forbidden={100_000,1234567,11371}
        cells=list(final.final_cells(opponents,set(forbidden)))
        self.assertEqual(len(cells),256)
        self.assertEqual(len({c for c,_ in cells}),256)
        self.assertFalse({c[1] for c,_ in cells}&forbidden)
        self.assertEqual(cells,list(final.final_cells(opponents,set(forbidden))))
        self.assertEqual(final.SALT,11371)
        for o,_ in opponents:
            for sc in final.SCENARIOS:
                cc=[c for c,_ in cells if c[0]==o and c[3]==sc]
                self.assertEqual(len(cc),4)
                self.assertEqual(sorted(c[2] for c in cc),['blue','blue','red','red'])
                if sc=='back_to_back':self.assertEqual(sorted(c[1]%4 for c in cc),list(range(4)))
                if sc=='perch_offense':self.assertEqual(len({c[1] for c in cc}),2)
    def test_owner_mapping(self):
        config={'owners':{'p':{'region':'perch attack'},'b':{'region':'back_to_back'},'n':{'region':'neutral_duel'}}}
        with patch.object(final,'CONFIG',config):
            self.assertEqual(final.owner(('x',1,'blue','perch_offense')),'p')
            self.assertEqual(final.owner(('x',1,'red','perch_offense')),'osp7b2')
            self.assertEqual(final.owner(('x',1,'red','neutral_duel')),'n')
            self.assertEqual(final.owner(('x',1,'blue','back_to_back')),'b')
            self.assertEqual(final.owner(('x',1,'blue','butterfly')),'osp7b2')
if __name__=='__main__':unittest.main()
