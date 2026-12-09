"""Offline contracts for economic-control source acquisition."""
import csv
import io
import sys
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from acquire_us_migration_economic_controls import (
    STATE_FIPS, STATE_POSTAL, YEARS, validate_bea, validate_bls, validate_fhfa,
)


def csv_bytes(rows: list[list[str]]) -> bytes:
    """Encode synthetic rows."""
    buffer = io.StringIO(newline="")
    csv.writer(buffer).writerows(rows)
    return buffer.getvalue().encode()


def bea_fixture(*, omit_state: bool = False) -> bytes:
    """Provide one synthetic RPP ZIP with complete state coverage."""
    states = sorted(STATE_FIPS)[int(omit_state):]
    rows = [["GeoFIPS", "LineCode", "Description", "Unit"] + [str(y) for y in YEARS]]
    rows.extend([[s + "000", "1", "All items", "Index"] + ["100"] * len(YEARS)
                 for s in states])
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("SARPP_STATE_2008_2024.csv", csv_bytes(rows))
    return buffer.getvalue()


def bls_fixture(*, omit_state: bool = False) -> bytes:
    """Generate all annual state observations for the two requested series."""
    lines = ["series_id year period value footnote_codes"]
    for state in sorted(STATE_FIPS)[int(omit_state):]:
        for measure in ("3", "5"):
            for year in YEARS:
                lines.append(f"LAUST{state}000000000000{measure} {year} M13 5")
    return ("\n".join(lines) + "\n").encode()


def fhfa_fixture(*, omit_state: bool = False) -> bytes:
    """Generate a full state-quarter HPI grid."""
    rows = [["State", "Year", "Quarter", "Index", "Standard Error"]]
    rows.extend([[state, str(year), str(quarter), "100", "0.5"]
                 for state in sorted(STATE_POSTAL)[int(omit_state):]
                 for year in YEARS for quarter in range(1, 5)])
    return csv_bytes(rows)


class EconomicControlsTests(unittest.TestCase):
    def test_bea_complete_panel(self) -> None:
        self.assertEqual(validate_bea(bea_fixture())["validated_state_years"], 561)
        with self.assertRaisesRegex(ValueError, "Missing all-items"):
            validate_bea(bea_fixture(omit_state=True))

    def test_bls_complete_panel(self) -> None:
        self.assertEqual(validate_bls(bls_fixture())["validated_annual_observations"], 1122)
        with self.assertRaisesRegex(ValueError, "Missing annual LAUS"):
            validate_bls(bls_fixture(omit_state=True))

    def test_fhfa_complete_panel(self) -> None:
        self.assertEqual(validate_fhfa(fhfa_fixture())["validated_state_quarters"], 2244)
        with self.assertRaisesRegex(ValueError, "Missing FHFA"):
            validate_fhfa(fhfa_fixture(omit_state=True))

    def test_reject_error_pages(self) -> None:
        with self.assertRaises(ValueError):
            validate_bls(b"<html>not data</html>")
        with self.assertRaises(ValueError):
            validate_fhfa(b"<html>not data</html>")
        with self.assertRaises(zipfile.BadZipFile):
            validate_bea(b"<html>not data</html>")


if __name__ == "__main__":
    unittest.main()
