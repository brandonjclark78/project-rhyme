import importlib.util
import unittest

import numpy as np
import pandas as pd

from experiments.alignment import alignment, batches, ranks, split_dates, training_labels


class DataChecks(unittest.TestCase):
    def test_shuffle_within_training_dates(self):
        df = pd.DataFrame(dict(date=np.repeat(["1998-02-17","1999-02-16","2000-02-15"], 8),
                               rank=np.arange(24), end=np.repeat(["1998-02-24","1999-02-23","2000-02-22"], 8)))
        original = training_labels(df)
        changed = training_labels(df, 101)
        np.testing.assert_array_equal(changed, training_labels(df, 101))
        np.testing.assert_array_equal(original, np.arange(24))
        for start in (0, 8):
            part = slice(start, start+8)
            np.testing.assert_array_equal(sorted(changed[part]), original[part])
            self.assertFalse(np.array_equal(changed[part], original[part]))
        np.testing.assert_array_equal(changed[16:], original[16:])
        np.testing.assert_array_equal(df["rank"], original)

    def test_tied_ranks(self):
        np.testing.assert_allclose(ranks([4, 5, 5, 6]), [0, .5, .5, 1])
        with self.assertRaises(ValueError):
            ranks([4, np.nan])

    def test_temporal_boundaries(self):
        dates = pd.bdate_range("1992-10-01", "2000-12-31")
        times = list(split_dates(dates))
        self.assertEqual(len(times), 32)
        self.assertLess(dates[times[27]+5], pd.Timestamp("2000-01-01"))
        self.assertEqual(dates[times[28]].year, 2000)

    def test_monthly_preserves_quarters_and_validation(self):
        dates = pd.bdate_range("1992-10-01", "2000-12-31")
        monthly = list(split_dates(dates, monthly=True))
        quarterly = list(split_dates(dates))
        self.assertEqual(len(monthly), 88)
        self.assertTrue(set(quarterly).issubset(monthly))
        self.assertEqual(monthly[84:], quarterly[28:])
        self.assertEqual(list(dates[monthly[:84]].to_period("M")),
                         list(pd.period_range("1993-01", "1999-12", freq="M")))
        self.assertTrue(all(dates[i+5].year == dates[i].year for i in monthly))

    def test_exactly_one_pass(self):
        ids = np.arange(1121)
        groups = batches(ids, 42)
        np.testing.assert_array_equal(np.sort(np.concatenate(groups)), ids)
        self.assertTrue(all(1 < len(g) <= 32 for g in groups))


@unittest.skipUnless(importlib.util.find_spec("torch"), "requires PyTorch")
class LossChecks(unittest.TestCase):
    def test_self_exclusion(self):
        import torch
        self.assertAlmostEqual(float(alignment(torch.eye(2), torch.tensor([0.,1.]))),0)

    def test_loss_and_gradient(self):
        import torch
        u = torch.tensor([0., .1, .9, 1.], dtype=torch.float64)
        z = torch.tensor([[1.,0.],[1.,.1],[.1,1.],[0.,1.]], dtype=torch.float64, requires_grad=True)
        loss = alignment(z,u)
        self.assertLess(float(loss.detach()),float(alignment(z[[0,2,1,3]],u).detach()))
        self.assertTrue(torch.autograd.gradcheck(lambda v: alignment(v,u), (z,)))
        self.assertTrue(torch.isfinite(torch.autograd.grad(loss,z)[0]).all())
