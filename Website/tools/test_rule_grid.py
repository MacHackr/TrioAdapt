from unittest import TestCase

import rule_grid as g


class RuleGridTests(TestCase):
    def data(self):
        return [g.rows(g.RESULTS / "TA25c" / name) for name in ("groups.csv", "comparisons.csv", "criteria.csv")]

    def test_baseline_and_original(self):
        data = g.group()
        self.assertEqual(len(data), 81)
        main = data[g.MAIN]
        self.assertEqual(main["total"], 12)
        self.assertEqual(main["windows"]["sustained"][:3], [1,0,0])
        self.assertEqual(main["windows"]["temporary"][:3], [0,0,0])
        self.assertEqual(main["values"]["stable"]["edits"], [0,3])
        self.assertEqual(main["values"]["up"]["edits"], [5,8])
        self.assertEqual(main["values"]["down"]["edits"], [6,9])
        self.assertEqual(g.delta(main["values"]["down"]["target_min"]), -410)

    def test_counts_are_over_whole_rules(self):
        data = g.group().values()
        self.assertEqual(sum(r["windows"]["sustained"][0] for r in data), 81)
        self.assertEqual(sum(r["windows"]["sustained"][3] for r in data), 18)
        self.assertTrue(all(g.delta(r["values"]["pulseUp"]["edits"]) > 0 for r in data))

    def test_invalid_times_and_wrong_units_fail(self):
        for key in ("adapt_low70_min", "n", "trio_target_min", "delta_edits"):
            records = self.data()
            records[0][0][key] = "91"
            with self.assertRaises(ValueError):
                g.compute(*records)

    def test_rejects_duplicate_or_missing(self):
        for idx in (0,1,2):
            records = self.data()
            records[idx][-1] = records[idx][0]
            with self.assertRaises(ValueError):
                g.compute(*records)

    def test_recounts_all_metrics_and_differences(self):
        for idx, key in ((1,"up_extra"),(1,"joint_pass"),(2,"total"),(2,"fixed_down_target_min")):
            records = self.data()
            records[idx][0][key] = "1234"
            with self.assertRaises(ValueError):
                g.compute(*records)
