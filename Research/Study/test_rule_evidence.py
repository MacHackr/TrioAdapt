"""TA-25c. Exercise playback and an independent full launch on a small responsive plant."""
from dataclasses import replace
from unittest import TestCase

from metrics import Case, DAY, LENGTH, START
from review_bounds import Day, GRID, STANDARD, trace
from rule_build import digest
from rule_evidence import complete, equivalent, fingerprint, path, selected


def represent(daily, events):
    row = dict(coverage=100, plasma_coverage=100, rescues=0, stimuli="same",
               edits=sum(e in ("up", "down") for e in events))
    for label in ("up", "down", "blocked", "stable", "inadequate", "limit"):
        row["reviews_"+label] = events.count(label)
    for i, d in enumerate(daily):
        for label, amount in (("tbr70", d.low), ("tbr54", d.very), ("tir", DAY-d.low-d.high)):
            row[f"d{i+1}_{label}"] = amount*100/DAY
    for label in ("tbr70", "tbr54", "tir"):
        row[label] = sum(row[f"d{i+1}_{label}"] for i in range(6))/6
        row["plasma_"+label] = row[label]
    return row


def launch(rule):
    """Derive each next day from the current profile, without requesting archived outcomes."""
    daily, events, blocks = [], [], [digest(b"start")]
    position, previous = 0, -2
    for i in range(6):
        # A profile change can alter both the next decision and whether the dead time is active.
        low = max(0, (1, 11, 2, 12, 3, 5)[i] + 2*position)
        very = min(low, (0, 2, 1, 3, 0, 0)[i])
        high = (72, 1, 73, 0, 74, 0)[i] - min(position, 0)
        daily.append(Day(low, very, high))
        blocks.append(digest(repr((i, position, daily[-1])).encode()))
        if i == 5:
            break
        if rule is None:
            events.append("none")
            continue
        a, b, c, d = rule
        change = -1 if low >= a or very >= b else (1 if high >= c and low <= d else 0)
        if change == 0:
            events.append("stable")
        elif i-previous < 2:
            events.append("blocked")
        else:
            previous = i
            position += change
            events.append("down" if change < 0 else "up")
    policy = "standard" if rule else "fixed"
    source = rule.key if rule and rule != STANDARD else policy
    return path(Case("adapt", 3, 4101, "up", policy), source, represent(daily, events), blocks)


class RuleEvidenceTests(TestCase):
    def setUp(self):
        self.initial = [launch(STANDARD), launch(None)]

    def test_compare_every_reused_history_with_an_independent_restart(self):
        result, extra = complete(self.initial, launch)
        self.assertEqual(len(result), 81)
        self.assertGreater(len(extra), 0)
        self.assertEqual(len(extra), len({e.daily.actions for e in extra}))
        for rule, (item, decisions) in result.items():
            direct = launch(rule)
            self.assertEqual(decisions, direct.daily)
            self.assertEqual(item.blocks, direct.blocks)
            self.assertEqual(item.effects, direct.effects)

    def test_reject_earlier_difference(self):
        a, b = self.initial
        for bad in (replace(a, blocks=(digest(b"changed"), *a.blocks[1:])),
                    replace(a, case=replace(a.case, seed=4102)),
                    replace(a, row=dict(a.row, stimuli="other"))):
            self.assertRaises(ValueError, equivalent, bad, b)
        self.assertRaises(ValueError, complete, self.initial, lambda _: a)
        self.assertRaises(ValueError, complete, self.initial[::-1], launch)

    def test_partial_path_is_not_reused(self):
        selected_path, evidence = selected(self.initial, GRID[0])
        self.assertIsNone(selected_path)
        self.assertFalse(evidence.complete)
        self.assertEqual(evidence.actions, "+")

    def test_event_and_profile_scale_are_recomputed_at_each_boundary(self):
        daily = trace((Day(0, 0, 100),)*6, STANDARD)
        rows = [b"step,review,scale"]
        tenths = 10
        for step in range(LENGTH):
            label = "none"
            if step > START and step % DAY == 0:
                label = daily.events[(step-START)//DAY-1]
                tenths += int(label == "up")
            rows.append(f"{step},{label},{tenths/10}".encode())
        blob = b"\n".join(rows)+b"\n"
        self.assertEqual(len(fingerprint(blob, daily)), 7)
        for old, new in ((b"up", b"none"), (b"1.2", b"1.1"), (b"blocked", b"stable")):
            self.assertRaises(ValueError, fingerprint, blob.replace(old, new, 1), daily)
        self.assertRaises(ValueError, fingerprint, b"\n".join(rows[:-1]), daily)
