import json
from unittest import TestCase

from app_data import DESTINATION, audit, block, indexes


class ProjectionTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = (DESTINATION / "TA01-3-4101.json").read_bytes()
        cls.results, _ = indexes("primary")

    def test_phone_summaries_match_confirmed_evidence(self):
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
