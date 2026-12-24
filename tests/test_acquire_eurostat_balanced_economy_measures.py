"""Offline tests for the Eurostat acquisition contract of the balanced-economy measures."""
import sys
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from acquire_eurostat_balanced_economy_measures import GEOS, QUERIES, request_url, validate_payload


def payload(dims: dict[str, list[str]]) -> dict:
    dimension = {name: {"category": {"index": {key: i for i, key in enumerate(keys)}}} for name, keys in dims.items()}
    return {"class": "dataset", "value": {"0": 1.0}, "dimension": dimension}


class AcquisitionTests(unittest.TestCase):
    def test_every_query_selects_the_three_areas_since_1995(self) -> None:
        for dataset, query, _ in QUERIES.values():
            parsed = parse_qs(urlparse(request_url(dataset, query)).query)
            self.assertEqual(parsed["geo"], GEOS)
            self.assertEqual(parsed["sinceTimePeriod"], ["1995"])
            self.assertEqual(parsed["format"], ["JSON"])

    def test_ppp_query_uses_the_coicop_2018_dataset(self) -> None:
        dataset, query, _ = QUERIES["prc_ppp_ind_1_pt_ie_eu27.json"]
        self.assertEqual(dataset, "prc_ppp_ind_1")
        parsed = parse_qs(urlparse(request_url(dataset, query)).query)
        self.assertEqual(set(parsed["ppp_cat18"]), {"GDP", "A01"})

    def test_reject_error_payload(self) -> None:
        with self.assertRaises(ValueError):
            validate_payload({"error": "failed"}, "nama_10_pe", {})

    def test_reject_missing_code_country_or_year(self) -> None:
        good = {"geo": GEOS, "na_item": ["POP_NC"], "time": ["2024", "2025"]}
        validate_payload(payload(good), "nama_10_pe", {"na_item": {"POP_NC"}})
        with self.assertRaises(ValueError):
            validate_payload(payload({**good, "na_item": ["B1GQ"]}), "nama_10_pe", {"na_item": {"POP_NC"}})
        with self.assertRaises(ValueError):
            validate_payload(payload({**good, "geo": ["PT", "IE"]}), "nama_10_pe", {"na_item": {"POP_NC"}})
        with self.assertRaises(ValueError):
            validate_payload(payload({**good, "time": ["2024"]}), "nama_10_pe", {"na_item": {"POP_NC"}})


if __name__ == "__main__":
    unittest.main()
