import unittest
import numpy as np

from experiments.chart_scaling import VARIANTS, scaled


class ScalingTests(unittest.TestCase):
    def setUp(self):
        self.bars = np.ones((40,1),dtype=[(k,"f8") for k in ("open","high","low","close","volume")])
        self.bars["close"][:19] = 5.
        self.bars["volume"][:,0] = np.arange(1,41)
        self.mask = np.zeros((40,1),dtype=bool)
        self.mask[38] = True

    def vector(self,name):
        return scaled(self.bars,self.mask,np.zeros(6),np.ones(6),name)[0]

    def test_moving_average_can_set_upper_limit(self):
        expected = np.zeros((20,6))
        expected[:,4] = np.arange(19,-1,-1)/19
        expected[:,5] = np.arange(20,40)/39
        np.testing.assert_allclose(self.vector("chart"),expected.ravel()/np.linalg.norm(expected),atol=1e-12)

    def test_units_and_future(self):
        before = {k:self.vector(k) for k in VARIANTS}
        self.bars[39] = np.nan
        for key in VARIANTS:
            np.testing.assert_array_equal(before[key],self.vector(key))
        for field in ("open","high","low","close"):
            self.bars[field] *= 3
        self.bars["volume"] *= 10
        np.testing.assert_allclose(before["chart"],self.vector("chart"),atol=1e-12)
        for key in ("volume_only","price_only"):
            self.assertFalse(np.allclose(before[key],self.vector(key)))

    def test_flat_chart(self):
        self.bars["close"] = 1
        x = self.vector("chart").reshape(20,6)
        self.assertTrue((x[:,:5]==0).all())
        self.assertAlmostEqual(np.linalg.norm(x),1.)
