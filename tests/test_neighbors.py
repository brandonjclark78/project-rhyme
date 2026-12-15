import unittest

import numpy as np

from experiments.deciles import START, predict
from experiments.neighbor_counts import COUNTS, estimates


class NeighborCounts(unittest.TestCase):
    def test_same_as_six_standalone_searches(self):
        rng = np.random.default_rng(91)
        t = 110
        prices = rng.uniform(80, 105, (t+1, 20))
        features = rng.normal(size=(t-START+1, 20, 32))
        features /= np.linalg.norm(features, axis=2, keepdims=True)
        result = estimates(features, prices)
        self.assertEqual(tuple(result), (5, 10, 30, 100, 500, 1000))
        for k in COUNTS:
            with self.subTest(k=k):
                np.testing.assert_array_equal(result[k], predict(t, features, prices, k)[0])

    def test_ties_and_ineligible_matches(self):
        bank = np.tile([1., 0.], (8, 2, 1))
        # Only the first three dates have completed five-session outcomes.
        # Make ALL unfinished matches look better than any completed one.
        bank[:3] = [0., 1.]
        close = np.ones((START+8, 2))
        close[-3:] = [[2, 3], [4, 5], [6, 7]]
        out = estimates(bank, close, (1, 3, 6))
        for k, expected in [(1, 1), (3, 2), (6, 3.5)]:
            np.testing.assert_array_equal(out[k], [expected, expected])
        for k in (0, 7):
            with self.assertRaises(ValueError):
                estimates(bank, close, (k,))
