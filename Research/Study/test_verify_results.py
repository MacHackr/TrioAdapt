from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from reference_index import GROUPS
from verify_results import (NAME, REFERENCE, audits, available, checksum, documents,
                            links, pairs, sealed, stem)


def state(done):
    return {"groups": [dict(plan=p, arm=a, state="complete" if (p, a) in done else "partial")
                       for p, a in GROUPS]}


class ResultIndex(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_receipt_requires_complete_output(self):
        dest = self.root/"example.csv"
        dest.write_text("a\n1\n")
        SHA = checksum(dest)
        metadata = self.root/"one.json"
        metadata.write_text('{"outputs":{"example.csv":"'+SHA+'"}}')
        (self.root/"README.md").write_text("Explanation")
        files = documents(self.root)
        self.assertEqual(len(files), 2)
        self.assertEqual(links(self.root, files), (1, 1))
        dest.write_text("a\n2\n")
        with self.assertRaises(ValueError):
            links(self.root, documents(self.root))

    def test_manifests_do_not_reach_outside_their_directory(self):
        metadata = self.root/"one.json"
        for key in ("../other", "/tmp/file", "a\\b", ".", ".."):
            import json
            metadata.write_text(json.dumps({"outputs": {key: "0"*64}}))
            with self.assertRaises(ValueError):
                links(self.root, documents(self.root))
        metadata.write_text('{"a":1,"a":2}')
        with self.assertRaises(ValueError):
            links(self.root, documents(self.root))
        (self.root/"link.csv").symlink_to(metadata)
        with self.assertRaises(ValueError):
            documents(self.root)

    def test_histories_may_precede_their_results_only_in_partial_mode(self):
        s = state([("pilot", "trio")])
        candidates = pairs(s)
        self.assertEqual(len(candidates), 31)
        files = {f"Analysis/{stem(*c)}.{e}" for c in candidates for e in ("csv", "json")}
        self.assertEqual(set(available(s, files, True)), set(candidates))
        orphan = files - {"Analysis/pilot-vs-trio.csv"}
        with self.assertRaises(ValueError):
            available(s, orphan, False)
        with self.assertRaises(ValueError):
            available(s, files | {"Analysis/primary-vs-trio."+x for x in ("csv", "json")}, False)
        with self.assertRaises(ValueError):
            available(state(GROUPS), files, True)
        self.assertEqual(len(set(pairs(state(GROUPS)))), 51)

    def test_complete_primary_requires_all_fourteen_profile_rechecks(self):
        s = state(GROUPS)
        files = {f"TA19/{p}-{a}.json" for p in ("primary", "transfer", "validation", "coordination")
                 for a in ("controllers", "trio")}
        self.assertEqual(len(audits(s, files, False)), 8)
        with self.assertRaises(ValueError):
            audits(s, files, True)
        self.assertEqual(len(audits(s, files | {"TA19/primary-dynamic.json"}, True)), 9)

    def test_seal_cannot_be_substituted(self):
        file = self.root/REFERENCE
        file.write_text("{}")
        partial = self.root/"anything.partial.csv"
        partial.write_text("a\n2\n")
        with self.assertRaises(ValueError):
            sealed(self.root, documents(self.root), {}, True)
        partial.rename(self.root/"anything.csv")
        sealed(self.root, documents(self.root), {}, True)
        self.assertNotIn(NAME, documents(self.root))
        first = (self.root/NAME).read_bytes()
        sealed(self.root, documents(self.root), {})
        file.write_text('{"changed":true}')
        with self.assertRaises(ValueError):
            sealed(self.root, documents(self.root), {}, True)
        self.assertEqual(first, (self.root/NAME).read_bytes())
