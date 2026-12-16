import unittest

import numpy as np
import pandas as pd

from experiments.beyond_reversal import VISION, combine, partial, summarize


class ReversalTests(unittest.TestCase):
    def test_adjustment_and_redundancy(self):
        r = np.arange(6.)
        x = np.array([2.,4.,0.,1.,5.,3.])
        self.assertAlmostEqual(partial(x,5*r-2*x+1,r),-1.)
        with self.assertRaises(ValueError):
            partial(2*r+7,x,r)

    def test_ties_and_missing_outcome(self):
        data = pd.DataFrame({m:[2,1,1,4] for m in VISION})
        data["reversal"] = [1,2,3,4]
        data["actual"] = [1,np.nan,3,4]
        expected = combine(data)
        np.testing.assert_allclose(expected.real,[2,1.75,2.25,4])
        data["actual"] = 0
        pd.testing.assert_frame_equal(expected,combine(data))

    def test_paired_draws(self):
        rows = pd.DataFrame([dict(date=f"2001-01-0{i}",model=m,partial=i/10+(m=="real")*.05,
                                  blend_gain=0.,overlap=.2) for i in range(1,6) for m in VISION])
        x = summarize(rows)
        row = x[(x.metric=="partial") & (x.comparison=="real_minus_mean_shuffle")]
        np.testing.assert_allclose(row[["mean","lower","upper"]],.05)
