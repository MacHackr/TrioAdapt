from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from metrics import Case
from offset_original import SPOTS, at_revision, blocks, compare, consecutive, required_controls, spots
from prefix_series import paths


class OffsetOriginalTests(TestCase):
    def test_paired_sequence_has_no_neutral_arm(self):
        plan = blocks()
        self.assertEqual(len(plan), 8)
        self.assertEqual(SPOTS, (plan[0][0], plan[-1][3]))
        self.assertEqual({c.seed for group in plan for c in group}, {9301, 9302})
        self.assertEqual(len({c for group in plan for c in group}), 80)

    def test_empty_incomplete_and_out_of_order_pairs(self):
        plan = blocks()
        with TemporaryDirectory() as name:
            folder = Path(name)
            files = (folder/"program", folder, folder)
            self.assertRaises(ValueError, spots, files, True)
            self.assertRaises(ValueError, consecutive, plan, files, False)
            for i in (0, 2, 3):
                paths(plan[i], folder, folder)[-1].touch()
            self.assertRaises(ValueError, consecutive, plan, files, False)
            paths(plan[1], folder, folder)[-1].touch()
            self.assertEqual(consecutive(plan, files, False), plan[:4])
            self.assertRaises(ValueError, consecutive, plan, files, True)
            for group in plan[4:]:
                paths(group, folder, folder)[-1].touch()
            self.assertEqual(consecutive(plan, files, True), plan)

    def test_exact_identity_and_provenance(self):
        c = Case("trio", 401, 9301, "up", "fixed")
        self.assertEqual(compare(c, b"record\n", b"record\n")["bytes_compared"], 7)
        self.assertRaises(ValueError, compare, c, b"record\n", b"record")
        self.assertRaises(ValueError, at_revision, "HEAD", Path("test"))

    def test_required_earlier_comparisons_and_calls(self):
        example = dict(arm="trio", subject=3, seed=4101, calls=8624, saved=14416, traces=list(range(10)))
        other = dict(example, subject=201, seed=9101)
        required_controls([example, other])
        for bad in ([example], [other, example], [example, dict(other, saved=14417)],
                    [example, dict(other, traces=[])], [example, dict(other, arm="sigmoid")]):
            self.assertRaises(ValueError, required_controls, bad)
