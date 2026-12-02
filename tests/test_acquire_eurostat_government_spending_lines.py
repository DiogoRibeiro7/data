"""Offline tests for the Eurostat spending-lines acquisition contract."""
import sys
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from acquire_eurostat_government_spending_lines import (
    COFOG_REQUIRED,
    COUNTRIES,
    GDP_REQUIRED,
    GOV_REQUIRED,
    QUERIES,
    request_url,
    validate_payload,
)


def payload(geo, items, times):
    idx = lambda xs: {"category": {"index": {x: i for i, x in enumerate(xs)}}}  # noqa: E731
    return {"class": "dataset", "value": {"0": 1.0}, "dimension": {"geo": idx(geo), "na_item": idx(items), "time": idx(times)}}


class AcquisitionTests(unittest.TestCase):
    def test_urls(self) -> None:
        self.assertEqual(set(QUERIES), {"gov_10q_ggnfa.json", "namq_10_gdp.json", "gov_10a_exp.json"})
        for dataset, filters, _ in QUERIES.values():
            q = parse_qs(urlparse(request_url(dataset, filters)).query)
            self.assertEqual(q["geo"], COUNTRIES)
            self.assertEqual(q["sinceTimePeriod"], ["1995-Q1" if filters["freq"] == "Q" else "1995"])
        cofog = parse_qs(urlparse(request_url(*QUERIES["gov_10a_exp.json"][:2])).query)
        self.assertIn("GF1002", cofog["cofog99"])
        self.assertTrue(COFOG_REQUIRED <= set(cofog["na_item"]))
        gov = parse_qs(urlparse(request_url(*QUERIES["gov_10q_ggnfa.json"][:2])).query)
        self.assertEqual((gov["s_adj"], gov["sector"], gov["unit"]), (["NSA"], ["S13"], ["MIO_EUR"]))
        self.assertTrue(GOV_REQUIRED <= set(gov["na_item"]))
        gdp = parse_qs(urlparse(request_url(*QUERIES["namq_10_gdp.json"][:2])).query)
        self.assertEqual(gdp["unit"], ["CLV20_MEUR", "CP_MEUR"])
        self.assertTrue(GDP_REQUIRED <= set(gdp["na_item"]))

    def test_validation(self) -> None:
        times = ["2008-Q4", "2009-Q1"]
        validate_payload(payload(COUNTRIES, sorted(GOV_REQUIRED), times), GOV_REQUIRED)
        with self.assertRaises(ValueError):
            validate_payload({"error": "x"}, GOV_REQUIRED)
        with self.assertRaises(ValueError):
            validate_payload(payload(COUNTRIES[1:], sorted(GOV_REQUIRED), times), GOV_REQUIRED)
        with self.assertRaises(ValueError):
            validate_payload(payload(COUNTRIES, sorted(GOV_REQUIRED - {"D62PAY"}), times), GOV_REQUIRED)
        with self.assertRaises(ValueError):
            validate_payload(payload(COUNTRIES, sorted(GDP_REQUIRED), ["2010-Q1"]), GDP_REQUIRED)
        annual = payload(COUNTRIES, ["D62"], ["2009"])
        annual["dimension"]["cofog99"] = {"category": {"index": {"GF10": 0, "GF1002": 1}}}
        validate_payload(annual, COFOG_REQUIRED)
        annual["dimension"]["cofog99"] = {"category": {"index": {"GF10": 0}}}
        with self.assertRaises(ValueError):
            validate_payload(annual, COFOG_REQUIRED)


if __name__ == "__main__":
    unittest.main()
