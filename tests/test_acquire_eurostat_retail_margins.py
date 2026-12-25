"""Offline tests for the Eurostat acquisition contract of the retail and food margins snapshot."""
import sys
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from acquire_eurostat_retail_margins import (
    ACTIVITIES_2008,
    ACTIVITIES_2021,
    GEOS,
    QUERIES,
    request_url,
    validate_payload,
)


def payload(dims: dict[str, list[str]]) -> dict:
    dimension = {name: {"category": {"index": {key: i for i, key in enumerate(keys)}}} for name, keys in dims.items()}
    return {"class": "dataset", "value": {"0": 1.0}, "dimension": dimension}


class AcquisitionTests(unittest.TestCase):
    def test_queries_select_the_seven_areas_and_their_first_year(self) -> None:
        first = {"sbs_ovw_act": "2021", "sbs_na_dt_r2": "2008"}
        for dataset, query, _, since, _ in QUERIES.values():
            parsed = parse_qs(urlparse(request_url(dataset, query, since)).query)
            self.assertEqual(parsed["geo"], GEOS)
            self.assertEqual(parsed["sinceTimePeriod"], [first[dataset]])
            self.assertEqual(parsed["format"], ["JSON"])

    def test_both_tables_cover_food_retail_and_the_older_table_only_trade(self) -> None:
        self.assertIn("G4711", ACTIVITIES_2021)
        self.assertIn("G4711", ACTIVITIES_2008)
        self.assertIn("B-S_X_O_S94", ACTIVITIES_2021)
        self.assertTrue(all(code.startswith("G") for code in ACTIVITIES_2008))

    def test_reject_error_payload(self) -> None:
        with self.assertRaises(ValueError):
            validate_payload({"error": "failed"}, "sbs_ovw_act", {}, "2024")

    def test_reject_missing_code_country_or_year(self) -> None:
        good = {"geo": GEOS, "nace_r2": ["G4711"], "time": ["2023", "2024"]}
        required = {"nace_r2": {"G4711"}}
        validate_payload(payload(good), "sbs_ovw_act", required, "2024")
        with self.assertRaises(ValueError):
            validate_payload(payload({**good, "nace_r2": ["G47"]}), "sbs_ovw_act", required, "2024")
        with self.assertRaises(ValueError):
            validate_payload(payload({**good, "geo": ["PT", "ES"]}), "sbs_ovw_act", required, "2024")
        with self.assertRaises(ValueError):
            validate_payload(payload({**good, "time": ["2023"]}), "sbs_ovw_act", required, "2024")


if __name__ == "__main__":
    unittest.main()
