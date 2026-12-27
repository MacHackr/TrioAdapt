from unittest import TestCase

from review_bounds import STANDARD
from rule_outcomes import MEASURES, UNITS, decisions, gates, outcomes, totals, verify_contrast
from test_rule_evidence import launch


class RuleOutcomeTests(TestCase):
    def setUp(self):
        self.data = launch(STANDARD)
        self.groups = dict(up=dict(delta_edits=-3, delta_target_min=80, delta_low70_min=-5, delta_low54_min=0),
                           down=dict(delta_edits=-3, delta_target_min=-5, delta_low70_min=-45, delta_low54_min=-15),
                           stable=dict(delta_edits=-3))

    def test_strict_primary_tests_without_rounding(self):
        self.assertEqual(sum(gates(self.groups, True).values()), 7)
        self.assertEqual(sum(gates(self.groups, False).values()), 5)
        self.groups["down"].update(delta_target_min=0, delta_low54_min=5, delta_edits=0)
        self.assertEqual(sum(gates(self.groups, True).values()), 6)
        self.assertEqual(sum(gates(self.groups, False).values()), 5)

    def test_time_is_minutes(self):
        values = outcomes(self.data)
        self.assertEqual(values["low70_min"], 5*sum(day.low for day in self.data.daily.daily))
        self.assertEqual(values["low54_min"], 5*sum(day.very for day in self.data.daily.daily))
        self.assertEqual(values["target_min"], 5*sum(288-day.low-day.high for day in self.data.daily.daily))

    def test_no_substitution_or_duplicate_member(self):
        rows = [dict(subject=s, seed=r, rule=STANDARD.key, scenario="up",
                     **{"adapt_"+m: 5 for m in MEASURES}, **{"trio_"+m: 10 for m in MEASURES})
                for s, r in UNITS]
        self.assertEqual(totals(rows)["delta_target_min"], -160)
        self.assertRaises(ValueError, totals, rows[1:])
        self.assertRaises(ValueError, totals, [*rows[1:], rows[-1]])
        rows[0]["scenario"] = "down"
        self.assertRaises(ValueError, totals, rows)

    def test_shared_baseline_and_original_ranges(self):
        fields = {}
        for name, value in dict(stable=-3, up=-3, down=-3, up_extra=0, down_extra=0, direct=-3, extra=0, joint=0).items():
            fields[name+"_upper"] = fields[name+"_lower"] = str(value)
        fields["joint_result"] = "excluded"
        result = verify_contrast(STANDARD, "sustained", self.groups, fields)
        self.assertEqual((result["direct_pass"], result["joint_pass"]), (1, 0))
        fields["joint_result"] = "guaranteed"
        self.assertRaises(ValueError, verify_contrast, STANDARD, "sustained", self.groups, fields)
        fields["joint_result"] = "undetermined"
        fields["up_extra_upper"] = "-1"
        self.assertRaises(ValueError, verify_contrast, STANDARD, "sustained", self.groups, fields)

    def test_first_changed_action_is_already_known(self):
        info = self.data.daily
        amount = info.executed.bit_count()
        proof = dict(left_actions=".", left_complete="0", left_lower="0", left_upper="3")
        self.assertEqual(len(decisions(proof, "left_", info, amount)), 5)
        for field in (dict(left_actions="U"), dict(left_complete="1"), dict(left_upper="-1")):
            self.assertRaises(ValueError, decisions, dict(proof, **field), "left_", info, amount)
