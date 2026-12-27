from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
import gzip

import original_projections as op


class RestoredProjections(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_inventory_and_dependencies(self):
        self.assertEqual(op.select(["all"]), op.PLANS)
        self.assertEqual(op.select(["cadence"]), ("validation", "cadence"))
        self.assertEqual(op.select(["offset", "validation"]), ("validation", "offset"))
        for request in ([], ["all", "primary"], ["primary"]*2, ["model"]):
            self.assertRaises(ValueError, op.select, request)
        designs = {plan: list(op.cases(plan, ["trio"])) for plan in op.PLANS}
        self.assertEqual(sum(map(len, designs.values())), 1016)
        self.assertEqual(sum(len({(c.subject, c.seed) for c in group}) for group in designs.values()), 96)
        self.assertEqual(sum(c.scenario in op.SUBSETS for p in op.POST for c in designs[p]), 288)
        self.assertEqual(sum(c.policy == "fixed" for p in op.meal_timing.DIRECTORY for c in designs[p]), 280)
        self.assertEqual(len(designs["cadence"])*5, 200)

    def test_reject_changed_bytes_missing_and_indirect_sources(self):
        path = self.root/"data"
        self.assertRaises(ValueError, op.identical, path, b"x")
        path.write_bytes(b"x")
        op.identical(path, b"x")
        self.assertRaises(ValueError, op.identical, path, b"x\n")
        link = self.root/"indirect"
        link.symlink_to(path)
        self.assertRaises(ValueError, op.identical, link, b"x")

    def test_partial_plan_cannot_trigger_recovery(self):
        with patch.object(op.app_data, "indexes", return_value=({}, False)), patch.object(op, "recover") as run:
            self.assertRaises(ValueError, op.audit, ["transfer"])
            run.assert_not_called()

    def test_app_packs_require_the_expected_pair_and_complete_membership(self):
        self.assertRaises(ValueError, op.native, "primary", self.root, {})
        tasks = op.app_data.block("primary", 3, 4101)
        expected = dict.fromkeys(tasks.values())
        name = "TA01-3-4101"
        sensor = self.root/(name+".json")
        payload = b"fixture"
        sensor.write_bytes(payload)
        with patch.object(op.app_data, "DESTINATION", self.root), \
                patch.object(op.app_data, "archive", return_value=payload), \
                patch.object(op.app_plasma, "pack") as pack:
            pack.return_value = ([], {name+"-zones.json": "a"}, {sensor.name: "b"})
            self.assertEqual(op.native("primary", self.root, expected), 1)
            pack.assert_called_once_with("primary", 3, 4101, expected, raw_cache=self.root, write=False)
            self.assertRaises(ValueError, op.native, "primary", self.root, dict.fromkeys(list(expected)[:-1]))
            pack.return_value = ([], {"other-zones.json": "a"}, {sensor.name: "b"})
            self.assertRaises(ValueError, op.native, "primary", self.root, expected)
            sensor.write_bytes(payload+b" ")
            with self.assertRaisesRegex(ValueError, "projection differs"):
                op.native("primary", self.root, expected)

    def test_pulse_requires_uncompressed_source_hash_before_parsing(self):
        case = next(c for c in op.cases("transfer", ["trio"]) if c.scenario in op.SUBSETS)
        folder = self.root/"traces"
        folder.mkdir()
        (folder/(case.key + ".csv.gz")).write_bytes(gzip.compress(b"changed"))
        with patch.object(op, "parse") as reader:
            with self.assertRaisesRegex(ValueError, "Unexpected trajectory"):
                op.post_pulse("transfer", self.root, {case: {"sha256": "0"*64}})
            reader.assert_not_called()

    def test_daily_schedule_is_restored_before_spaced_schedule(self):
        directories = []

        def restore(name, path):
            directories.append(path)
            return {"traces": 1}

        with patch.object(op.app_data, "indexes", return_value=({"one": 1}, True)), \
                patch.object(op, "recover", side_effect=restore), \
                patch.object(op, "native", return_value=1), patch.object(op, "post_pulse", return_value=1), \
                patch.object(op, "meals", return_value=1), patch.object(op, "missed", return_value=5) as missed:
            with redirect_stdout(StringIO()):
                op.audit(["cadence"])
            root = missed.call_args.args[0]
            self.assertEqual(directories, [root/"validation/traces", root/"cadence/traces"])
            self.assertFalse(root.exists())
