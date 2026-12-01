"""Offline tests for the OECD household distribution and sector debt acquisition contract."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from acquire_oecd_household_distribution_sector_debt import AREAS, DASH_MEASURES, QUERIES, request_url, validate_rows


class AcquisitionTests(unittest.TestCase):
    def test_queries_cover_the_euro_area_members_and_the_us(self) -> None:
        self.assertEqual(len(AREAS), 18)
        self.assertIn("USA", AREAS)
        flow, key = QUERIES["financial_dashboard.csv"]
        parts = key.split(".")
        self.assertEqual(parts[0], "A")
        self.assertEqual(parts[1].split("+"), AREAS)
        self.assertEqual(parts[2].split("+"), DASH_MEASURES)
        self.assertTrue(request_url(flow, key).endswith("format=csvfilewithlabels"))

    def test_quintile_query_sets_every_dimension_but_time(self) -> None:
        _, key = QUERIES["income_by_quintile.csv"]
        self.assertEqual(len(key.split(".")), 14)  # time is not part of the key

    def test_validation(self) -> None:
        good = [{"REF_AREA": "USA", "MEASURE": m} for m in DASH_MEASURES]
        validate_rows(good, "financial_dashboard.csv")
        with self.assertRaises(ValueError):
            validate_rows([], "wealth_distribution.csv")
        with self.assertRaises(ValueError):
            validate_rows([{"REF_AREA": "FRA", "MEASURE": m} for m in DASH_MEASURES], "financial_dashboard.csv")
        with self.assertRaises(ValueError):
            validate_rows(good[:-1], "financial_dashboard.csv")
        with self.assertRaises(ValueError):
            validate_rows([{"REF_AREA": "USA", "TRANSACTION": "B6G"}], "income_by_quintile.csv")


if __name__ == "__main__":
    unittest.main()
