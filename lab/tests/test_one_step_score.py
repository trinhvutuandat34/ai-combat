import copy,io,json,sys,unittest
from contextlib import ExitStack,redirect_stdout
from pathlib import Path
from unittest.mock import patch
sys.path[:0]=[str(Path(__file__).resolve().parents[1]),str(Path(__file__).resolve().parents[1]/'r2_tools')]
import osfinal_eval as e
class FinalScoreTests(unittest.TestCase):
    def evaluate(self,change=None,battery_points=120):
        cells=[('opp',i,side,sc) for i,(side,sc) in enumerate([('blue','neutral_duel'),('blue','perch_offense'),('red','perch_offense'),('blue','butterfly'),('blue','back_to_back')])]
        base=dict(tag='D',points=1,condition='timeout',hp_me=50,hp_opp=50,kill=False,time_s=300,wez_me=0,wez_opp=0,ata_me=0,ata_opp=0)
        rows={(n,c):dict(base) for n in (e.BASE,e.CAND) for c in cells}
        rows[(e.CAND,cells[-1])].update(tag='W',points=3,hp_me=90,kill=True,time_s=100)
        idc=cells[3]; actual={(e.CAND,idc):dict(base)};ref={(e.BASE,idc):dict(base)}
        if change:change(rows,cells,actual,idc)
        batt=[{'points':3,'condition':'timeout'} for _ in range(40)]
        delta=120-battery_points
        for r in batt:
            subtract=min(3,delta);r['points']-=subtract;delta-=subtract
        saved={}
        def read(path,*a,**kw):
            return json.dumps({} if str(path).endswith('.prov.json') else {'rows':batt})
        def write(path,txt,*a,**kw):saved.update(json.loads(txt));return len(txt)
        with ExitStack() as st,redirect_stdout(io.StringIO()):
            st.enter_context(patch.object(e,'verify_frozen'))
            st.enter_context(patch.object(e,'AFFECTED',('back_to_back',)))
            st.enter_context(patch.object(e,'CONFIG',{'owners':{}}))
            st.enter_context(patch.object(e,'references',return_value=ref))
            st.enter_context(patch.object(e.league,'read_cells',side_effect=lambda p:[idc] if p==e.IDENTITY else cells))
            st.enter_context(patch.object(e.league,'read_list',return_value=[(' '.join(map(str,c)),'test') for c in cells]))
            st.enter_context(patch.object(e.os1,'load',side_effect=lambda p:actual if 'identity' in str(p) else rows))
            st.enter_context(patch.object(e.os1,'boot_opp',return_value=(0,0)))
            st.enter_context(patch.object(e.battery_tool,'stamp',return_value={}))
            st.enter_context(patch.object(Path,'read_text',read))
            st.enter_context(patch.object(Path,'write_text',write))
            e.score()
        return saved
    def test_good_merge_passes(self):self.assertTrue(self.evaluate()['passed'])
    def test_tie_keeps_incumbent(self):
        s=self.evaluate(lambda r,c,a,i:r.__setitem__((e.CAND,c[-1]),copy.deepcopy(r[(e.BASE,c[-1])])) )
        self.assertFalse(s['checks']['official_keys_improve']);self.assertFalse(s['passed'])
    def test_missing_identity_fails(self):
        s=self.evaluate(lambda r,c,a,i:a.clear())
        self.assertFalse(s['checks']['integration_identity']);self.assertFalse(s['passed'])
    def test_unchanged_role_mismatch_fails(self):
        s=self.evaluate(lambda r,c,a,i:r[(e.CAND,c[0])].update(time_s=299))
        self.assertFalse(s['checks']['unchanged_roles_identical'])
    def test_extra_deck_loss_fails(self):
        s=self.evaluate(lambda r,c,a,i:r[(e.CAND,c[-1])].update(tag='L',points=0,condition='hard_deck'))
        self.assertFalse(s['checks']['no_extra_changed_role_deck_losses'])
        self.assertFalse(s['checks']['changed_role_points_nonnegative'])
    def test_battery_boundary(self):
        self.assertTrue(self.evaluate(battery_points=117)['passed'])
        self.assertFalse(self.evaluate(battery_points=116)['passed'])
    def test_error_row_rejected(self):
        with self.assertRaises(ValueError):self.evaluate(lambda r,c,a,i:r[(e.CAND,c[0])].update(condition='error'))
if __name__=='__main__':unittest.main()
