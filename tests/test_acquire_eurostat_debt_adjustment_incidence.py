"""Offline tests for the Eurostat debt-adjustment incidence acquisition contract."""
import sys
import unittest
from pathlib import Path
from urllib.parse import parse_qsl, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from acquire_eurostat_debt_adjustment_incidence import QUERIES, REQUIRED_GEO, request_url, validate_payload

GEO = sorted(REQUIRED_GEO | {"EU27_2020", "DE"})


def payload(geo, times):
    dims = {"geo": {"category": {"index": {g: i for i, g in enumerate(geo)}}}, "time": {"category": {"index": {t: i for i, t in enumerate(times)}}}}
    return {"class": "dataset", "value": {"0": 1.0}, "dimension": dims}


class AcquisitionTests(unittest.TestCase):
    def test_queries(self) -> None:
        self.assertEqual(len(QUERIES), 9)
        for filename, (dataset, filters) in QUERIES.items():
            self.assertEqual(filename, dataset + ".json")
            url = urlparse(request_url(dataset, filters))
            self.assertTrue(url.path.endswith("/" + dataset))
            params = parse_qsl(url.query)
            self.assertIn(("lang", "EN"), params)
            self.assertNotIn("geo", [k for k, _ in params], "every country is kept")

    def test_repeated_filters_survive(self) -> None:
        dataset, filters = QUERIES["lfsa_urgaed.json"]
        ages = [v for k, v in parse_qsl(urlparse(request_url(dataset, filters)).query) if k == "age"]
        self.assertEqual(ages, ["Y15-24", "Y25-64", "Y15-74", "Y20-64"])

    def test_validation(self) -> None:
        validate_payload(payload(GEO, ["2007", "2008", "2013"]))
        with self.assertRaises(ValueError):
            validate_payload({"error": "x"})
        with self.assertRaises(ValueError):
            validate_payload(payload([g for g in GEO if g != "IS"], ["2008", "2013"]))
        with self.assertRaises(ValueError):
            validate_payload(payload(GEO, ["2008", "2012"]))


if __name__ == "__main__":
    unittest.main()
