from pathlib import Path
import tempfile
import unittest

from files import SITE
from standalone import Audit, build, export, safe_source


class StandaloneTests(unittest.TestCase):
    def test_self_contained_page(self):
        data = build()
        self.assertIn(b"TrioAdapt",data)
        self.assertEqual(data.count(b"data:font/woff2;base64,"),2)
        self.assertEqual(data.count(b"data:image/svg+xml;base64,"),1)
        self.assertNotIn(b"<script src=",data)
        self.assertIn(b"dm-sans-OFL",data)
        self.assertIn(b"source-serif-4-OFL",data)
        self.assertGreaterEqual(data.upper().count(b"SIL OPEN FONT LICENSE"),2)
        self.assertIn(b"window.curves_primary",data)
        self.assertIn(b"window.TrioReport",data)

    def test_resource_and_code_checks(self):
        for markup in ('<iframe src="http://example.org"></iframe>', '<script src="thing.js"></script>',
                       '<link rel="stylesheet" href="external.css">', '<a href="javascript:void()">x</a>'):
            with self.subTest(markup=markup), self.assertRaises(ValueError):
                Audit().feed(markup)
        for tag in ("script","style"):
            self.assertRaises(ValueError,safe_source,("</"+tag.upper()+">").encode(),tag)

    def test_refuse_source_as_output(self):
        self.assertRaises(ValueError,export,SITE/"index.html")
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            self.assertRaises(ValueError,export,folder/"raw.txt")
            copy = folder/"copy.html"
            copy.symlink_to(SITE/"index.html")
            self.assertRaises(ValueError,export,copy)

    def test_verify_does_not_overwrite(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work)/"export.html"
            path.write_bytes(b"other")
            self.assertRaises(ValueError,export,path,True)
            self.assertEqual(path.read_bytes(),b"other")


if __name__ == "__main__":
    unittest.main()
