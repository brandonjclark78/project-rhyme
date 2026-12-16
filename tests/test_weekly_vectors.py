import unittest
import pandas as pd
from experiments.weekly_vectors import eligible


class ChartEligibility(unittest.TestCase):
    def test_calendar_and_cutoff(self):
        bars = pd.DataFrame(1., index=range(45), columns="open high low close volume".split())
        bars.loc[39, "close"] = float("nan")
        self.assertEqual(eligible(bars).nonzero()[0].tolist(), [38])
        bars.loc[19, "volume"] = 0
        self.assertFalse(eligible(bars).any())
        bars.loc[19, "volume"] = 1
        bars.loc[18, "volume"] = 0
        self.assertTrue(eligible(bars)[38])
