from __future__ import annotations

import base64
import gzip
import json
from itertools import product
import unittest

from recovery import ARMS, LIMITS, STEPS, check_clock, compare, curves, rolling


class ClockReconstruction(unittest.TestCase):
    def test_exact_cut(self):
        for limit in LIMITS:
            clean = rolling([limit]*58 + [limit+1]*14, limit)
            self.assertEqual((clean["permanent"],clean["first_pass"]), (0,72))
            self.assertEqual(rolling([limit]*57+[limit+1]*15,limit)["permanent"],None)

    def test_rolling_against_individual_windows(self):
        for length, period, limit in product((72,75,211,1440,1728),(7,19,75,107),LIMITS):
            distance = [i%period*22//period if (i//period)%2 else 1 for i in range(length)]
            row = rolling(distance,limit)
            failures = [end for end in range(72,length+1) if
                        sum(v > limit for v in distance[end-72:end]) > 14]
            self.assertEqual(row["violations"],len(failures))
            self.assertEqual(row["last_miss"],max(failures,default=None))
            self.assertEqual(row["first_pass"],next((i for i in range(72,length+1) if i not in failures),None))

    def test_first_pass_followed_by_misses(self):
        x = [0]*72+[18]*72
        row = rolling(x,10)
        self.assertEqual([row[k] for k in ("first_pass","permanent","relapse","restricted")],
                         [72,None,1,144])
        repaired = rolling(x+[0]*58,10)
        self.assertEqual([repaired[k] for k in ("last_miss","permanent","relapse")],
                         [201,202,1])

    def test_rejects_shifted_qualifying_interval(self):
        row = rolling([1]*72,5)
        entry = {k:"" if v is None else str(v) for k,v in row.items()}
        entry.update(begin="0",absolute="1",peak="1")
        self.assertEqual(check_clock(entry,[1]*72,5,0),[72,0,0])
        entry["permanent"] = "72"
        with self.assertRaises(ValueError):
            check_clock(entry,[1]*72,5,0)

    def test_pair_identity_and_missing_sensor(self):
        inputs = {arm:dict(sha256=arm,stimuli="seed") for arm in ARMS}
        pair = [dict(sha256=arm,cgm=[102]*STEPS) for arm in ARMS]
        def blob():
            return base64.b64encode(gzip.compress(json.dumps(pair).encode()))
        self.assertEqual(set(curves(blob(),inputs)),set(ARMS))
        pair.reverse()
        with self.assertRaises(ValueError):
            curves(blob(),inputs)
        pair.reverse()
        pair[1]["cgm"][153] = None
        with self.assertRaises(ValueError):
            curves(blob(),inputs)
        pair[1]["cgm"][153] = 100
        inputs["trio"]["stimuli"] = "changed"
        with self.assertRaises(ValueError):
            curves(blob(),inputs)

    def test_horizon_for_open_outcomes(self):
        record = {"adapt":[[72,0,0]]*16+[[None,None,0]]*16,"trio":[[None,None,0]]*32}
        row = dict(cohort="primary",pairs="32",profiles="8",left="60",right="120",difference="-60",
                   lo="-90",hi="-30",lower="16",higher="0",equal="16")
        self.assertEqual(compare(record,row,1440),[-90,-30])
        with self.assertRaises(ValueError):
            compare(record,row,1728)


if __name__ == "__main__":
    unittest.main()
