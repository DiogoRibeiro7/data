"""Offline tests for the time-series aggregates acquisition."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from acquire_time_series_aggregates import FRED_SERIES, sources, validate


class TimeSeriesAggregatesTests(unittest.TestCase):
    def test_sources(self) -> None:
        us = sources("us")
        self.assertEqual(len(us), len(FRED_SERIES) + 1)
        self.assertTrue(all(url.startswith("https://") for url in us.values()))
        self.assertEqual(list(sources("england")), ["LiveTable104.ods"])
        with self.assertRaises(ValueError):
            sources("eu")

    def test_validate(self) -> None:
        series = "observation_date,GDP\n" + "".join(f"19{y}-01-01,{y}\n" for y in range(10, 40))
        validate("GDP.csv", series.encode())
        validate("dfa.zip", b"PK\x03\x04rest")
        for name, raw in (
            ("GDP.csv", b"<!DOCTYPE html><html>Error</html>"),
            ("GDP.csv", b"observation_date,GDP\n1947-01-01,243.1\n"),
            ("dfa.zip", b"<html>not found</html>"),
        ):
            with self.assertRaises(ValueError):
                validate(name, raw)


if __name__ == "__main__":
    unittest.main()
