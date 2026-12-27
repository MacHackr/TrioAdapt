"""Regression checks for localized names and built bundle checks, using a synthetic file fixture."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import plistlib
import tempfile
import unittest

from check_identity import check_localizations, check_product, check_sources, comparison_files, RESOURCES


class IdentityTests(unittest.TestCase):
    def test_workspace(self):
        with redirect_stdout(io.StringIO()):
            check_sources()

    def test_localized_override(self):
        source = json.loads((RESOURCES / "InfoPlist.xcstrings").read_bytes())
        self.assertGreaterEqual(check_localizations(source), 22)
        source["strings"]["CFBundleDisplayName"]["localizations"]["de"]["stringUnit"]["value"] = "Trio"
        self.assertRaises(ValueError, check_localizations, source)

    def test_model_subset_and_complete_set(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            a, b = root/"TrioAdapt", root/"TrioAdaptPlasma"
            a.mkdir()
            b.mkdir()
            for i in range(96):
                (a/f"TA01-{i}-4100.json").touch()
            self.assertRaises(ValueError, comparison_files, root, complete=False)
            for i in range(95):
                (b/f"TA01-{i}-4100-zones.json").touch()
            self.assertEqual(len(comparison_files(root, complete=False)), 191)
            self.assertRaises(ValueError, comparison_files, root, complete=True)
            (b/"TA01-95-4100-zones.json").touch()
            self.assertEqual(len(comparison_files(root, complete=True)), 192)
            (b/"TA01-96-4100-zones.json").touch()
            self.assertRaises(ValueError, comparison_files, root, complete=False)

    def test_product_validation_on_fixture(self):
        with tempfile.TemporaryDirectory() as work, redirect_stdout(io.StringIO()):
            root = Path(work)
            (root / "Trio").write_bytes(b"synthetic file, not executable")
            for resource in comparison_files().values():
                (root / resource.name).write_bytes(resource.read_bytes())
            source = dict(CFBundleName="TrioAdapt", CFBundleDisplayName="TrioAdapt",
                          CFBundleIdentifier="org.nightscout.offline.trioadapt.bench",
                          AppGroupID="group.org.nightscout.offline.trioadapt.bench", CFBundleExecutable="Trio",
                          CFBundleURLTypes=[{"CFBundleURLSchemes": ["TrioAdaptBench"]}],
                          CFBundleIcons={"CFBundlePrimaryIcon": {"CFBundleIconName": "trioAdapt"}})
            info = root / "Info.plist"
            info.write_bytes(plistlib.dumps(source))
            check_product(root)
            for name in ("AppGroupID", "CFBundleName", "CFBundleIdentifier", "CFBundleDisplayName"):
                info.write_bytes(plistlib.dumps({**source, name: "original"}))
                self.assertRaises(ValueError, check_product, root)
            info.write_bytes(plistlib.dumps(source))
            for group in ("TrioAdapt", "TrioAdaptPlasma"):
                resource = next((RESOURCES/group).glob("TA*.json"))
                stored = root/resource.name
                stored.rename(root/"outside")
                self.assertRaises(ValueError, check_product, root)
                stored.write_bytes(b"altered")
                self.assertRaises(ValueError, check_product, root)
                stored.write_bytes(resource.read_bytes())
                (root/"outside").rename(root/f"other-{group}")
            (root/"TA99-9999-9999-zones.json").touch()
            self.assertRaises(ValueError, check_product, root)


if __name__ == "__main__":
    unittest.main()
