import unittest
import numpy as np
import pandas as pd

from experiments.holdout import COUNTS, SYMBOLS, forecasts, query_rows, valid_charts
from experiments.neighbor_counts import estimates


class HoldoutChecks(unittest.TestCase):
    def test_no_prior_names(self):
        prior = set("AAPL GOOG IBM MSFT AMZN BA CAT CSCO CVX DIS GE HD INTC JNJ "
                    "JPM KO MCD NKE PEP PG UNH V WMT XOM".split())
        self.assertEqual(len(set(SYMBOLS)), 50)
        self.assertFalse(set(SYMBOLS) & prior)
        self.assertEqual(COUNTS, (100, 1000))

    def test_window_after_anomaly(self):
        bars = np.ones(100, dtype=[("close","f8"), ("volume","f8")])
        bars["volume"][40] = 0
        np.testing.assert_array_equal(np.flatnonzero(~valid_charts(bars))+38, np.arange(40,60))
        bars["close"][40] = np.nan
        np.testing.assert_array_equal(np.flatnonzero(~valid_charts(bars))+38, np.arange(40,79))

    def test_boundary_and_missing_records(self):
        rng = np.random.default_rng(31)
        z = rng.normal(size=(52,50,20))
        z /= np.linalg.norm(z, axis=2, keepdims=True)
        price = rng.uniform(15,30,size=(90,50))
        z[-5] = z[-1]  # intentionally perfect matches with unfinished outcomes
        expected = estimates(z, price, COUNTS)
        current = forecasts(z, price)
        for k in COUNTS:
            np.testing.assert_allclose(current[k], expected[k])
        z[12,7] = np.nan
        price[41,11] = np.nan
        actual = forecasts(z, price)
        # Construct eligible rows one at a time using the full exchange calendar.
        pool = [(t,j) for t in range(38,85) for j in range(50)
                if np.isfinite(z[t-38,j]).all() and np.isfinite(price[t:t+6,j]).all()]
        for i in [0, 13, 49]:
            ranked = sorted(pool, key=lambda p: -np.dot(z[p[0]-38,p[1]], z[-1,i]))
            for k in COUNTS:
                result = np.mean([price[t+5,j]/price[t,j]-1 for t,j in ranked[:k]])
                self.assertAlmostEqual(actual[k][i], result)

    def test_short_week_and_year_boundary(self):
        days = pd.bdate_range("2008-01-01","2012-01-13").difference(
            pd.DatetimeIndex(["2009-01-01", "2009-04-10"]))
        queries = days[query_rows(days)]
        self.assertIn(pd.Timestamp("2009-04-09"),queries)
        self.assertEqual(set(queries.year),{2009,2010,2011})

