import importlib.util
import unittest

import numpy as np
import pandas as pd

from experiments.alignment import alignment, batches, ranks, split_dates


class DataChecks(unittest.TestCase):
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
