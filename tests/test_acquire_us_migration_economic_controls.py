"""Offline contracts for economic-control source acquisition."""
import csv
import io
import json
import sys
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from acquire_us_migration_economic_controls import (
    BLS_SERIES, STATE_FIPS, STATE_POSTAL, YEARS, acquire_laus, bls_requests,
    validate_bea, validate_bls_response, validate_fred_response, validate_fhfa,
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


def bls_fixture(series_ids: tuple[str, ...], years: range, *, omit: bool = False,
                array_envelope: bool = False) -> bytes:
    """Construct published annual rows with a monthly distractor."""
    data = [
        {"seriesID": series, "data": [
            {"year": str(year), "period": period, "value": "5"}
            for year in years for period in ("M01", "M13")
        ]}
        for series in series_ids
    ]
    if omit:
        data[0]["data"].pop()
    results = {"series": data}
    return json.dumps({"status": "REQUEST_SUCCEEDED",
                       "Results": [results] if array_envelope else results}).encode()


def fred_fixture(series_ids: tuple[str, ...], *, omit: bool = False) -> bytes:
    """Construct annual published FRED observations."""
    return csv_bytes([["observation_date", *series_ids]] + [
        [f"{year}-01-01", *("5" for _ in series_ids)]
        for year in list(YEARS)[int(omit):]
    ])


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

    def test_bls_request_plan(self) -> None:
        plan = bls_requests()
        self.assertEqual(len(plan), 10)
        self.assertTrue(all(len(ids) <= 25 and len(years) <= 10 for ids, years in plan))
        pairs = [(series, year) for ids, years in plan for series in ids for year in years]
        self.assertEqual(len(pairs), 1122)
        self.assertEqual(set(pairs), {(series, year) for series in BLS_SERIES for year in YEARS})
        self.assertIn("LAUST010000000000003", BLS_SERIES)

    def test_bls_complete_panel(self) -> None:
        ids = BLS_SERIES[:2]
        years = range(2014, 2016)
        for array in (False, True):
            raw = bls_fixture(ids, years, array_envelope=array)
            self.assertEqual(validate_bls_response(raw, ids, years)["validated_annual_observations"], 4)
        with self.assertRaisesRegex(ValueError, "Missing annual LAUS"):
            validate_bls_response(bls_fixture(ids, years, omit=True), ids, years)

    def test_fred_complete_panel(self) -> None:
        ids = tuple(series + "A" for series in BLS_SERIES[:2])
        self.assertEqual(validate_fred_response(fred_fixture(ids), ids)["validated_annual_observations"], 22)
        with self.assertRaisesRegex(ValueError, "Missing annual FRED"):
            validate_fred_response(fred_fixture(ids, omit=True), ids)

    def test_fallback_discards_partial_api_capture(self) -> None:
        ids, years = bls_requests()[0]
        first = bls_fixture(ids, years)

        def fetch_fred(url: str) -> bytes:
            series_ids = tuple(parse_qs(urlparse(url).query)["id"][0].split(","))
            return fred_fixture(series_ids)

        with patch("acquire_us_migration_economic_controls.post_bls",
                   side_effect=[first, OSError("blocked")]), \
             patch("acquire_us_migration_economic_controls.download", side_effect=fetch_fred):
            files, records, channel = acquire_laus()
        self.assertEqual(len(files), 11)
        self.assertTrue(all(name.startswith("fred-") for name in files))
        self.assertEqual(sum(r["validation"]["validated_annual_observations"] for r in records), 1122)
        self.assertIn("FRED", channel["channel"])
        self.assertIn("blocked", channel["api_failure"])

    def test_fhfa_complete_panel(self) -> None:
        self.assertEqual(validate_fhfa(fhfa_fixture())["validated_state_quarters"], 2244)
        with self.assertRaisesRegex(ValueError, "Missing FHFA"):
            validate_fhfa(fhfa_fixture(omit_state=True))

    def test_reject_error_pages(self) -> None:
        with self.assertRaises(ValueError):
            validate_bls_response(b"<html>not data</html>", BLS_SERIES[:1], range(2014, 2015))
        with self.assertRaises(ValueError):
            validate_fred_response(b"<html>not data</html>", (BLS_SERIES[0] + "A",))
        with self.assertRaises(ValueError):
            validate_fhfa(b"<html>not data</html>")
        with self.assertRaises(zipfile.BadZipFile):
            validate_bea(b"<html>not data</html>")


if __name__ == "__main__":
    unittest.main()
