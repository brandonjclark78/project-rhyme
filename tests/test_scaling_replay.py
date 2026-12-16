import unittest

import pandas as pd

from experiments.chart_scaling import VARIANTS, baseline, evaluate


class ScalingReplay(unittest.TestCase):
    def test_identical_forecasts_have_no_effect(self):
        data = pd.read_csv(baseline.OUT/"forecasts.csv",float_precision="round_trip")
        for name in VARIANTS:
            data[name] = data.numeric
        _, summary = evaluate(data)
        rows = summary[summary.model.isin(VARIANTS)]
        self.assertEqual(len(rows),12)
        self.assertTrue((rows.delta==0).all())
