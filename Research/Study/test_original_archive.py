from dataclasses import replace
import gzip
import lzma
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import original_archive as arc
from original_replay import Record, matrix
from verify_results import documents


class OriginalArchiveTests(TestCase):
    def setUp(self):
        cases = matrix("primary", "trio")[1][:2]
        self.data = [b"a,b,c\n1,2,3\n", b"a,b,c\n7,8,9\n"]
        self.rows = [Record(c, {"sha256": arc.sha(d)}) for c, d in zip(cases, self.data)]
        self.pairs = list(zip(self.rows, self.data))
        self.raw = arc.tar_bytes(self.pairs)
        self.xz = lzma.compress(self.raw)

    def test_planned_sizes_include_two_dynamic_reference_runs_each_with_eight_profiles(self):
        self.assertEqual(set(arc.SERIES), set(arc.CACHES))
        groups = [arc.group([Record(c, {}) for c in matrix(*item)[1]]) for item in arc.SERIES.values()]
        total = sum(len(rows) for group in groups for rows in group.values())
        self.assertEqual((len(groups), sum(map(len, groups)), total, total*arc.LENGTH),
                         (12, 86, 1856, 4276224))

    def test_deterministic_exact_byte_round_trip(self):
        self.assertEqual(arc.tar_bytes(self.pairs), self.raw)
        self.assertEqual(arc.extract(self.xz, self.rows), self.pairs)
        self.assertEqual(list(arc.group(self.rows)), ["003.tar.xz"])

    def test_compression_boundaries_and_tail(self):
        for bad in (self.xz[:-1], self.xz+self.xz, lzma.compress(self.raw, check=lzma.CHECK_NONE),
                    lzma.compress(self.raw+b"\0")):
            with self.assertRaises(ValueError):
                arc.extract(bad, self.rows)

    def test_only_exact_members_and_order(self):
        for bad in (self.rows[:1], self.rows*2, self.rows[::-1], [self.rows[0]]*2,
                    [self.rows[0], replace(self.rows[1], fields={"sha256": "0"*64})]):
            with self.assertRaises(ValueError):
                arc.extract(self.xz, bad)

    def test_no_aliases_or_unsigned_entries(self):
        row = self.rows[0]
        bad = replace(row, case=replace(row.case, scenario="../test"))
        for pairs in ([], self.pairs*2, [(bad, b"x")], [(row, b"")], [(row, b"x"*(arc.LIMIT+1))]):
            with self.assertRaises(ValueError):
                arc.tar_bytes(pairs)

    def test_restore_atomicity_and_target_guard(self):
        with TemporaryDirectory() as temp:
            path = Path(temp)/"restored"
            def interrupted(*args, **kwargs):
                kwargs["restore"].mkdir()
                (kwargs["restore"]/"first.csv.gz").write_bytes(gzip.compress(b"partial"))
                raise ValueError("aborted")
            with patch.object(arc, "audit", side_effect=interrupted):
                with self.assertRaisesRegex(ValueError, "aborted"):
                    arc.recover("pilot-trio", path)
            self.assertFalse(path.exists())
            with self.assertRaisesRegex(ValueError, "new export"):
                arc.recover("primary-trio", Path(temp))
            for protected in (arc.RESULTS, arc.WORK/"dynamic"):
                with self.assertRaisesRegex(ValueError, "study archive"):
                    arc.recover("primary-trio", protected/"prohibited-target")

    def test_results_index_limits_xz_to_original_exports(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            ok = root/"Originals"/"primary-sigmoid"/"003.tar.xz"
            ok.parent.mkdir(parents=True)
            ok.write_bytes(self.xz)
            self.assertEqual(documents(root), {ok.relative_to(root).as_posix(): arc.sha(self.xz)})
            link = root/"other.tar.xz"
            link.symlink_to(ok)
            with self.assertRaises(ValueError):
                arc.read(link)
            with self.assertRaises(ValueError):
                documents(root)
            link.unlink()
            link.write_bytes(self.xz)
            with self.assertRaisesRegex(ValueError, "data type"):
                documents(root)
