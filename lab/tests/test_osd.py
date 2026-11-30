"""No-game checks for CYCLE7 promotion boundaries and child-exit timeout race."""
import sys
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, Mock
from datetime import datetime, timedelta

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'r2_tools'))
import osd


class OsdChecks(unittest.TestCase):
    def test_selection_boundaries(self):
        s = dict(miss=0, F=.05, deck_v=1, deck_b=1, dG=-.02, dhp=0, dn=1, up=1)
        for rd in ('r1', 'r2', 'val'):
            self.assertTrue(osd.eligible(s, rd))
            self.assertFalse(osd.eligible(dict(s, miss=1), rd))
        self.assertFalse(osd.eligible(dict(s, F=.04999), 'r2'))
        self.assertFalse(osd.eligible(dict(s, dhp=-.00001), 'val'))
        self.assertFalse(osd.eligible(dict(s, dG=-.020001), 'val'))
        self.assertFalse(osd.eligible(dict(s, deck_v=2), 'r2'))
        self.assertFalse(osd.eligible(dict(s, deck_v=2), 'val'))
        self.assertTrue(osd.eligible(dict(s, dn=2), 'val'))
        self.assertFalse(osd.eligible(dict(s, dn=3), 'val'))
        self.assertFalse(osd.eligible(dict(s, F=0), 'r1'))

    def test_ownership_rejects_other_children_and_doctrine(self):
        import copy
        base = osd.tree(osd.BASE)
        for vid, *_ in osd.VAR:
            t = osd.tree(osd.vpath('osd'+vid))
            osd.ownership(t, base)
            changed = copy.deepcopy(t)
            changed['selector'][4] = {}
            with self.assertRaises(AssertionError):
                osd.ownership(changed, base)
            changed = copy.deepcopy(t)
            changed['doctrine'] = {'bad': True}
            with self.assertRaises(AssertionError):
                osd.ownership(changed, base)

    def test_timeout_taskkill_already_exited_is_benign(self):
        p = Mock(pid=123, returncode=None)
        p.poll.return_value = None
        with tempfile.TemporaryDirectory() as tmp, patch.object(osd, 'R', Path(tmp)), \
                patch.object(osd, 'idle'), patch.object(osd, 'verify'), patch.object(osd, 'status'), \
                patch.object(osd, 'DEADLINE', datetime.now()+timedelta(seconds=1)), \
                patch.object(osd.subprocess, 'Popen', return_value=p), \
                patch.object(osd.subprocess, 'run', return_value=Mock(returncode=128)) as kill, \
                patch.object(osd.cycle4, 'processes', side_effect=[{123: (1, 'python.exe')}, {123: (1, 'python.exe')}, {}, {}]), \
                patch.object(osd.time, 'monotonic', side_effect=[0, 100, 101]):
            with self.assertRaisesRegex(TimeoutError, 'incomplete at deadline'):
                osd.job(['unused'], 'test')
            self.assertFalse(kill.call_args.kwargs['check'])

    def test_cell_zero_rejection_draw_and_exclusion(self):
        import random
        used = {4, 8, 12}
        old = used.copy()
        rng = random.Random(11400)
        samples = [osd.seed(rng, used, 0) for _ in range(100)]
        self.assertEqual(len(set(samples)), 100)
        self.assertTrue(all(s % 4 == 0 and s not in old for s in samples))


if __name__ == '__main__':
    unittest.main()
