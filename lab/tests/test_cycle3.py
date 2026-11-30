import sys,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'r2_tools'))
import cycle3 as s
class Cycle3Tests(unittest.TestCase):
    def test_terminal_line_is_exact(self):
        self.assertFalse(s.predecessor_done('2026-11-29T00:00:00 waiting for osfinal daemon done'))
        self.assertFalse(s.predecessor_done('2026-11-29T00:00:00 daemon done\n2026-11-29T00:01:00 run start'))
        self.assertFalse(s.predecessor_done('2026-11-29T00:00:00 ERROR failed'))
        self.assertTrue(s.predecessor_done('2026-11-29T00:00:00 daemon done\n'))
    def test_live_pid_blocks_even_done_status(self):
        with patch.object(s,'pid_alive',return_value=True):self.assertFalse(s.ready())
    def test_ownership(self):
        t=s.tree('my_agents/_checkpoints/osfinal.yaml')
        with patch.object(s,'previous_owners',return_value=set()):
            for g in s.OWN:
                for k in range(2 if g=='pd' else 1):
                    v=s.variant(t,g,k)
                    diff={i for i,(a,b) in enumerate(zip(t['selector'],v['selector'])) if a!=b}
                    self.assertTrue(diff);self.assertLessEqual(diff,set(s.OWN[g]))
                    self.assertEqual(t.get('doctrine'),v.get('doctrine'))
        with patch.object(s,'previous_owners',return_value={5}):
            with self.assertRaises(AssertionError):s.variant(t,'nu',0)
    def test_perch_owner_sides(self):
        self.assertTrue(s.changed('pd',('x',1,'red','perch_offense')))
        self.assertFalse(s.changed('pa',('x',1,'red','perch_offense')))
        self.assertTrue(s.changed('pa',('x',1,'red','headon')))
    def test_no_game_before_barrier(self):
        with patch.object(s,'ready',return_value=False),patch.object(s.subprocess,'Popen') as launch:
            with self.assertRaises(AssertionError):s.job(['unused'],'test')
            launch.assert_not_called()
if __name__=='__main__':unittest.main()
