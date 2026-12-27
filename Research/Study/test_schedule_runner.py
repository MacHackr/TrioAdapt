from dataclasses import asdict, replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from prefix_series import encode
from schedule_cases import direct_cases
from schedule_runner import approved, command, fetch, input_table


class ScheduleRunnerTests(TestCase):
    def test_exact_task_and_no_external_measurement_inputs(self):
        _, case = direct_cases()[0]
        self.assertEqual(command("t", case, True), ["t", "schedule-search", "3", "4101", "down", "adapt", "direct"])
        self.assertEqual(command("t", case, False)[-1], "classes")
        with TemporaryDirectory() as name:
            self.assertRaises(FileNotFoundError, fetch, Path("t"), Path(name), case, 0, False, True)

    def test_both_model_checks_and_correct_executable(self):
        digest = "f"*64
        controls = [dict(plan=p, case=asdict(c), classes=2, direct=32, exact_bytes=42000,
                         sources=[digest]*32, classes_sha256=digest, direct_sha256=digest)
                    for p, c in direct_cases()]
        identity = dict(binary_sha256=digest, tz="Europe/Berlin", response=4, inputs={})
        receipt = dict(**identity, controls=controls, histories=384, exact_bytes=12*42000)
        with TemporaryDirectory() as name:
            folder = Path(name)
            path = folder/"controls.json"
            path.write_bytes(encode(receipt))
            self.assertEqual(len(approved(folder, identity)), 64)
            self.assertRaises(ValueError, approved, folder, dict(identity, response=5))
            for bad in (dict(receipt, histories=383), dict(receipt, exact_bytes=12*42000-1),
                        dict(receipt, controls=controls[:6]), dict(receipt, controls=controls[::-1])):
                path.write_bytes(encode(bad))
                self.assertRaises(ValueError, approved, folder, identity)
            controls[-1]["sources"][1] = "invalid"
            path.write_bytes(encode(receipt))
            self.assertRaises(ValueError, approved, folder, identity)

    def test_changed_prior_or_control_receipt(self):
        _, c = direct_cases()[0]
        row = dict(sha256="0"*64)
        spec = input_table("primary", {c: row}, "a")
        self.assertEqual(spec["schedules"], 30720)
        self.assertNotEqual(input_table("primary", {replace(c, seed=4102): row}, "a"), spec)
        self.assertNotEqual(input_table("primary", {c: dict(sha256="1"*64)}, "a"), spec)
        self.assertNotEqual(input_table("primary", {c: row}, "b"), spec)
