"""Offline tests for the Eurostat subsector-accounts acquisition contract."""
import sys
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from acquire_eurostat_government_subsector_accounts import COUNTRIES, ITEMS, QUERIES, SECTORS, request_url, validate_payload


def payload(dims: dict[str, list[str]]) -> dict:
    dimensions = {name: {"category": {"index": {key: i for i, key in enumerate(keys)}}} for name, keys in dims.items()}
    return {"class": "dataset", "value": {"0": 1.0}, "dimension": dimensions}


class AcquisitionTests(unittest.TestCase):
    def test_annual_query_filters(self) -> None:
        dataset, filters, since, until = QUERIES["annual_mio_eur.json"]
        parsed = parse_qs(urlparse(request_url(dataset, filters, since, until)).query)
        self.assertEqual(dataset, "gov_10a_main")
        self.assertEqual(set(parsed["geo"]), set(COUNTRIES))
        self.assertEqual(len(parsed["geo"]), 27)
        self.assertEqual(parsed["sector"], SECTORS)
        self.assertEqual(set(parsed["na_item"]), set(ITEMS))
        self.assertEqual(parsed["unit"], ["MIO_EUR"])
        self.assertEqual((parsed["sinceTimePeriod"], parsed["untilTimePeriod"]), (["1995"], ["2025"]))

    def test_quarterly_query_is_not_seasonally_adjusted(self) -> None:
        dataset, filters, since, until = QUERIES["quarterly_b9_mio_eur.json"]
        parsed = parse_qs(urlparse(request_url(dataset, filters, since, until)).query)
        self.assertEqual(dataset, "gov_10q_ggnfa")
        self.assertEqual(parsed["s_adj"], ["NSA"])
        self.assertEqual(parsed["na_item"], ["B9"])

    def test_reject_error_payload(self) -> None:
        with self.assertRaises(ValueError):
            validate_payload({"error": "failed"}, {})

    def test_reject_missing_sector(self) -> None:
        filters = QUERIES["annual_pc_gdp.json"][1]
        validate_payload(payload({"geo": COUNTRIES, "sector": SECTORS, "time": ["2025"]}), filters)
        with self.assertRaises(ValueError):
            validate_payload(payload({"geo": COUNTRIES, "sector": SECTORS[:-1], "time": ["2025"]}), filters)

    def test_economy_query_has_no_sector(self) -> None:
        filters = QUERIES["economy_d1_gdp.json"][1]
        self.assertNotIn("sector", filters)
        validate_payload(payload({"geo": COUNTRIES, "na_item": ["B1GQ", "D1"], "time": ["2025"]}), filters)


if __name__ == "__main__":
    unittest.main()
