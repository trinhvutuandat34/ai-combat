"""Regression tests for lab/league_scan.py and lab/league.py - synthetic ACMIs and rows, no simulation.

  python -m unittest discover -s lab/tests -v
"""
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import league  # noqa: E402
import league_scan  # noqa: E402


def _rng(t):
    """abeam start at 2,600 ft, opening to 7,000 ft at 8 s, one head-on pass with its range minimum (400 ft) at 17 s."""
    if t < 8:
        return 2600 + 4400 * t / 8
    if t < 17:
        return 7000 - 6600 * (t - 8) / 9
    return 400 + 600 * (t - 17)


def write_acmi(path, result="RED WINS (timeout)", t_end=30.0, calls=("Alpha", "Bravo")):
    """Blue loses 2 HP and red 1 HP per 0.1 s tick while 500 <= range <= 3,000 ft on the inbound leg."""
    hp = {100: 100.0, 200: 100.0}
    lines = ["FileType=text/acmi/tacview", "FileVersion=2.2", "0,ReferenceTime=2026-09-28T12:00:00Z"]
    n = int(round(t_end / 0.1))
    for i in range(n + 1):
        t = i * 0.1
        r = _rng(t)
        lines.append(f"#{t:.2f}")
        for oid, color, cs, ata, node in ((100, "Blue", calls[0], 15.0, "gun_track"),
                                          (200, "Red", calls[1], 12.0, "press")):
            if i == 0:
                lines.append(f"{oid},T=127.0|37.0|4000|0|0|0,Name=F-16,Color={color},CallSign={cs}")
                lines.append(f"{oid},L1=node={node} pursuit=pure burst=1.00")
            else:
                lines.append(f"{oid},T=127.0|37.0|4000|0|0|0")
            if 500 <= r <= 3000 and t < 17:
                hp[oid] -= 2.0 if oid == 100 else 1.0
            for k, v in (("Distance", r), ("ATA", ata), ("HCA", 170.0), ("CAS", 150.0), ("ClosureRate", 600.0),
                         ("Health", hp[oid])):
                lines.append(f"{oid},{k}={v:.2f}")
    lines.append(f"0,Event=Bookmark|{result}")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


class ScanTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "pass.acmi")
        write_acmi(self.path)

    def test_head_on_pass_detected_with_damage_split(self):
        s = league_scan.scan(self.path, me_color="Blue")
        self.assertEqual(len(s["passes"]), 1)
        p = s["passes"][0]
        self.assertEqual(p["kind"], "HO")
        self.assertAlmostEqual(p["t_in"], 13.5, delta=0.15)
        self.assertEqual(p["ata_in"], [15.0, 12.0])
        self.assertGreater(p["dmg"][0], 60)                   # blue lost ~2x what red lost
        self.assertAlmostEqual(p["dmg"][0], 2 * p["dmg"][1], delta=2.1)
        self.assertEqual(s["tag"], "L")
        self.assertEqual(set(s["node_dmg"]), {"gun_track"})

    def test_callsign_selects_the_other_side(self):
        s = league_scan.scan(self.path, me_callsign="Bravo")
        self.assertEqual(s["tag"], "W")
        p = s["passes"][0]
        self.assertEqual(p["ata_in"], [12.0, 15.0])
        self.assertLess(p["dmg"][0], p["dmg"][1])

    def test_selector_errors(self):
        with self.assertRaises(ValueError):
            league_scan.scan(self.path)
        with self.assertRaises(ValueError):
            league_scan.scan(self.path, me_color="Blue", me_callsign="Alpha")
        with self.assertRaises(LookupError):
            league_scan.scan(self.path, me_callsign="Nobody")

    def test_result_classification(self):
        for result, tag in (("BLUE WINS (health_zero)", "W"), ("DRAW (timeout)", "D"),
                            ("NO CONTACT (no_contact)", "X")):
            p = os.path.join(self.dir, "r.acmi")
            write_acmi(p, result=result)
            self.assertEqual(league_scan.scan(p, me_color="Blue")["tag"], tag, result)

    def test_defensive_kill_needs_a_kill(self):
        base = dict(passes=[], node_dmg={}, tag="L", last_hit_my_ata=80.0)
        timeout = dict(base, result=("RED WINS", "timeout"))
        kill = dict(base, result=("RED WINS", "health_zero"))
        nose_on_kill = dict(kill, last_hit_my_ata=20.0)
        self.assertEqual(league_scan.summarize([timeout])["def_kill"], 0)
        self.assertEqual(league_scan.summarize([kill])["def_kill"], 1)
        self.assertEqual(league_scan.summarize([nose_on_kill])["def_kill"], 0)


