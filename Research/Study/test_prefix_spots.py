from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

from analyze import RESULTS
from prefix import sha
from prefix_spots import CHECKS, PROGRAMS, compare, design


class AdditionalControlTests(TestCase):
    def test_registered_original_programs(self):
        for plan in CHECKS:
            spec = design(plan, RESULTS)
            self.assertEqual(len(spec["checks"]), 2)
            self.assertEqual({x["policy"] for x in spec["checks"]}, {"standard", "fixed"})
            self.assertEqual(spec["direct_sha256"], PROGRAMS[plan][0])
        earlier = replace(CHECKS["primary"][0], subject=3, seed=4101)
        with patch.dict(CHECKS, {"primary": (earlier, CHECKS["primary"][1])}):
            self.assertRaises(ValueError, design, "primary", RESULTS)

    def test_even_a_single_decimal_must_match(self):
        c = CHECKS["primary"][1]
        self.assertEqual(compare(c, b"1.0", b"1.0")["sha256"], sha(b"1.0"))
        self.assertRaises(ValueError, compare, c, b"1.0", b"1.00")
