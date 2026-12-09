import tempfile
import unittest
from datetime import date
from pathlib import Path
from canasta import ROOT, read_csv, evaluate, synthetic, run, forecast_at

class CanastaTests(unittest.TestCase):
    def test_observed_gaps_are_not_filled(self):
        groups=read_csv(ROOT/'data/sipsa_sample.csv')
        sample=next(iter(groups.values()))
        self.assertEqual(len(sample),4)
        self.assertIsNone(evaluate(sample)['evaluation'])

    def test_forecasts_use_only_past_prices(self):
        series=next(iter(synthetic().values()))
        target=date(2025,1,10)
        past={d:v for d,v in series.items() if d<target}
        self.assertIsNotNone(forecast_at(past,target))
        self.assertEqual(forecast_at(series,target),forecast_at(past,target))

    def test_chronological_windows(self):
        result=run(synthetic(),'synthetic')
        self.assertEqual(len(result['series']),15)
        for item in result['series']:
            e=item['evaluation']
            self.assertLess(e['validation_end'],e['calibration_end'])
            self.assertLess(e['calibration_end'],e['test_start'])

    def test_invalid_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'bad.csv'
            original=(ROOT/'data/sipsa_sample.csv').read_text()
            for invalid in (original.replace(',1842,',',NaN,'), original+original.splitlines()[1]+'\n'):
                path.write_text(invalid)
                with self.assertRaises(ValueError):read_csv(path)
