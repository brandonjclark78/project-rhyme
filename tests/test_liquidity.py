import unittest

import numpy as np
import pandas as pd

from experiments.liquidity import measures, quintile, analyze, MODELS


class LiquidityChecks(unittest.TestCase):
    def test_twenty_days(self):
        close = np.full(21,10.)
        close[0] = 5.
        a,d = measures(close,np.full(20,100.))
        self.assertAlmostEqual(a,50.)
        self.assertEqual(d,1000.)

    def test_midpoint_and_ties(self):
        x = pd.Series([1]*8)
        self.assertEqual(quintile(x,x).tolist(),[1,1,2,3,3,4,5,5])

    def test_directions_and_missing_outcomes(self):
        x = np.arange(50)
        df = pd.DataFrame(dict(date="2001-01-05",amihud=x,dollars=x,actual=(x//10)*(x%10),
                               **{name:x for name in MODELS}))
        rows = []
        for i,day in enumerate(pd.date_range("2001-01-05",periods=143,freq="7D")):
            part = df.assign(date=str(day.date()))
            if i==0:
                part.loc[:1,"actual"] = np.nan
            rows.append(part)
        summary = analyze(pd.concat(rows,ignore_index=True))["summary"]
        self.assertTrue((summary.weeks==142).all())
        self.assertTrue((summary["empty"]==1).all())
        self.assertEqual(summary.iloc[0].hard_minus_easy,52*4*8)
        self.assertEqual(summary.iloc[-1].hard_minus_easy,-52*4*8)
