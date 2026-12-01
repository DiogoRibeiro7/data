"""Offline tests for the Eurostat income, consumption and wealth acquisition contract."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from acquire_eurostat_income_consumption_wealth import DATASETS, request_url, validate_payload


def payload(geo, times):
    dims = {"geo": {"category": {"index": {g: i for i, g in enumerate(geo)}}}, "time": {"category": {"index": {t: i for i, t in enumerate(times)}}}}
    return {"class": "dataset", "value": {"0": 1.0}, "dimension": dims}


class AcquisitionTests(unittest.TestCase):
    def test_urls(self) -> None:
        self.assertEqual(set(DATASETS.values()), {"icw_sr_10", "icw_res_01"})
        self.assertTrue(request_url("icw_sr_10").endswith("/icw_sr_10?lang=EN"))

    def test_validation(self) -> None:
        validate_payload(payload(["EA", "DE"], ["2010", "2015", "2020"]))
        with self.assertRaises(ValueError):
            validate_payload({"error": "x"})
        with self.assertRaises(ValueError):
            validate_payload(payload(["DE"], ["2010", "2015", "2020"]))
        with self.assertRaises(ValueError):
            validate_payload(payload(["EA"], ["2015", "2020"]))


if __name__ == "__main__":
    unittest.main()