class LeagueTests(unittest.TestCase):
    def test_plan_alternates_sides_by_seed_index(self):
        hashes = {"c.yaml": "hc", "o.yaml": "ho"}
        p = league.plan(["c.yaml"], ["o.yaml"], [11, 22, 33], hashes)
        self.assertEqual([(j[4], j[5]) for j in p], [(11, "blue"), (22, "red"), (33, "blue")])
        both = league.plan(["c.yaml"], ["o.yaml"], [11, 22], hashes, both=True)
        self.assertEqual(len(both), 4)
        self.assertEqual({j[5] for j in both if j[4] == 22}, {"blue", "red"})

    def test_scenarios_plan_separately_and_split_roles(self):
        hashes = {"c.yaml": "hc", "o.yaml": "ho"}
        p = league.plan(["c.yaml"], ["o.yaml"], [11], hashes, both=True, scenarios=("perch_offense", "perch_defense"))
        self.assertEqual(sorted(league.role(j[6], j[5]) for j in p), ["def", "def", "off", "off"])
        # a row without a scenario field is neutral_duel and does not satisfy a perch job
        old = dict(cand="c.yaml", cand_hash="hc", opponent="o.yaml", opp_hash="ho", seed=11, side="blue")
        self.assertIn(league.key(old), set(league.plan(["c.yaml"], ["o.yaml"], [11], hashes)))
        self.assertNotIn(league.key(old), set(p))
        self.assertIn(league.key(dict(old, scenario="perch_offense")), set(p))
        self.assertEqual(league.role("neutral_duel", "red"), "duel")
        self.assertEqual(league.role("headon", "blue"), "headon")
        self.assertEqual(league.plan(["c.yaml"], ["o.yaml"], [1], hashes, scenarios=("neutral",), only_role="duel"), [])
        fixed = league.plan(["c.yaml"], ["o.yaml"], [1, 2, 3], hashes, scenarios=("perch_defense",), side="blue")
        self.assertEqual({league.role(j[6], j[5]) for j in fixed}, {"def"})
        defs = league.plan(["c.yaml"], ["o.yaml"], [1, 2, 3, 4], hashes, scenarios=("perch_offense", "perch_defense"),
                           only_role="def")
        self.assertEqual(len(defs), 4)
        self.assertEqual({league.role(j[6], j[5]) for j in defs}, {"def"})
        self.assertTrue(set(defs) <= set(league.plan(["c.yaml"], ["o.yaml"], [1, 2, 3, 4], hashes,
                                                     scenarios=("perch_offense", "perch_defense"))))

    def test_fresh_rows_filters_stale_and_legacy(self):
        hashes = {"c.yaml": "hc", "o.yaml": "ho"}
        good = dict(cand="c.yaml", cand_hash="hc", opponent="o.yaml", opp_hash="ho", seed=1, side="blue", env_hash="E")
        rows = [good, dict(good, cand_hash="old"), dict(good, env_hash="OLD"),
                {k: v for k, v in good.items() if k not in ("cand_hash", "opp_hash", "env_hash")}]
        fresh, stale, legacy = league.fresh_rows(rows, hashes, "E")
        self.assertEqual(fresh, [good])
        self.assertEqual((stale, len(legacy)), (2, 1))
        # a fresh row is 'done' for exactly its planned job
        self.assertIn(league.key(good), set(league.plan(["c.yaml"], ["o.yaml"], [1], hashes)))

    def test_truncated_last_record_is_dropped_and_repaired(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "run.jsonl")
        with open(p, "w", encoding="utf-8") as f:
            f.write(json.dumps({"a": 1}) + "\n" + json.dumps({"a": 2}) + "\n" + '{"a": 3, "tru')
        self.assertEqual(league.load_rows(p), [{"a": 1}, {"a": 2}])
        league.load_rows(p, repair=True)
        with open(p, encoding="utf-8") as f:
            self.assertEqual(f.read(), json.dumps({"a": 1}) + "\n" + json.dumps({"a": 2}) + "\n")

    def test_missing_final_newline_is_restored_before_appending(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "run.jsonl")
        with open(p, "w", encoding="utf-8") as f:
            f.write(json.dumps({"a": 1}) + "\n" + json.dumps({"a": 2}))      # valid, but no trailing newline
        self.assertEqual(league.load_rows(p, repair=True), [{"a": 1}, {"a": 2}])
        with open(p, "a", encoding="utf-8") as f:                         # what a run does next
            f.write(json.dumps({"a": 3}) + "\n")
        self.assertEqual(league.load_rows(p), [{"a": 1}, {"a": 2}, {"a": 3}])

    def test_paired_counts_wins_not_draws_as_losses(self):
        base = {("o", 1, "blue"): dict(tag="D", hp_me=0.0, hp_opp=0.0),
                ("o", 2, "red"): dict(tag="W", hp_me=50.0, hp_opp=0.0),
                ("o", 3, "blue"): dict(tag="L", hp_me=0.0, hp_opp=40.0)}
        cand = {("o", 1, "blue"): dict(tag="W", hp_me=30.0, hp_opp=0.0),
                ("o", 2, "red"): dict(tag="D", hp_me=0.0, hp_opp=0.0),
                ("o", 3, "blue"): dict(tag="L", hp_me=0.0, hp_opp=40.0)}
        n, dh, gained, lost = league.paired(cand, base)
        self.assertEqual((n, gained, lost), (3, 1, 1))     # D->W gains a win, W->D loses one, L->L nothing
        self.assertAlmostEqual(dh, (30.0 - 50.0) / 3)

    def test_snapshots_are_immutable_and_hash_named(self):
        d = tempfile.mkdtemp(dir=os.path.join(league.ROOT, "lab", "results"))
        rel = os.path.relpath(os.path.join(d, "tree.yaml"), league.ROOT)
        with open(os.path.join(league.ROOT, rel), "w", encoding="utf-8") as f:
            f.write("agent_name: A\n")
        files = league.Files()
        h, snap = files[rel]
        with open(os.path.join(league.ROOT, rel), "w", encoding="utf-8") as f:
            f.write("agent_name: B\n")                  # edited after planning
        self.assertEqual(files.hash(rel), h)             # the plan keeps the planned content ...
        with open(snap, encoding="utf-8") as f:
            self.assertEqual(f.read(), "agent_name: A\n")  # ... and so does the file workers load
        self.assertTrue(snap.endswith(h + ".yaml"))
        self.assertNotEqual(league.Files().hash(rel), h)  # a fresh look sees the edit (row becomes stale)

    def test_corruption_before_the_last_record_raises(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "run.jsonl")
        with open(p, "w", encoding="utf-8") as f:
            f.write('{"a": 1}\n{"a": bad}\n{"a": 3}\n')
        with self.assertRaises(json.JSONDecodeError):
            league.load_rows(p)

    def test_fingerprint_is_stable_and_missing_files_hash_to_none(self):
        self.assertEqual(league.env_fingerprint(), league.env_fingerprint())
        self.assertIsNone(league.HashView(league.Files())["lab/archetypes/definitely_missing.yaml"])

    def test_live_game_keys(self):
        """rulebook 8 live game: wins -> faster won game (timeout win = 300 s) -> summed HP diff."""
        g = lambda tag, t, me, opp, cond="health_zero": dict(tag=tag, time_s=t, hp_me=me, hp_opp=opp, condition=cond)
        self.assertEqual(league.live_game(g("W", 20, 100, 0), g("L", 90, 0, 100))[0], 1)     # faster kill
        self.assertEqual(league.live_game(g("W", 90, 100, 0), g("L", 20, 0, 100))[0], -1)    # slower kill
        self.assertEqual(league.live_game(g("W", 299, 60, 10, "timeout"), g("L", 250, 0, 100))[0], -1)  # timeout = 300 s
        self.assertEqual(league.live_game(g("W", 20, 100, 0), g("X", 300, 100, 100, "no_contact"))[:3], (1, 1, 0))
        self.assertEqual(league.live_game(g("X", 300, 100, 100, "no_contact"), g("X", 300, 100, 100, "no_contact"))[0], 0)
        self.assertEqual(league.live_game(g("L", 300, 40, 50, "timeout"), g("X", 300, 100, 100, "no_contact"))[0], -1)


if __name__ == "__main__":
    unittest.main()
