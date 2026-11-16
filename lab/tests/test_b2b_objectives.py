"""Checks for promotion errors: incomplete sets, threshold boundaries and biased timing."""
import copy
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "r2_tools"))
import b2b_objectives as obj


class ObjectivesTest(unittest.TestCase):
    def report(self):
        want = {("o", s, "blue") for s in range(8)}
        base = {k: dict(tag="W", points=3, hp_me=70, hp_opp=0, time_s=100,
                        condition="health_zero") for k in want}
        cand = {k: dict(r, hp_me=80, time_s=80) for k, r in base.items()}
        # One L -> W in every cell supplies positive development deltas and nonzero bootstrap lower bound.
        for k in base:
            if k[1] < 4:
                base[k].update(tag="L", points=0, hp_me=0, hp_opp=100)
        return dict(paired=obj.compare(cand, base, want, boot=100),
                    candidate_summary=obj.summary(cand), base_summary=obj.summary(base))

    def test_complete_positive_improvement_passes(self):
        self.assertEqual(obj.verdict(self.report(), heldout=True, release=True), [])

    def test_incomplete_fails_even_with_perfect_observed_win_rate(self):
        r = self.report()
        r["paired"]["complete"] = False
        self.assertIn("incomplete", obj.verdict(r, heldout=True)[0])

    def test_exactly_ninety_percent_is_not_over_ninety(self):
        r = self.report()
        r["candidate_summary"]["win_rate"] = .90
        self.assertTrue(any("90%" in s for s in obj.verdict(r, heldout=True)))

    def test_hp_and_time_tradeoffs_fail(self):
        for field, value in (("delta_own_hp", 0), ("delta_mutual_win_time", 0),
                             ("delta_mutual_win_time", None)):
            r = self.report()
            r["paired"][field] = value
            self.assertTrue(obj.verdict(r, heldout=True), field)

    def test_single_cell_regression_fails(self):
        r = self.report()
        r["paired"]["cells"][2]["pass_guard"] = False
        self.assertIn("energy-cell one-SE guard", obj.verdict(r))

    def test_timing_compares_mutual_wins_only(self):
        keys = {("o", 0, "blue"), ("o", 1, "red")}
        a = {k: dict(tag="W", points=3, hp_me=80, time_s=90) for k in keys}
        b = copy.deepcopy(a)
        b[("o", 1, "red")].update(tag="L", points=0, time_s=10)
        b[("o", 0, "blue")]["time_s"] = 100
        p = obj.compare(a, b, keys, boot=20)
        self.assertEqual(p["mutual_wins"], 1)
        self.assertEqual(p["delta_mutual_win_time"], -10)

    def test_seed_index_determines_side_not_seed_parity(self):
        with tempfile.TemporaryDirectory() as d:
            opp, seed = Path(d) / "opps", Path(d) / "seeds"
            opp.write_text("o.yaml # G\n")
            seed.write_text("4\n8\n")
            self.assertEqual(obj.expected(opp, seed), {("o.yaml", 4, "blue"), ("o.yaml", 8, "red")})

    def test_tracker_headon_requires_positive_confidence_bound(self):
        r = self.report()
        r["paired"]["points_ci90"] = [-.1, .4]
        self.assertEqual(obj.verdict(r, heldout=True, tracker=True), [])
        self.assertTrue(obj.verdict(r, heldout=True, tracker=True, headon=True))

    def test_tracker_is_not_exempt_from_ninety_percent_target(self):
        r = self.report()
        r["candidate_summary"]["win_rate"] = .89
        self.assertTrue(obj.verdict(r, heldout=True, tracker=True))

    def test_release_does_not_allow_kill_or_contact_regression(self):
        r = self.report()
        r["candidate_summary"].update(kills=0, no_contact=1)
        self.assertEqual(len(obj.verdict(r, release=True)), 2)


if __name__ == "__main__":
    unittest.main()
