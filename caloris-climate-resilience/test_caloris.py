import datetime as dt
import unittest
from caloris import audit, parse_power, quantile, synthetic, usable


class ClimateTests(unittest.TestCase):
    def test_quantile(self):
        self.assertEqual(quantile([1,2,3],.5),2)

    def test_missing(self):
        for value in (-999,None,float("nan"),True,100):
            self.assertFalse(usable(value))

    def test_units(self):
        data = {"properties":{"parameter":{"T2M_MAX":{"20200101":23}}},"parameters":{"T2M_MAX":{"units":"C"}}}
        self.assertEqual(parse_power(data)[dt.date(2020,1,1)],23)
        data["parameters"]["T2M_MAX"]["units"]="K"
        with self.assertRaises(ValueError):
            parse_power(data)

    def test_reference_no_leakage(self):
        series,_,cutoff = synthetic(1)
        a = audit(series,cutoff)
        series[cutoff]=59
        self.assertEqual(a["threshold_c"],audit(series,cutoff)["threshold_c"])

    def test_missing_calendar_day(self):
        series,_,cutoff=synthetic(1)
        day=next(row["date"] for row in audit(series,cutoff)["rows"])
        before=audit(series,cutoff)["missing_or_invalid"]
        del series[dt.date.fromisoformat(day)]
        self.assertEqual(audit(series,cutoff)["missing_or_invalid"],before+1)

    def test_short_reference(self):
        series={dt.date(2020,1,1):20,dt.date(2021,1,1):22}
        self.assertEqual(audit(series,dt.date(2021,1,1))["insufficient_reference"],1)
