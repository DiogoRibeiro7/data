"""Offline tests for the Comext acquisition contract of wine and footwear exports."""
import sys
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from acquire_eurostat_comext_wine_footwear import (INDICATORS, PARTNERS, PRODUCTS, REPORTERS, request_url,
                                                   validate_payload)


def payload(**override: list[str]) -> dict:
    dims = {"reporter": REPORTERS, "partner": PARTNERS, "product": PRODUCTS, "indicators": INDICATORS,
            "flow": ["2"], "time": ["2024", "2025"], **override}
    dimension = {name: {"category": {"index": {key: i for i, key in enumerate(keys)}}} for name, keys in dims.items()}
    return {"class": "dataset", "value": {"0": 1.0}, "dimension": dimension}


class AcquisitionTests(unittest.TestCase):
    def test_query_selects_exports_of_both_products(self) -> None:
        parsed = parse_qs(urlparse(request_url()).query)
        self.assertEqual(parsed["reporter"], REPORTERS)
        self.assertEqual(parsed["product"], ["220421", "6403"])
        self.assertEqual(parsed["flow"], ["2"])
        self.assertEqual(parsed["freq"], ["A"])
        self.assertEqual(parsed["sinceTimePeriod"], ["2000"])
        self.assertIn("/comext/dissemination/", request_url())

    def test_accepts_complete_payload(self) -> None:
        validate_payload(payload())

    def test_rejects_error_missing_codes_imports_or_year(self) -> None:
        with self.assertRaises(ValueError):
            validate_payload({"error": "failed"})
        with self.assertRaises(ValueError):
            validate_payload(payload(product=["220421"]))
        with self.assertRaises(ValueError):
            validate_payload(payload(flow=["1", "2"]))
        with self.assertRaises(ValueError):
            validate_payload(payload(time=["2024"]))


if __name__ == "__main__":
    unittest.main()
