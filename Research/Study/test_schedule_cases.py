from dataclasses import replace
from unittest import TestCase

from schedule_cases import (PLANS, arms, conditions, direct_cases, expected_policies,
                            fixed, original, predictions, validate_pair)


class RegisteredSchedulesTests(TestCase):
    def test_declared_families(self):
        planned = {plan: fixed(plan, arms(plan)) for plan in PLANS}
        self.assertEqual(list(map(len, planned.values())), [960, 480, 240, 160, 240])
        self.assertEqual(len(set(c for group in planned.values() for c in group)), 2080)
        self.assertEqual(len(set(direct_cases())), 12)
        for plan, c in direct_cases():
            self.assertIn(c, planned[plan])
        self.assertEqual(conditions("offset"), ("offset", "offset-low", "offset-high"))
        self.assertNotIn(9300, {c.seed for c in planned["offset"]})
        self.assertRaises(ValueError, arms, "stress")
        self.assertRaises(ValueError, original, "coordination", dynamic=True)

    def test_prior_case_locks(self):
        for plan in PLANS[:-1]:
            data = predictions(plan, include_new=False)
            methods = arms(plan)[:-2]
            expected = {replace(c, policy=p) for c in fixed(plan, methods)
                        for p in expected_policies(plan, c.arm)}
            self.assertEqual(set(data), expected)
            self.assertNotIn("regime", {c.arm for c in data})

    def test_changed_inputs_and_impossible_quiet_difference(self):
        data = predictions("coordination", include_new=False)
        c = next(k for k in data if k.policy == "fixed" and not data[replace(k, policy="standard")]["edits"])
        d = replace(c, policy="standard")
        self.assertEqual(validate_pair(c, data)[2], 0)
        self.assertRaises(ValueError, validate_pair, d, data)
        for field in ("stimuli", "final_relative", "plasma_min", "response_h"):
            changed = {**data, d: {**data[d], field: -1}}
            self.assertRaises(ValueError, validate_pair, c, changed)
