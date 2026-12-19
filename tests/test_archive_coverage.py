import unittest
import numpy as np
from experiments.archive_coverage import percentile
class PercentileTests(unittest.TestCase):
    def test_ties(self):
        self.assertEqual(percentile(np.array([1,2,2,3]),2),.5)
        self.assertEqual(percentile(np.array([1,2,2,3]),1),.125)
