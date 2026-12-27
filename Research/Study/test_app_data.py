import json
from unittest import TestCase

from app_data import DESTINATION, audit, block, check_clock, indexes


class ProjectionTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = (DESTINATION / "TA01-3-4101.json").read_bytes()
        cls.results, _ = indexes("primary")

    def test_phone_summaries_match_confirmed_evidence(self):
        for identifier in range(401, 405):
            for label in (9301, 9302):
                self.assertEqual(len(block("offset", identifier, label)), 10)
            self.assertRaises(ValueError, block, "offset", identifier, 9300)
        self.assertRaises(ValueError, block, "offset", 301, 9301)
        self.assertRaises(ValueError, block, "offset", 405, 9302)
        audit(self.data, "primary", 3, 4101, self.results)
        self.assertRaises(ValueError, audit, self.data, "primary", 4, 4101, self.results)
        self.assertRaises(ValueError, audit, self.data, "transfer", 101, 8101, self.results)
        self.assertRaises(ValueError, block, "primary", 101, 8101)
        self.assertRaises(ValueError, block, "transfer", 3, 4101)
        self.assertEqual(len(block("transfer", 108, 8102)), 10)
        self.assertEqual(len(block("coordination", 308, 9201)), 10)
        self.assertRaises(ValueError, block, "coordination", 208, 9201)
        self.assertRaises(ValueError, block, "coordination", 308, 9101)
        self.assertRaises(ValueError, audit, self.data, "coordination", 301, 9201, self.results)

    def test_no_extra_fields_or_unnoticed_display_changes(self):
        for field, altered in (
            ("delivery", 1), ("sha256", "0" * 64), ("edits", [288, 576]), ("preFactor", 1.7024),
            ("cgm", [120] * 1728), ("cgm", [False] * 1728), ("factors", [0.0] * 1728),
            ("factors", [1]), ("rescueCount", 100)
        ):
            with self.subTest(field=field):
                group = json.loads(self.data)
                group["cases"]["down-standard"][field] = altered
                self.assertRaises(ValueError, audit, json.dumps(group), "primary", 3, 4101, self.results)

    def test_exact_missing_period_and_stress_pack(self):
        tasks = block("stress", 3, 5101)
        self.assertEqual(len(tasks), 16)
        self.assertTrue(all(c.policy == "fixed" for c in tasks.values()))
        self.assertRaises(ValueError, block, "stress", 3, 4101)
        self.assertRaises(ValueError, block, "primary", 3, 5101)
        values = ([140]*60 + [None]*48 + [140]*180)*6
        check_clock(values, tasks["gap-fixed"])
        self.assertRaises(ValueError, check_clock, values, tasks["compression-fixed"])
        self.assertRaises(ValueError, check_clock, values[1:] + values[:1], tasks["gap-fixed"])
        self.assertRaises(ValueError, check_clock, [140]*1728, tasks["gap-fixed"])
        self.assertRaises(ValueError, check_clock, [False]*1728, tasks["bias-fixed"])
