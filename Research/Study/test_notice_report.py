from unittest import TestCase

from inference import Pair
from notice_report import check_limits, contrasts, event, strict
from notice_runner import sources
from metrics import Case


class NoticeReportTests(TestCase):
    def test_calendar_and_primary_designs_are_balanced(self):
        for plan, size in (("primary", 320), ("transfer", 160), ("validation", 80), ("coordination", 80)):
            items = sources(plan)
            self.assertEqual(len(items), size)
            self.assertEqual(len(set(items)), size)
            self.assertTrue(all(c.policy == "standard" for c in items))
        self.assertEqual(len(list(contrasts(False))), 10)
        self.assertEqual(len(list(contrasts(True))), 2)

    def test_directional_gate_does_not_hide_unfavorable_signs(self):
        def row(delta):
            return dict(left=delta, right=0, difference=delta, lo=delta, hi=delta)
        data = {field: row(0) for field in ("tir", "tbr70", "tbr54", "plasma_tbr70", "plasma_tbr54", "rescues")}
        data.update(edits=row(-.25), invited=row(-2))
        good = check_limits(data)
        self.assertTrue(good["passed"] and good["intervals"])
        for field, altered in (("invited", 0), ("edits", 0), ("tir", -1e-12), ("tbr70", 1e-12), ("tbr54", 1e-12)):
            self.assertFalse(check_limits({**data, field: row(altered)})["passed"])
        self.assertEqual(check_limits({**data, "rescues": row(.1)})["increased"], ["rescues"])
        data["tir"]["lo"] = -.1
        self.assertTrue(check_limits(data)["passed"])
        self.assertFalse(check_limits(data)["intervals"])

    def test_missed_edit_is_not_an_improvement_in_assessment_frequency(self):
        clean = dict(missed=0, edits=2, first_divergence_h=None)
        stats = {"invited": {"difference": -2}}
        result = strict([Pair(301, 9201, clean, clean)], stats)
        self.assertTrue(all(result.values()))
        skipped = dict(missed=1, edits=1, first_divergence_h=24)
        assessment = strict([Pair(301, 9201, skipped, clean)], stats)
        self.assertEqual(assessment, dict(fewer_invitations=True, no_missed=False,
                                          unchanged_edits=False, same_history=False))

    def test_logged_invitation_and_action_must_be_consistent(self):
        case = Case("memory", 301, 9201, "down", "notice")
        row = dict(arm="memory", subject="301", seed="9201", scenario="down", policy="notice", option="nominal",
                   day="1", up="0", down="0", insufficient="0", locked="0", forecast="0", invited="0", missed="1",
                   next_rescues="0", next_tir="92", next_tbr70="0", next_tbr54="0", invitation="omitted",
                   potential="down", actual="none")
        self.assertEqual(event(row, case)["missed"], 1)
        for field, wrong in (("invited", "1"), ("missed", "0"), ("actual", "down"), ("arm", "combined")):
            self.assertRaises(ValueError, event, {**row, field: wrong}, case)
