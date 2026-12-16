import unittest

import numpy as np
import pandas as pd

from experiments.numeric import FIELDS, representation, sharpe, spread


class NumericChecks(unittest.TestCase):
    def test_coordinates_and_cutoff(self):
        bars = np.zeros((40,1),dtype=[(k,"f8") for k in FIELDS if k!="ma20"])
        for i,name in enumerate(bars.dtype.names):
            bars[name][:,0] = np.arange(40)+i+1
        mask = np.zeros((40,1),dtype=bool)
        mask[38] = True
        mean, sd = np.arange(6),np.arange(1,7)
        expected = []
        for t in range(19,39):
            expected.extend((np.array([t+1,t+2,t+3,t+4,t+4-9.5,t+5])-mean)/sd)
        bars["close"][39] = np.nan
        np.testing.assert_allclose(representation(bars,mask,mean,sd)[0],
                                   expected/np.linalg.norm(expected))

    def test_decile_and_tie(self):
        df = pd.DataFrame(dict(symbol=[str(i).zfill(2) for i in range(45)],
                               numeric=np.zeros(45),actual=np.arange(45)))
        self.assertEqual(spread(df.iloc[::-1],"numeric"),-40)
        self.assertEqual(spread(df.iloc[:44],"numeric"),-40)

    def test_annualization(self):
        self.assertAlmostEqual(sharpe(np.array([1.,2.,3.])),2*np.sqrt(52))
