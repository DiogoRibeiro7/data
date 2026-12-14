"""Synthetic tests for the pinned Realtime Inequality accounting review."""

from __future__ import annotations

import unittest

from scripts.validate_realtime_inequality_wealth import (
    FRACTIONS, PARTITIONS, UNITS, aggregate, validate,
)


def fixtures(mode: str = "aggregate") -> tuple[dict, dict, dict, set]:
    """Construct exact nested accounting, including negative bottom wealth."""
    periods = {(1978, month) for month in range(1, 13)}
    leaves = {
        "Bottom 50%": -10.0, "Middle 40%": 40.0, "Top 10%-1%": 30.0,
        "Top 1%-0.1%": 20.0, "Top 0.1%-0.01%": 10.0,
        "Top 0.01%-0.001%": 5.0, "Top 0.001%-0.0001%": 2.0,
        "Top 0.0001%-0.00001%": 2.0, "Top 0.00001%": 1.0,
    }
    # Parent totals in bottom-up order.
    wealth = dict(leaves)
    for parent, children in reversed(list(PARTITIONS.items())):
        wealth[parent] = sum(wealth[g] for g in children)
    population, main = [], []
    for year, month in sorted(periods):
        pop_row = {"year": year, "month": month, "deflator": 1.0}
        for index, (unit, column) in enumerate(UNITS.items(), 1):
            total_pop = index * 1_000_000_000
            pop_row[column] = total_pop
            for group, fraction in FRACTIONS.items():
                pop = total_pop * fraction
                total = wealth[group] * 1_000_000_000
                main.append({"year": year, "month": month, "unit": unit,
                             "group": group, "pop": pop, "deflator": 1.0,
                             "wealth": total if mode == "aggregate" else total / pop})
        population.append(pop_row)
    return {"data": main}, {"data": population}, {"data_reference_date": "1978-12-01"}, periods


class WealthAccountingTests(unittest.TestCase):
    def test_identifies_aggregate_and_mean(self) -> None:
        for mode in ("aggregate", "mean"):
            with self.subTest(mode=mode):
                report = validate(*fixtures(mode))
                self.assertTrue(report["accounting_semantics_verified"])
                self.assertEqual(set(report["identified_wealth_encoding"].values()), {mode})
                self.assertEqual(report["grid"]["rows"], 12 * 3 * 16)
                self.assertEqual(report["annual_chart_benchmarks"]["adult_equal_split"]["1978"]["rounded_percent"]["mean_monthly_shares"], 10.0)

    def test_rejects_duplicate_grid(self) -> None:
        main, population, metadata, periods = fixtures()
        main["data"].append(main["data"][0])
        with self.assertRaises(ValueError):
            validate(main, population, metadata, periods)

    def test_population_mismatch_blocks_benchmarks(self) -> None:
        main, population, metadata, periods = fixtures()
        main["data"][0]["pop"] *= 2
        report = validate(main, population, metadata, periods)
        self.assertFalse(report["accounting_semantics_verified"])
        self.assertEqual(report["annual_chart_benchmarks"], {})

    def test_group_discrepancy_keeps_aggregate_ratio_conditional(self) -> None:
        main, population, metadata, periods = fixtures()
        row = next(row for row in main["data"] if row["group"] == "Bottom 50%")
        row["pop"] *= 1.1
        report = validate(main, population, metadata, periods)
        self.assertFalse(report["accounting_semantics_verified"])
        self.assertFalse(report["population_checks_passed"])
        self.assertTrue(report["aggregate_share_arithmetic_verified"])
        self.assertEqual(report["benchmark_status"], "conditional-publisher-labelled-aggregate-share")
        self.assertEqual(report["annual_chart_benchmarks"]["adult_equal_split"]["1978"]["rounded_percent"]["mean_monthly_shares"], 10.0)
        self.assertEqual(report["population_fraction_diagnostics"], [
            {"unit": "adult_equal_split", "group": "Bottom 50%", "months": 1, "above_nominal": 1}
        ])
        self.assertEqual(report["population_partition_diagnostics"], [
            {"unit": "adult_equal_split", "parent": "Total", "months": 1}
        ])

    def test_deflator_discrepancy_blocks_conditional_benchmark(self) -> None:
        main, population, metadata, periods = fixtures()
        main["data"][0]["deflator"] *= 2
        report = validate(main, population, metadata, periods)
        self.assertFalse(report["aggregate_share_arithmetic_verified"])
        self.assertEqual(report["benchmark_status"], "blocked")

    def test_release_discrepancy_blocks_conditional_benchmark(self) -> None:
        main, population, metadata, periods = fixtures()
        metadata["data_reference_date"] = "1978-11-01"
        report = validate(main, population, metadata, periods)
        self.assertFalse(report["aggregate_share_arithmetic_verified"])
        self.assertEqual(report["annual_chart_benchmarks"], {})

    def test_mean_with_group_discrepancy_is_not_approved(self) -> None:
        main, population, metadata, periods = fixtures("mean")
        row = next(row for row in main["data"] if row["group"] == "Bottom 50%")
        row["pop"] *= 1.1
        report = validate(main, population, metadata, periods)
        self.assertFalse(report["accounting_semantics_verified"])
        self.assertFalse(report["aggregate_share_arithmetic_verified"])
        self.assertEqual(report["annual_chart_benchmarks"], {})

    def test_accounting_failure_blocks_benchmarks(self) -> None:
        main, population, metadata, periods = fixtures()
        main["data"][0]["wealth"] *= 2
        report = validate(main, population, metadata, periods)
        self.assertFalse(report["accounting_semantics_verified"])
        self.assertEqual(report["annual_chart_benchmarks"], {})

    def test_wealth_conversion(self) -> None:
        self.assertEqual(aggregate({"wealth": -2, "pop": 20}, "mean"), -40)
        self.assertEqual(aggregate({"wealth": -2, "pop": 20}, "aggregate"), -2)


if __name__ == "__main__":
    unittest.main()
