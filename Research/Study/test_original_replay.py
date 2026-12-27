from contextlib import redirect_stdout
from dataclasses import replace
import gzip
from hashlib import sha256
import io
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from campaign import write_summary
from metrics import Case, LENGTH, score
from original_replay import Record, matrix, records, run, select, simulate, verify
from prefix import HEADER


class DirectReplicaTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.case = Case("trio", 1, 101, "up", "fixed")
        cls.data = HEADER + b"".join(
            f"{i},114,114,114,1,1,1,0,0,0,,1,0,1,0,reference,,,1,0,0,{1/12}\n".encode()
            for i in range(LENGTH)
        )
        cls.row = score(cls.case, cls.data)
        cls.expected = {k: "" if v is None else str(v) for k, v in cls.row.items()}

    def test_matrix_has_only_registered_references(self):
        for plan, size in dict(pilot=40, primary=320, stress=256, settings=64, model=96, transfer=160,
                               validation=80, cadence=40, coordination=80, offset=80).items():
            path, jobs = matrix(plan, "trio")
            self.assertEqual(len(jobs), size)
            self.assertEqual(len(set(jobs)), size)
            self.assertNotIn(".partial", path.name)
        for option in ("logarithmic", "sigmoid"):
            path, jobs = matrix("primary", option)
            self.assertEqual(path.parent.name, "TA02")
            self.assertEqual(len(jobs), 320)
            self.assertEqual({job.arm for job in jobs}, {option})
            self.assertRaises(ValueError, matrix, "pilot", option)
        self.assertRaises(ValueError, matrix, "primary", "adapt")
        self.assertRaises(ValueError, matrix, "unregistered", "trio")

    def test_match_raw_and_all_fields(self):
        item = Record(self.case, self.expected)
        self.assertEqual(verify(item, self.data), sha256(self.data).hexdigest())
        with self.assertRaisesRegex(ValueError, "raw trace"):
            verify(item, self.data + b"\n")
        for key in ("stimuli", "last_factor", "response_h", "subject", "d6_tbr54", "rescues"):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "differing fields"):
                verify(Record(self.case, dict(self.expected, **{key: "modified"})), self.data)
        with self.assertRaisesRegex(ValueError, "order or schema"):
            verify(Record(self.case, dict(reversed(self.expected.items()))), self.data)

    def test_complete_table_required_even_for_one_case(self):
        with TemporaryDirectory() as name:
            path = Path(name) / "table.csv"
            jobs = [self.case, replace(self.case, subject=2)]
            write_summary(path, [self.row])
            self.assertRaises(ValueError, records, path, jobs)
            write_summary(path, [dict(self.row, subject=2), self.row])
            with self.assertRaisesRegex(ValueError, "sequence"):
                records(path, jobs)
            write_summary(path, [self.row, dict(self.row, subject=2)])
            full, digest = records(path, jobs)
            self.assertEqual(sha256(path.read_bytes()).hexdigest(), digest)
            self.assertEqual(select(full, index=2), [full[1]])
            self.assertEqual(select(full, subject=1), [full[0]])
            self.assertEqual(select(full, all_cases=True), full)
            for args in ({}, {"index": 0}, {"index": 3}, {"subject": 4}, {"subject": 1, "index": 2}):
                self.assertRaises(ValueError, select, full, **args)
            unfinished = path.with_suffix(".partial.csv")
            path.replace(unfinished)
            self.assertRaises(ValueError, records, unfinished, jobs)

    @patch("original_replay.subprocess.run")
    def test_individual_command_never_calls_batch_mode(self, command):
        binary = Path("a/trio-study")
        command.return_value.stdout = self.data
        for plan, arm in (("primary", "sigmoid"), ("stress", "trio"), ("offset", "trio")):
            job = matrix(plan, arm)[1][-1]
            self.assertEqual(simulate(binary, job), self.data)
            self.assertEqual(command.call_args.args[0], [binary, *job.arguments])
            self.assertEqual(command.call_args.kwargs["env"]["TZ"], "Europe/Berlin")
            self.assertTrue(command.call_args.kwargs["check"])

    @patch("original_replay.matrix")
    def test_stored_traces_are_read_only(self, available):
        with TemporaryDirectory() as name, redirect_stdout(io.StringIO()) as output:
            folder = Path(name)
            available.return_value = (Path("table.csv"), [self.case])
            write_summary(folder / "table.csv", [self.row])
            trace = folder / (self.case.key + ".csv.gz")
            trace.write_bytes(gzip.compress(self.data))
            initial = {p.name: p.read_bytes() for p in folder.iterdir()}
            run("pilot", "trio", traces=folder, root=folder, all_cases=True)
            self.assertIn("stored traces only", output.getvalue())
            self.assertIn("Matched 2304 steps", output.getvalue())
            self.assertEqual(initial, {p.name: p.read_bytes() for p in folder.iterdir()})
            trace.write_bytes(gzip.compress(self.data[:-8]))
            with self.assertRaisesRegex(ValueError, "raw trace"):
                run("pilot", "trio", traces=folder, root=folder, all_cases=True)
            self.assertRaises(ValueError, run, "pilot", "trio", traces=folder, binary=trace)
            self.assertRaises(ValueError, run, "pilot", "trio")
