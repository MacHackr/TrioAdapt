from unittest import TestCase

from metrics import DAY
from return_report import SPAN, METRICS, contrast, expand, judgments, measures


def example():
    same = dict(sha256="0"*64, cgm=[100]*(6*DAY), factors=[1.0]*(6*DAY),
                changes=[[0, 2]], rescueCount=1)
    item = dict(control=same["sha256"], prefix="a"*64, changed="b"*64,
                control_ticks=[DAY], trio_ticks=[DAY-1], reset_ticks=[DAY, 2*DAY],
                cgm=[100]*SPAN, zones=[[0, 2]], factors=[1.]*SPAN, uncertainty=[.1, .1])
    return item, same


class Diagnostic(TestCase):
    def test_right_and_left_edges(self):
        item, same = example()
        item["cgm"][1:6] = [53, 54, 69, 70, 180]
        item["cgm"][DAY] = 181
        item["zones"] = [[0, 2], [DAY-1, 0], [DAY, 3]]
        paths = expand(item, same, same)
        one = measures(paths["reset"], DAY)
        five = measures(paths["reset"], SPAN)
        self.assertEqual([one[k] for k in METRICS[:9]], [1425, 15, 5, 0, 1435, 5, 5, 0, 1])
        self.assertEqual(five["high"], 5)
        self.assertEqual(five["model_high"], 4*1440)
        self.assertEqual(five["rescues"], 2)
        self.assertEqual(measures(paths["trio"], DAY)["rescues"], 0)

    def test_intervention_does_not_change_fork_measurement(self):
        for field in ("cgm", "factors", "zones", "uncertainty", "reset_ticks"):
            record, same = example()
            if field == "zones":
                record[field][0][1] = 1
            else:
                record[field][0] += 1
            with self.assertRaises(ValueError):
                expand(record, same, same)

    def test_bad_projection(self):
        for field, value in (("prefix", "xyz"), ("control", "a"*64), ("trio_ticks", [SPAN+DAY]),
                             ("reset_ticks", [DAY, DAY]), ("cgm", [None]*SPAN), ("factors", [True]*SPAN)):
            item, same = example()
            item[field] = value
            with self.assertRaises(ValueError):
                expand(item, same, same)

    def test_sensor_plateau_and_more_rescues(self):
        d = dict.fromkeys(METRICS, 0)
        self.assertEqual(judgments(d)["all_equal"], 1)
        d.update(distance=-.1)
        self.assertEqual(judgments(d)["better"], 0)
        d.update(target=5, high=-5)
        self.assertEqual(judgments(d)["better"], 1)
        d.update(rescues=1)
        flags = judgments(d)
        self.assertEqual((flags["all_ok"], flags["sensor"], flags["plasma"]), (0, 1, 1))
        d.update(model_low54=5)
        self.assertEqual(judgments(d)["plasma"], 0)

    def test_references(self):
        scores = {key: dict.fromkeys(METRICS, x) for key, x in (("reset", 3), ("trio", 5), ("control", 2))}
        self.assertEqual(set(contrast(scores, "trio").values()), {-2})
        self.assertEqual(set(contrast(scores, "control").values()), {1})
        with self.assertRaises(ValueError):
            contrast(scores, "typo")
