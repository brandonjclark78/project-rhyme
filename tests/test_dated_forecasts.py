import unittest

import numpy as np
import pandas as pd

from experiments.dated_forecasts import predict, score


class TimingTests(unittest.TestCase):
    def setUp(self):
        self.frame = pd.DataFrame({
            "date": ["2000-01-03", "2000-01-04", "2000-01-10", "2000-01-11"],
            "end": ["2000-01-10", "2000-01-11", "2000-01-18", "2000-01-19"],
            "symbol": ["A","B","A","C"], "return5": [.01,.2,.3,.4]})
        self.z = np.array([[0,1],[1,0],[1,0],[1,0]])
        self.day = "2000-01-10"

    def test_known_at_close_and_unfinished_perfect_match(self):
        p = predict(self.frame, self.z, self.day, 1)
        self.assertEqual(p.matches.iat[0], "2000-01-03:A")
        self.assertAlmostEqual(p.forecast.iat[0], .01)
        self.frame.loc[self.frame.end > self.day, "return5"] = np.nan
        self.z[-1] = [-1,0]
        pd.testing.assert_frame_equal(p, predict(self.frame, self.z, self.day, 1))
        with self.assertRaises(ValueError):
            predict(self.frame, self.z, self.day, 2)

    def test_stable_ties_and_mean(self):
        self.z[:] = [1,0]
        p = predict(self.frame, self.z, "2000-01-11", 2)
        self.assertEqual(p.matches.iat[0], "2000-01-03:A|2000-01-04:B")
        self.assertAlmostEqual(p.forecast.iat[0], .105)

    def test_rank_by_key_with_ties(self):
        f = self.frame.iloc[:3].copy()
        f["date"] = self.day
        f["symbol"] = ["A","B","C"]
        f["forecast"] = [0,0,1]
        self.assertAlmostEqual(score(f, f.iloc[::-1]), np.sqrt(.75))
        f["forecast"] = 0
        with self.assertRaises(ValueError):
            score(f, f)
