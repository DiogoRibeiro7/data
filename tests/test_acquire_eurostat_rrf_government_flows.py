"""Offline tests for the Eurostat RRF acquisition contract."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from acquire_eurostat_rrf_government_flows import REQUIRED_GEO, TABLES, request_url, validate_payload


def payload(geo, units, times):
    idx = lambda xs: {"category": {"index": {x: i for i, x in enumerate(xs)}}}  # noqa: E731
    return {"class": "dataset", "value": {"0": 1.0}, "dimension": {"geo": idx(geo), "unit": idx(units), "time": idx(times)}}


class AcquisitionTests(unittest.TestCase):
    def test_urls(self) -> None:
        self.assertEqual(TABLES, ("gov_rrf_fa", "gov_rrf_use"))
        for t in TABLES:
            self.assertTrue(request_url(t).endswith(f"/data/{t}?lang=EN"), "every country and dimension kept")

    def test_validation(self) -> None:
        geo = sorted(REQUIRED_GEO | {"DE"})
        validate_payload(payload(geo, ["MIO_EUR", "PC_ALLOC"], ["2021", "2025"]))
        with self.assertRaises(ValueError):
            validate_payload({"error": "x"})
        with self.assertRaises(ValueError):
            validate_payload(payload([g for g in geo if g != "HR"], ["PC_ALLOC"], ["2021"]))
        with self.assertRaises(ValueError):
            validate_payload(payload(geo, ["MIO_EUR"], ["2021"]))
        with self.assertRaises(ValueError):
            validate_payload(payload(geo, ["PC_ALLOC"], ["2022"]))


if __name__ == "__main__":
    unittest.main()
