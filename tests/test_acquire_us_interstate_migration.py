"""Offline tests for the migration source contracts."""
import csv
import io
import unittest

from scripts.acquire_us_interstate_migration import (
    CENSUS_COLUMNS, STATE_FIPS, YEARS, validate_census, validate_irs,
)


def census_fixture(*, mismatch: bool = False, omit_state: bool = False) -> bytes:
    """Produce a complete artificial state panel; no real results are implied."""
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=sorted(CENSUS_COLUMNS))
    writer.writeheader()
    for fips in sorted(STATE_FIPS):
        if omit_state and fips == "01":
            continue
        row = dict.fromkeys(CENSUS_COLUMNS, "0")
        row.update(SUMLEV="040", STATE=fips, NAME=f"Fixture {fips}",
                   ESTIMATESBASE2020="1000")
        for year in YEARS:
            row[f"POPESTIMATE{year}"] = str(1000 + (year - 2019) * 3)
            row[f"NPOPCHG_{year}"] = "3"
            row[f"BIRTHS{year}"] = "2"
            row[f"DEATHS{year}"] = "1"
            row[f"NATURALCHG{year}"] = "1"
            row[f"DOMESTICMIG{year}"] = "1"
            row[f"INTERNATIONALMIG{year}"] = "1"
        if mismatch and fips == "01":
            row["RESIDUAL2025"] = "1"
        writer.writerow(row)
    return buffer.getvalue().encode()


class AcquisitionContractTests(unittest.TestCase):
    def test_complete_census(self) -> None:
        self.assertEqual(validate_census(census_fixture()), 51)

    def test_component_mismatch(self) -> None:
        with self.assertRaisesRegex(ValueError, "Component mismatch"):
            validate_census(census_fixture(mismatch=True))

    def test_missing_state(self) -> None:
        with self.assertRaisesRegex(ValueError, "50 states and DC"):
            validate_census(census_fixture(omit_state=True))

    def test_irs_schema(self) -> None:
        self.assertEqual(validate_irs(b"y1_statefips,y2_statefips,n1,n2,agi\n01,02,10,20,30\n"), 1)

    def test_reject_html(self) -> None:
        with self.assertRaises(ValueError):
            validate_irs(b"<html>Service unavailable</html>")

    def test_reject_truncated_csv(self) -> None:
        with self.assertRaises(ValueError):
            validate_irs(b"y1_statefips,y2_statefips,n1,n2,agi\n01,02\n")


if __name__ == "__main__":
    unittest.main()
