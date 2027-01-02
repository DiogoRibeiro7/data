"""Offline tests using synthetic aggregate inputs; no respondent records."""
import unittest
from decimal import Decimal as D

from scripts.aggregate_ce_lottery_losses import Interview, aggregate, band, months_in_scope


class TestCE(unittest.TestCase):
    def test_calendar_scope(self) -> None:
        self.assertEqual([months_in_scope(2024, m) for m in range(1, 13)], [0, 1, 2] + [3]*9)
        self.assertEqual([months_in_scope(2025, m) for m in range(1, 5)], [3, 2, 1, 0])

    def test_bands(self) -> None:
        self.assertEqual(band(None), "missing")
        self.assertEqual(band(D(0)), "nonpositive")
        self.assertEqual(band(D(25000)), "25000_to_49999")
        self.assertEqual(band(D(100000)), "100000_plus")

    def test_weighted_denominator_and_zero_expenses(self) -> None:
        population = [Interview(3, D(20000), [D(4)]*45, D(10), 1) for _ in range(20)]
        population.extend(Interview(1, D(20000), [D(12)]*45) for _ in range(10))
        rows = aggregate(population)
        first = next(row for row in rows if row["income_band"] == "0_to_24999" and row["weight"] == "FINLWT21")
        self.assertEqual(D(first["cu_population"]), 30)
        self.assertEqual(D(first["weighted_2024_expenditure_usd"]), 800)
        self.assertEqual(D(first["weighted_annual_income_usd"]), 600000)
        self.assertEqual(first["reporting_interviews"], 20)
        self.assertEqual(len([r for r in rows if r["income_band"] == "all"]), 45)
        self.assertEqual(next(r for r in rows if r["income_band"] == "100000_plus"), {"income_band": "100000_plus", "weight": "suppressed"})
