import unittest
import numpy as np
import pandas as pd
from experiments.weekly_score import METHODS, correlations, historical, nearest, outcomes, summarize, weeks


class WeeklyChecks(unittest.TestCase):
    def test_holiday_week(self):
        days = pd.to_datetime(["2001-04-11","2001-04-12","2001-04-16"])
        self.assertEqual(weeks(days).tolist(), [1])

    def test_cutoff_does_not_compress_gaps(self):
        close = np.arange(1.,15.).reshape(-1,1)
        dates = np.arange(len(close))
        names = np.zeros(len(close),dtype=int)
        ids, values = historical(8,dates,names,close)
        self.assertEqual(ids.tolist(),[0,1,2,3])
        close[9:] = np.nan
        other, after = historical(8,dates,names,close)
        np.testing.assert_array_equal(ids,other)
        np.testing.assert_array_equal(values,after)
        self.assertTrue(np.isnan(outcomes(close)[8,0]))
        close[2] = np.nan
        self.assertEqual(historical(8,dates,names,close)[0].tolist(),[3])

    def test_identical_scores_use_input_order(self):
        vectors = np.ones((5,2))
        self.assertEqual(nearest(vectors,[4],np.arange(4),2).tolist(),[[0,1]])
        with self.assertRaises(ValueError):
            nearest(vectors,[4],np.arange(4),5)

    def test_common_rows_and_constant(self):
        p = pd.DataFrame({name:np.arange(41.) for name in METHODS})
        p["actual"] = -p.real
        p.loc[0,"actual"] = np.nan
        self.assertAlmostEqual(correlations(p)[0]["real"],-1)
        p["original"] = 1.
        self.assertEqual(correlations(p)[1],"undefined correlation")
        p.loc[1,"actual"] = np.nan
        self.assertEqual(correlations(p)[1],"fewer than 40 outcomes")

    def test_paired_constant_difference(self):
        s = pd.DataFrame({name:[0.,.2,.4,.6,.8] for name in METHODS})
        s["date"] = ["2001-01-05","2001-02-02","2002-02-01","2003-02-07","2003-02-14"]
        s["reason"] = ""
        s["real"] += .1
        summary, periods = summarize(s)
        np.testing.assert_allclose(summary.iloc[0][["real_minus","lower","upper"]].astype(float),.1)
        self.assertEqual(periods.weeks.tolist(),[2,3,1,4,2,3])
