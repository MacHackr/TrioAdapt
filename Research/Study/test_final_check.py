from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from final_check import SEALS, audit, learning_reports, paired_reports, snapshot, temporary_reports, validate_copy


class FinalArchiveTests(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name)
        self.data, self.sensor, self.plasma = [base/x for x in ("outputs", "signals", "states")]
        for d in (self.data, self.sensor, self.plasma):
            d.mkdir()
            (d/"valid.json").write_bytes(b"data")
        for name in SEALS:
            (self.data/name).write_bytes(b"index")

    def read(self):
        return snapshot(self.data, (self.sensor, self.plasma))

    def test_require_both_indexes_and_protect_both_kinds_of_data(self):
        before = self.read()
        self.assertEqual(len(before), 5)
        for folder in (self.sensor, self.plasma):
            p = folder/"valid.json"
            p.write_bytes(b"replacement")
            self.assertNotEqual(before, self.read())
            p.write_bytes(b"data")
        (self.data/"notes.md").write_bytes(b"annotation")
        self.assertEqual(before, self.read())
        for name in SEALS:
            p = self.data/name
            p.rename(self.data/"extra.json")
            self.assertRaises(ValueError, self.read)
            (self.data/"extra.json").rename(p)

    def test_reject_partial_alias_and_missing_assets(self):
        p = self.plasma/"data.partial.csv"
        p.touch()
        self.assertRaises(ValueError, self.read)
        p.rename(self.plasma/"data.csv")
        (self.sensor/"mirror").symlink_to(self.plasma/"data.csv")
        self.assertRaises(ValueError, self.read)
        self.assertRaises(ValueError, snapshot, self.data, [self.data/"missing"])

    def test_old_writers_require_both_files_and_equal_bytes(self):
        self.assertRaises(ValueError, validate_copy, self.sensor, self.plasma, ("valid",))
        for d in (self.sensor, self.plasma):
            (d/"valid.csv").write_bytes(b"content")
        validate_copy(self.sensor, self.plasma, ("valid",))
        (self.sensor/"valid.csv").write_bytes(b"changed")
        self.assertRaises(ValueError, validate_copy, self.sensor, self.plasma, ("valid",))
        (self.sensor/"extra.csv").touch()
        self.assertRaises(ValueError, validate_copy, self.sensor, self.plasma, ("valid",))

    def test_reports_use_private_destinations_and_never_request_publication(self):
        with patch("final_check.check") as launch, patch("final_check.validate_copy") as compare:
            temporary_reports()
            self.assertEqual(launch.call_count, 10)
            self.assertEqual(compare.call_count, 6)
            self.assertTrue(all(x.args[-2] == "--output" and not x.args[-1].exists() for x in launch.call_args_list))
            paired_reports()
            learning_reports()
            commands = [c.args for c in launch.call_args_list]
            self.assertFalse(any(flag in cmd for flag in ("--write", "--raw", "--seal") for cmd in commands))
            self.assertIn(("actuation_verify", "primary", "--stage", "dynamic"), commands)
            self.assertIn(("review_checks", "all"), commands)
            self.assertIn(("review_sensitivity", "all"), commands)
            self.assertIn(("learning_report", "all"), commands)
            self.assertIn(("stable_report", "all"), commands)
            self.assertIn(("rule_report",), commands)
            self.assertIn(("assignment_report", "all"), commands)
            self.assertIn(("assignment_bounds", "all"), commands)
            for flags in ((), ("--trio",)):
                self.assertIn(("regime_contrasts", "primary", "transfer", "validation", "coordination",
                               "stress", "settings", "model", *flags), commands)
            self.assertIn(("band_analysis", "stress", "--trio"), commands)
            self.assertNotIn(("pool_analysis", "stress", "--trio"), commands)
            self.assertNotIn(("band_analysis", "freshS", "--trio"), commands)
            self.assertIn(("pool_runner", "pilot", "--verify"), commands)

    def test_quick_still_requires_seals_and_validates_model_states(self):
        with patch("final_check.snapshot", side_effect=[{}, {}]), patch("final_check.check") as launch, \
                redirect_stdout(StringIO()):
            audit("quick")
            self.assertEqual([x.args for x in launch.call_args_list],
                             [("verify_results", "--strict"), ("exposure", "all"), ("app_plasma", "all"),
                              ("clock_report", "all"), ("../Support/phone_replay", "check")])

    def test_replay_results_are_in_the_immutable_snapshot(self):
        from final_check import ASSETS
        self.assertIn("ReplayHarness/records", [p.parent.name+"/"+p.name for p in ASSETS])
        proof = self.sensor.parent / "records"
        proof.mkdir()
        payload = proof / "primary.json.gz"
        payload.write_bytes(b"first")
        observed = snapshot(self.data, (self.sensor, self.plasma, proof))
        payload.write_bytes(b"other")
        self.assertNotEqual(observed, snapshot(self.data, (self.sensor, self.plasma, proof)))

    def test_concurrent_change_fails_at_end(self):
        with patch("final_check.snapshot", side_effect=[{}, {self.data: b"another"}]), \
                patch("final_check.check") as launch:
            self.assertRaises(ValueError, audit, "standard")
            self.assertIn("--reports", launch.call_args_list[0].args)

    def test_all_recreates_original_fields_and_standard_checks_csv_hashes(self):
        for section in ("standard", "all"):
            with patch("final_check.snapshot", return_value={}), patch("final_check.check") as launch, \
                    patch("final_check.temporary_reports"), redirect_stdout(StringIO()):
                audit(section)
                expected = ("original_archive", "check", "all") + (("--rescore",) if section == "all" else ())
                self.assertEqual(launch.call_args_list[1].args, expected)
                self.assertEqual([x.args for x in launch.call_args_list].count(("original_projections", "all")),
                                 int(section == "all"))
