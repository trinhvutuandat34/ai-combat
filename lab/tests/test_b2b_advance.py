"""Ensure the long-running continuation never promotes partial or failed evidence."""
import hashlib
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "r2_tools"))
import b2b_advance as advance


class AdvanceTest(unittest.TestCase):
    def test_incomplete_development_never_runs_validation(self):
        with patch.object(advance, "freeze_inputs"), patch.object(advance.freshrows, "load", return_value=([], 0, 0)), \
             patch.object(advance.obj, "evaluate", return_value={"paired": {"complete": False}}), \
             patch.object(advance, "write_state") as state, patch.object(advance, "run") as run:
            self.assertEqual(advance.main(), 1)
            run.assert_not_called()
            self.assertEqual(state.call_args.kwargs["status"], "stage2_incomplete")

    def test_input_or_engine_drift_stops_campaign(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "agent.yaml"
            p.write_bytes(b"original")
            frozen = ("engine", {str(p): hashlib.sha256(p.read_bytes()).hexdigest()})
            with patch.object(advance, "FROZEN", frozen), patch.object(advance.league, "env_fingerprint", return_value="engine"):
                advance.guard()
                p.write_bytes(b"changed")
                with self.assertRaisesRegex(RuntimeError, "input changed"):
                    advance.guard()
            with patch.object(advance, "FROZEN", frozen), patch.object(advance.league, "env_fingerprint", return_value="other"):
                with self.assertRaisesRegex(RuntimeError, "environment changed"):
                    advance.guard()

    def test_validation_failure_does_not_touch_gate_or_export(self):
        previous = Path.cwd()
        try:
            with tempfile.TemporaryDirectory() as d:
                root = Path(d)
                source = "my_agents/_sweep/r4/bb_tim3k.yaml"
                (root / source).parent.mkdir(parents=True)
                (root / advance.obj.BASE).write_text("selector:\n- action: {pursuit: pure}\n", encoding="utf-8")
                (root / source).write_text("selector:\n- action: {pursuit: lag}\n- action: {pursuit: pure}\n", encoding="utf-8")
                report = dict(candidate=source, paired={"complete": True})
                with patch.object(advance, "ROOT", root), patch.object(advance, "FROZEN", ("env", {})), \
                     patch.object(advance, "freeze_inputs"), patch.object(advance.freshrows, "load", return_value=([], 0, 0)), \
                     patch.object(advance.obj, "evaluate", return_value=report), \
                     patch.object(advance.obj, "rank", return_value=[report]), \
                     patch.object(advance, "write_state"), patch.object(advance, "run"), \
                     patch.object(advance, "smoke"), patch.object(advance, "heldout", return_value=False) as heldout:
                    self.assertEqual(advance.main(), 1)
                    self.assertEqual(heldout.call_count, 1)
                    self.assertEqual(heldout.call_args.args[0], "val")
                    self.assertFalse((root / "my_agents/SUBMIT_apex_v24.yaml").exists())
                os.chdir(previous)
        finally:
            os.chdir(previous)


if __name__ == "__main__":
    unittest.main()
