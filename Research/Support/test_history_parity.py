"""Check the upstream diagnostic rules without requiring archived builds or Git history."""
import unittest

from history_parity import exact_difference, verify_log


class UpstreamHistoryTests(unittest.TestCase):
    def test_only_the_two_fixture_fragments(self):
        def record(value):
            return ('{"rate" : '+value+', "reason":"low temp of '+value+'U/h."}').encode()
        for old, new in (("0.63", "0.625"), ("0.03", "0.025"), ("0.77", "0.75"), ("0.33", "0.325")):
            exact_difference(record(old), record(new))
            for bad in (record(new)+b"\n", record(old), record(new).replace(b"low", b"other"),
                        record(new).replace(new.encode(), old.encode(), 1)):
                with self.assertRaises(ValueError):
                    exact_difference(record(old), bad)
        with self.assertRaises(ValueError):
            exact_difference(record("0.25"), record("0.25"))

    def test_exact_coverage(self):
        names = {str(i) for i in range(14)}
        rows = [f'Test case passing 1 argument scenarioName → "{i}" to "pipeline output matches golden" started.'
                for i in sorted(names)]
        for after in (False, True):
            outcome = "failed after 1 second with 4 issues." if after else "passed after 1 second."
            end = ['Test "pipeline output matches golden" with 14 test cases '+outcome,
                   "Test run with 1 test in 1 suite "+outcome]
            verify_log("\n".join(rows+end), int(after), names, after)
            for bad in (rows[1:]+end, rows[:13]+[rows[0]]+end, rows+end[:1]):
                with self.assertRaises(ValueError):
                    verify_log("\n".join(bad), int(after), names, after)
            with self.assertRaises(ValueError):
                verify_log("\n".join(rows+end), 1-int(after), names, after)

    def test_wrong_failure_count(self):
        rows = [f'argument scenarioName → "{i}" to "pipeline output matches golden" started.' for i in range(14)]
        rows += ['"pipeline output matches golden" with 14 test cases failed after 1 second with 5 issues.',
                 "Test run with 1 test in 1 suite failed after 1 second with 5 issues."]
        with self.assertRaises(ValueError):
            verify_log("\n".join(rows), 1, set(map(str, range(14))), True)


if __name__ == "__main__":
    unittest.main()
