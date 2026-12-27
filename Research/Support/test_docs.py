from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from check_docs import audit


class DocumentationTests(unittest.TestCase):
    def test_local_sections_and_quoted_names(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "index.md"
            source.write_text("# Start\n[1](#start) [2](Test%20Folder/#ignored) [3](Test%20Folder/a.md#prüfung-1)")
            target = root / "Test Folder"
            target.mkdir()
            (target / "a.md").write_text("# Prüfung\n## Prüfung\n")
            self.assertEqual(audit(root, [source]), (3, []))

    def test_missing_sections_and_files_are_detected_but_external_links_are_skipped(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "index.md"
            source.write_text(
                "# Available\n[x](#missing) [x](a.md) [x](../) [x](https://example.com)\n"
                "~~~\n[x](ignored.md)\n~~~\n"
            )
            count, errors = audit(root, [source])
            self.assertEqual((count, len(errors)), (3, 3))
            self.assertIn("missing section", errors[0])
            self.assertTrue(all("missing local target" in issue for issue in errors[1:]))
