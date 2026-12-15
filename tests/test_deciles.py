"""Run from the repository root with python -m unittest discover -s tests."""
import unittest

import numpy as np
import pandas as pd

from experiments.deciles import START, predict, query_rows, render, spread


class DecileChecks(unittest.TestCase):
    def test_calendar(self):
        dates = pd.bdate_range("2013-01-01", "2017-01-13").difference(
            pd.DatetimeIndex(["2014-07-04"]))
        weeks = dates[query_rows(dates)]
        self.assertIn(pd.Timestamp("2014-07-03"), weeks)
        self.assertEqual(set(weeks.year), {2014, 2015, 2016})

    def test_timing_and_symbol_order(self):
        rng = np.random.default_rng(77)
        t = 170
        z = rng.normal(size=(t-START+1, 20, 64))
        z /= np.linalg.norm(z, axis=-1, keepdims=True)
        x = rng.uniform(99, 102, (t+1, 20))
        # Both dates are perfect matches. The later one is not yet eligible.
        z[-5] = z[-1]
        z[-6] = z[-1][::-1]
        estimate, reverse, firm = predict(t, z, x, k=1)
        np.testing.assert_array_equal(firm.ravel(), np.arange(20)[::-1])
        np.testing.assert_allclose(estimate, (x[-1]/x[-6]-1)[::-1])
        np.testing.assert_allclose(reverse, 1-x[-1]/x[-6])
        with self.assertRaises(ValueError):
            predict(t, z, x, k=(t-START-4)*20+1)

    def test_exact_search_matches_scalar_reference(self):
        rng = np.random.default_rng(9)
        t = 102
        x = rng.uniform(80, 120, (t+1, 20))
        z = rng.normal(size=(t-START+1, 20, 12))
        z /= np.linalg.norm(z, axis=-1, keepdims=True)
        estimate, _, firm = predict(t, z, x)
        for j in (0, 7, 19):
            pairs = [(i, s) for i in range(START, t-4) for s in range(20)]
            pairs.sort(key=lambda pair: -np.dot(z[pair[0]-START, pair[1]], z[-1, j]))
            selected = pairs[:1000]
            np.testing.assert_array_equal(firm[j], [s for i, s in selected])
            expected = np.mean([x[i+5, s]/x[i, s]-1 for i, s in selected])
            self.assertAlmostEqual(estimate[j], expected)

    def test_equal_weighted_spread_in_percentage_points(self):
        gap, hi, lo = spread(np.arange(20), np.arange(20)/1000)
        np.testing.assert_array_equal(hi, [19, 18])
        np.testing.assert_array_equal(lo, [1, 0])
        self.assertAlmostEqual(gap, 1.8)

    def test_flat_prices(self):
        bars = np.ones(39, dtype=[(k, 'f8') for k in ('open','high','low','close','adj_close','volume')])
        self.assertEqual(render(bars).size, (224, 224))
