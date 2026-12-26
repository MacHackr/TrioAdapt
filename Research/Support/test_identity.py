"""Regression checks for localized names and built bundle checks, using a synthetic file fixture."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import plistlib
import tempfile
import unittest

from check_identity import check_localizations, check_product, check_sources, RESOURCES


class IdentityTests(unittest.TestCase):
    def test_workspace(self):
        with redirect_stdout(io.StringIO()):
            check_sources()

    def test_localized_override(self):
        source = json.loads((RESOURCES / "InfoPlist.xcstrings").read_bytes())
        self.assertGreaterEqual(check_localizations(source), 22)
        source["strings"]["CFBundleDisplayName"]["localizations"]["de"]["stringUnit"]["value"] = "Trio"
        self.assertRaises(ValueError, check_localizations, source)

    def test_product_validation_on_fixture(self):
        with tempfile.TemporaryDirectory() as work, redirect_stdout(io.StringIO()):
            root = Path(work)
            (root / "Trio").write_bytes(b"synthetic file, not executable")
            for resource in sorted((RESOURCES / "TrioAdapt").glob("TA*.json")):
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
            (root / resource.name).write_bytes(b"altered")
            self.assertRaises(ValueError, check_product, root)


if __name__ == "__main__":
    unittest.main()
