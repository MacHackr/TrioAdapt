"""Exercise the acceptance logic with synthetic JSON trees. No simulator evidence is generated."""
from pathlib import Path
import subprocess
import sys
import unittest
from apple_results import TESTS, catalog_suites, discover, native_source, package_archive, verify


class AppleResultTests(unittest.TestCase):
    def test_device_suites(self):
        text = (TESTS / "DeviceCatalogTests.swift").read_text()
        groups = catalog_suites(text)
        self.assertEqual(len(groups), 3)
        self.assertEqual(sum(v[1] for v in groups.values()), 25)
        self.assertEqual(groups["DeviceIconTests"], ("Device Icon Tests", 5))
        with self.assertRaises(ValueError):
            catalog_suites(text.replace("@Test(", "disabled(", 1))
        with self.assertRaises(ValueError):
            catalog_suites(text + text)

    def test_selectors(self):
        suites = discover()
        for name in ("DeviceCatalogTests", "DeviceIconTests", "OnboardingPumpTests"):
            self.assertIn(name, suites)
        self.assertIn("BenchIdentityTests", suites)
        self.assertIn("BenchInterlockTests", suites)
        self.assertIn("CohortTests", suites)
        self.assertIn("PoolComparisonTests", suites)
        self.assertEqual(suites["SelectionTests"][1], 1)
        self.assertNotIn("PoolArchiveTests", suites)
        self.assertNotIn("CohortArchiveTests", suites)
        self.assertGreater(sum(n for _, n in suites.values()), 30)
        command = [sys.executable, Path(__file__).with_name("apple_results.py"), "--selectors"]
        rows = subprocess.check_output(command, text=True).splitlines()
        self.assertEqual(rows, ["-only-testing:TrioTests/"+s for s in suites])

    def test_only_native_branches_count(self):
        source = ("one\n#if SWIFT_PACKAGE\n#if SWIFT_PACKAGE\nnever\n#else\nnever\n#endif\n"
                  "#else\n  #if !SWIFT_PACKAGE\ntwo\n  #else\nnever\n  #endif\n#endif\nthree")
        self.assertEqual(native_source(source), "one\ntwo\nthree")
        for invalid in ("#if DEBUG\n#endif", "#else", "#endif", "#if SWIFT_PACKAGE",
                        "#if SWIFT_PACKAGE\n#else\n#else\n#endif", "#if SWIFT_PACKAGE\n"
                        "#elseif !SWIFT_PACKAGE\n#endif"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                native_source(invalid)

    def test_only_complete_archive_suites_are_excluded(self):
        archive = "#if SWIFT_PACKAGE && !DEBUG\n@Suite struct Demo {}\n#endif\n"
        self.assertTrue(package_archive(archive))
        self.assertFalse(package_archive("import Testing\n"+archive))
        self.assertFalse(package_archive("#if DEBUG\n@Suite struct Demo {}\n#endif"))
        with self.assertRaises(ValueError):
            package_archive(archive+"@Suite struct More {}")
        with self.assertRaises(ValueError):
            package_archive(archive.replace("#endif", "#else\n@Suite struct Other {}\n#endif"))

    def test_identifiers(self):
        suites = {"FirstTests": ("Localized label", 2), "OtherTests": ("The other suite", 1)}
        summary = {"passedTests": 3, "failedTests": 0}
        details = {"testNodes": [{"name": "TrioTests", "children": [
            {"name": "Localized label", "result": "Passed"},
            {"nodeIdentifierURL": "test://bundle/OtherTests%2Fexample()", "result": "Passed"}
        ]}]}
        self.assertEqual(verify(summary, details, suites), (2, 3))
        for args in ({"failedTests": 1}, {"skippedTests": 1}, {"passedTests": 2}):
            self.assertRaises(ValueError, verify, {**summary, **args}, details, suites)
        details["testNodes"][0]["children"][1]["result"] = "Skipped"
        self.assertRaises(ValueError, verify, summary, details, suites)
        self.assertRaises(ValueError, verify, summary, {"testNodes": []}, suites)


if __name__ == "__main__":
    unittest.main()
