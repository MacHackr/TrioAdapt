from unittest import TestCase
from unittest.mock import patch

from coordination_runner import identical_until_decision, split
from prefix import HEADER


class CoordinationRunnerTests(TestCase):
    def test_pre_action_inputs(self):
        def row(t):
            return b",".join(str(t*100+j).encode() for j in range(22))
        ordinary = [HEADER, row(0), row(1), row(2)]
        different = ordinary[:3] + [b"new"]
        with self.assertRaises(ValueError):
            identical_until_decision(ordinary, different, [])
        events = [[0, 98, 0], [1, 100, 2]]
        identical_until_decision(ordinary, different, events)
        for i in range(22):
            action = row(1).split(b",")
            action[i] = b"changed"
            candidate = [HEADER, row(0), b",".join(action), b"changed"]
            if i == 3 or i >= 13:
                identical_until_decision(ordinary, candidate, events)
            else:
                self.assertRaises(ValueError, identical_until_decision, ordinary, candidate, events)
        candidate[1] = b"changed"
        self.assertRaises(ValueError, identical_until_decision, ordinary, candidate, events)

    @patch("coordination_runner.LENGTH", 1)
    def test_exact_framing(self):
        group = [HEADER+b"values\n"]*4
        self.assertEqual(split(b"".join(group)), group)
        for bad in (group[:-1], group+[group[0]], group+[b"\n"], [b"warning"]+group):
            self.assertRaises(ValueError, split, b"".join(bad))
