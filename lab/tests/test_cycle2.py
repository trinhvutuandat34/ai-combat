import sys,unittest,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'r2_tools'))
import cycle2 as s
class CycleTests(unittest.TestCase):
    def test_ownership_and_original_fallback(self):
        t=s.base()
        for g in s.OWN:
            for k in range(2):
                v=s.variant(t,g,k)
                self.assertEqual({i for i,(a,b) in enumerate(zip(t['selector'],v['selector'])) if a!=b},set(s.OWN[g]))
                self.assertEqual(t.get('doctrine'),v.get('doctrine'))
                old=t['selector'][s.OWN[g][0]]['sequence'][1]['selector']
                new=v['selector'][s.OWN[g][0]]['sequence'][1]['selector']
                if g=='bf':
                    j=next(i for i,(_,_,n) in enumerate(s.os1.items(old)) if n=='gun_track')
                    self.assertEqual(new[j]['selector'][1],old[j])
                else:
                    for j in (0,1):
                        self.assertEqual(new[j]['sequence'][-1] if k==0 else new[j]['selector'][1],old[j])
    def test_disjoint_merge(self):
        t=s.base();v=copy.deepcopy(t)
        for g in s.OWN:
            arm=s.variant(t,g,0)
            for i in s.OWN[g]:v['selector'][i]=arm['selector'][i]
        self.assertEqual({i for i,(a,b) in enumerate(zip(t['selector'],v['selector'])) if a!=b},{4,5})
    def test_final_file_name(self):
        self.assertEqual(s.path('cycle2final').replace('\\','/'),'my_agents/_sweep/finals/combo/cycle2final.yaml')
    def test_zero_point_x(self):
        c=('op',1,'blue','neutral_duel','H')
        a=dict(tag='X',condition='no_contact',points=0,hp_me=100,hp_opp=100,kill=False,time_s=300,wez_me=0,wez_opp=0,ata_me=45,ata_opp=45)
        b=dict(a,tag='L',condition='health_zero',hp_me=0)
        q=s.metrics({('c2base',c[:4]):a,('v',c[:4]):b},[c],'v')
        self.assertFalse(s.good(q));self.assertEqual(q['dpts'],0);self.assertEqual(q['dhp'],-100)
if __name__=='__main__':unittest.main()
