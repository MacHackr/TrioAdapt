from copy import deepcopy
import csv
from unittest import TestCase

from analyze import RESULTS
from inference import check_row
from metrics import Case, DAY, LENGTH, START
from notice_audit import aggregate, divergence, events, handoff


def models(limit):
    return {direction: dict(weights=[0]*44, intercept=0, threshold=limit) for direction in ("up", "down")}


def reference():
    return [dict(step=i, cgm=120, plasma=120., scale=1., rescue=0., review="none",
                 peripheral=1., hepatic=1., absorption=1., grams=0., reported=0., noise=0.)
            for i in range(LENGTH)]


class NoticeAuditTests(TestCase):
    def test_lead_forecast_cannot_read_the_final_six_hours(self):
        class BeforeOnly(list):
            def __getitem__(self, x):
                if x != slice(None, 216):
                    raise AssertionError("Future data requested")
                return super().__getitem__(x)
        tape = BeforeOnly([120]*216 + [45]*72)
        for policy in ("daily", "unlocked", "spaced", "notice"):
            self.assertFalse(handoff(models(1), policy, 1, False, tape)[0]["forecast"])
        self.assertEqual(handoff(models(1), "late", 1, True, tape)[1], "omitted")
        self.assertEqual(handoff(models(1), "late", 1, False, list(tape))[1], "short")
        self.assertEqual(handoff(models(1), "notice", 1, False, list(tape))[1], "omitted")

    def test_omissions_do_not_change_the_lock_or_profile(self):
        rows = reference()
        for row in rows[START:]:
            row["cgm"] = 65
        signal = []
        for day in range(1, 6):
            prior, invitation = handoff(models(1), "notice", day, False, [65]*DAY)
            signal.append(dict(reservation=prior, invitation=invitation, potential="down", actual="none"))
        case = Case("combined", 3, 4101, "down", "notice")
        records = events(models(1), case, rows, signal)
        counts = aggregate(records)
        self.assertEqual(counts["invited"], 0)
        self.assertEqual(counts["missed_down"], 5)
        self.assertEqual(counts["locks"], 0)
        changed = deepcopy(rows)
        changed[START+DAY]["scale"] = .9
        self.assertEqual(divergence(rows, changed, records), 24)
        self.assertRaises(ValueError, divergence, rows, rows, records)
        changed[START+DAY-1]["plasma"] += 1
        self.assertRaises(ValueError, divergence, rows, changed, records)
        signal[2]["reservation"]["forecast"] = 0  # must be a bool, not a numerically equal integer
        self.assertRaises(ValueError, events, models(1), case, rows, signal)

    def test_old_arms_and_unlogged_invitation_counts_still_fail_closed(self):
        source = RESULTS/"TA07/coordination-combined-constant-current-memory.csv"
        with source.open(newline="") as stream:
            row = next(r for r in csv.DictReader(stream) if r["policy"] == "standard" and r["reviews_blocked"] == "0")
        check_row(row)
        with self.assertRaises(ValueError):
            check_row(row, offered=5)
        for rule in ("notice", "late", "daily", "unlocked"):
            new = {**row, "policy": rule}
            with self.assertRaises(ValueError):
                check_row(new)
            for wrong in (True, 4, 6, 5.0):
                with self.assertRaises(ValueError):
                    check_row(new, offered=wrong)
            check_row(new, offered=5)

    def test_a_synthetic_forecast_cannot_create_an_extra_edit(self):
        daily = reference()
        fixed = deepcopy(daily)
        fixed[START+DAY*2]["plasma"] += .25
        self.assertRaises(ValueError, divergence, fixed, daily, [dict(day=d, missed=0) for d in range(1, 6)])
        self.assertRaises(ValueError, aggregate, [])
