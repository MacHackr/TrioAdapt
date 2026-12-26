"""Exercise the acceptance logic with synthetic JSON trees. No simulator evidence is generated."""
import unittest
from apple_results import discover, verify


class AppleResultTests(unittest.TestCase):
    def test_selectors(self):
        suites = discover()
        self.assertIn("BenchIdentityTests", suites)
        self.assertIn("BenchInterlockTests", suites)
        self.assertGreater(sum(n for _, n in suites.values()), 30)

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
