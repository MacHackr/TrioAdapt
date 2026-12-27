"""Exercise the acceptance logic with synthetic JSON trees. No simulator evidence is generated."""
from pathlib import Path
import subprocess
import sys
import unittest
from apple_results import discover, package_archive, verify


class AppleResultTests(unittest.TestCase):
    def test_selectors(self):
        suites = discover()
        self.assertIn("BenchIdentityTests", suites)
        self.assertIn("BenchInterlockTests", suites)
        self.assertIn("CohortTests", suites)
        self.assertIn("PoolComparisonTests", suites)
        self.assertNotIn("PoolArchiveTests", suites)
        self.assertNotIn("CohortArchiveTests", suites)
        self.assertGreater(sum(n for _, n in suites.values()), 30)
        command = [sys.executable, Path(__file__).with_name("apple_results.py"), "--selectors"]
        rows = subprocess.check_output(command, text=True).splitlines()
        self.assertEqual(rows, ["-only-testing:TrioTests/"+s for s in suites])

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
