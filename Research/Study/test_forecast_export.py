from dataclasses import asdict, replace
import hashlib
import json
from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import patch

from campaign import cases
from forecast_export import PRIOR, check_run, layout, match
from app_data import audit_record, block
from metrics import Case


class ArchiveTests(TestCase):
    def test_round_trip_manifest_rejects_missing_or_failed_work(self):
        plan = "cadence"
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            (folder / "trio-study").write_bytes(b"fixture")
            sha = hashlib.sha256(b"fixture").hexdigest()
            base = {"plan": plan, "tz": "Europe/Berlin", "cases": [asdict(c) for c in cases(plan, PRIOR)],
                    "binary_sha256": sha}
            path = folder / "cadence-adapt-ablation.json"
            path.write_text(json.dumps(base))
            self.assertRaises(ValueError, check_run, folder, plan, PRIOR)
            with patch("forecast_export.FORECAST_BINARY", sha):
                self.assertRaises(FileNotFoundError, check_run, folder, plan, PRIOR)
                error = folder / "cadence-adapt-ablation-failures.json"
                error.write_text('[{"error":"missing"}]')
                self.assertRaisesRegex(ValueError, "failed simulation", check_run, folder, plan, PRIOR)
                error.write_text('[]')
                for change in ({"plan": "validation"}, {"tz": "UTC"}, {"cases": base["cases"][1:]}):
                    path.write_text(json.dumps({**base, **change}))
                    self.assertRaises(ValueError, check_run, folder, plan, PRIOR)

    def test_pairing_includes_both_schedules_and_all_arms(self):
        plan = "cadence"
        rows = {c: {"stimuli": str(c.subject), "coverage": 100} for c in cases(plan, (*PRIOR, "combined"))}
        daily = {replace(c, policy="standard"): v.copy() for c, v in rows.items()}
        match(plan, rows, daily)
        last = next(reversed(rows))
        for field in ("stimuli", "coverage"):
            with self.subTest(field=field):
                changed = {**rows[last], field: "differs"}
                self.assertRaisesRegex(ValueError, "Unpaired", match, plan, {**rows, last: changed}, daily)
                other = replace(last, policy="standard")
                self.assertRaisesRegex(ValueError, "policies", match, plan, rows, {**daily, other: changed})

    def test_phone_packs_separate_cadence_from_validation(self):
        self.assertEqual(len(block("validation", 201, 9101)), 10)
        self.assertEqual(set(block("cadence", 208, 9101)), {
            "up-spaced", "down-spaced", "pulseUp-spaced", "pulseDown-spaced", "stable-spaced"})
        self.assertRaises(ValueError, block, "cadence", 108, 8102)
        case = Case("trio", 201, 9101, "stable", "spaced")
        item = {"sha256": "a" * 64, "cgm": [100] * 1728, "factors": [1] * 1728, "preFactor": 1,
                "edits": [288], "rescueCount": 0}
        self.assertRaisesRegex(ValueError, "timing", audit_record, item, case, item)
        self.assertRaisesRegex(ValueError, "timing", audit_record, item, replace(case, policy="fixed"), item)

    def test_retrospective_results_never_point_at_frozen_tables(self):
        self.assertEqual(layout("primary")[0:2], ("TA04", "retrospective"))
        self.assertNotIn(PRIOR, layout("transfer")[2])
        self.assertIn(PRIOR, layout("validation")[2])
        self.assertEqual(layout("cadence-transfer")[0], "TA05")
        self.assertRaises(ValueError, layout, "pilot")
