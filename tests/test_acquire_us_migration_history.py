"""Offline tests for historical federal migration source contracts."""
import csv
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from acquire_us_migration_history import (
    CENSUS_HISTORY_YEARS, STATE_FIPS, pair_code, sources,
    validate_bilateral, validate_census_history, validate_gross,
)


def encode_rows(fields: list[str], rows: list[list[str]]) -> bytes:
    """Serialize a small synthetic CSV fixture."""
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(fields)
    writer.writerows(rows)
    return buffer.getvalue().encode()


def census_fixture() -> bytes:
    """Construct a complete synthetic historical state grid."""
    prefixes = ("POPESTIMATE", "BIRTHS", "DEATHS", "NATURALCHG",
                "DOMESTICMIG", "INTERNATIONALMIG", "RESIDUAL")
    fields = ["SUMLEV", "STATE", "NAME"] + [
        f"{prefix}{year}" for year in CENSUS_HISTORY_YEARS for prefix in prefixes
    ]
    rows = [
        ["040", state, state] + ["100", "3", "2", "1", "0", "0", "0"]
        * len(CENSUS_HISTORY_YEARS) for state in sorted(STATE_FIPS)
    ]
    return encode_rows(fields, rows)


class HistoricalAcquisitionTests(unittest.TestCase):
    def test_source_inventory(self) -> None:
        entries = sources()
        self.assertEqual(len(entries), 26)
        self.assertNotIn("stateinflow2324.csv", entries)
        self.assertNotIn("stateoutflow2324.csv", entries)
        self.assertIn("2324inmigall.csv", entries)
        self.assertEqual(pair_code(2015), "1516")
        self.assertEqual(pair_code(2023), "2324")
        with self.assertRaises(ValueError):
            pair_code(2024)

    def test_census(self) -> None:
        self.assertEqual(validate_census_history(census_fixture()), 51)
        with self.assertRaises(ValueError):
            validate_census_history(b"STATE,NAME\n01,Alabama\n")

    def test_bilateral_coverage_and_direction(self) -> None:
        fields = ["y1_statefips", "y2_statefips", "n1", "n2", "agi"]
        rows = [[state, "96", "10", "15", "20"] for state in sorted(STATE_FIPS)]
        raw = encode_rows(fields, rows)
        self.assertEqual(validate_bilateral(raw, "outflow"), 51)
        with self.assertRaises(ValueError):
            validate_bilateral(raw, "inflow")
        with self.assertRaises(ValueError):
            validate_bilateral(encode_rows(fields, rows[:-1]), "outflow")

    def test_gross_totals_and_strata(self) -> None:
        fields = ["STATEFIPS", "AGI_STUB", "TOTAL_N1_0", "TOTAL_N2_0"]
        rows = [[state, band, "10", "15"] for state in sorted(STATE_FIPS)
                for band in ("0", "7")]
        self.assertEqual(validate_gross(encode_rows(fields, rows)), 102)
        with self.assertRaises(ValueError):
            validate_gross(encode_rows(fields, rows + [rows[0]]))
        with self.assertRaises(ValueError):
            validate_gross(encode_rows(fields, rows[2:]))

    def test_gross_rejects_totals_only(self) -> None:
        fields = ["STATEFIPS", "AGI_STUB", "TOTAL_N1_0", "TOTAL_N2_0"]
        rows = [[state, "0", "10", "15"] for state in sorted(STATE_FIPS)]
        with self.assertRaises(ValueError):
            validate_gross(encode_rows(fields, rows))


if __name__ == "__main__":
    unittest.main()
