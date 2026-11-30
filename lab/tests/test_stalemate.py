import sys,copy,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'r2_tools'))
import stalemate as s

class StalemateTests(unittest.TestCase):
    def test_variants_own_only_registered_children(self):
        t=s.tree('my_agents/_checkpoints/osp7b2.yaml')
        for g in s.OWN:
            for k in range(4 if g.startswith('a') else 1):
                v=s.variant(t,g,k)
                changed={i for i,(a,b) in enumerate(zip(t['selector'],v['selector'])) if a!=b}
                self.assertTrue(changed)
                self.assertLessEqual(changed,set(s.OWN[g]))
                self.assertEqual(v.get('doctrine'),t.get('doctrine'))
    def test_no_contact_is_zero_point_evidence(self):
        c=('op.yaml',12345,'red','neutral_duel','H')
        a=dict(tag='X',points=0,condition='no_contact',hp_me=100,hp_opp=100,kill=False,time_s=300,
               wez_me=0,wez_opp=0,ata_me=45,ata_opp=60)
        b=dict(a,tag='W',points=3,condition='health_zero',hp_opp=0,kill=True,time_s=180)
        m=s.metrics({('smbase',c[:4]):a,('v',c[:4]):b},[c],'v')
        self.assertEqual((m['xbase'],m['xcand'],m['dpts'],m['losses']),(1,0,3,0))
        self.assertTrue(s.good(m))
        m=s.metrics({('smbase',c[:4]):b,('v',c[:4]):a},[c],'v')
        self.assertFalse(s.good(m));self.assertEqual(m['losses'],1)
    def test_role_mapping(self):
        self.assertTrue(s.changed('bp',('op',1,'blue','perch_offense')))
        self.assertFalse(s.changed('bp',('op',1,'red','perch_offense')))
        self.assertFalse(s.changed('an',('op',1,'blue','butterfly')))
    def test_trigger_keeps_original_recovery_fallback(self):
        t=s.tree('my_agents/_checkpoints/osp7b2.yaml');v=s.variant(t,'an',3)
        def undo(x):
            if isinstance(x,dict):
                a=x.get('selector',[])
                if len(a)==2 and 'sequence' in a[0] and a[0]['sequence'][-1].get('action',{}).get('name')=='late_recover':
                    return a[1]
                return {k:undo(y) for k,y in x.items()}
            if isinstance(x,list):return [undo(y) for y in x]
            return x
        self.assertEqual(undo(v),t)

if __name__=='__main__':unittest.main()
