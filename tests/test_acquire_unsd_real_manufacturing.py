"""Offline regression checks for the UNSD manufacturing candidate."""
from __future__ import annotations

import csv
import io
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import acquire_unsd_real_manufacturing as acq


def source_page() -> bytes:
    return (
        f"<html><h1>{acq.TITLE}</h1><p>{acq.ITEM}</p>"
        "<p>Last update in UNdata: 2026/03/04</p></html>"
    ).encode()


def csv_fixture() -> bytes:
    stream = io.StringIO(newline="")
    writer = csv.writer(stream)
    writer.writerow(["Country or Area", "Year", "Item", "Value"])
    for country in ("China (mainland)", "United States", "Portugal"):
        for year in range(2000, 2025):
            writer.writerow([country, year, acq.ITEM, "1,234.50"])
    writer.writerow(["China, Hong Kong SAR", 2024, acq.ITEM, "987"])
    writer.writerow(["Bulgaria", 2024, acq.ITEM, ""])
    return stream.getvalue().encode()


def zipped(raw: bytes) -> bytes:
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("UNdata_export.csv", raw)
    return stream.getvalue()


class ManufacturingTests(unittest.TestCase):
    def test_source_metadata(self) -> None:
        self.assertEqual(acq.verify_source_page(source_page()), "2026-03-04")
        for raw in (
            source_page().replace(b"2020", b"2015"),
            source_page().replace(b"2026/03/04", b"unknown"),
            source_page().replace(b"Manufacturing (ISIC D)", b"Mining"),
        ):
            with self.assertRaises(ValueError):
                acq.verify_source_page(raw)

    def test_audit_missingness_and_geography(self) -> None:
        audit = acq.audit_csv(csv_fixture())
        self.assertEqual(audit["coverage"]["CHN"]["observed"], 25)
        self.assertEqual(audit["coverage"]["CHN"]["absent"], 5)
        self.assertEqual(audit["coverage"]["BGR"]["explicit_nulls"], 1)
        self.assertEqual(audit["primary_common_years"], list(range(2000, 2025)))
        self.assertEqual(audit["complete_fixed_eu27_years"], [])
        self.assertEqual(len(acq.TARGETS), 31)

    def test_reject_duplicate_wrong_series_and_insufficient_coverage(self) -> None:
        raw = csv_fixture()
        for bad in (
            raw + b"China (mainland),2024,Manufacturing (ISIC D),5\r\n",
            raw.replace(b"Manufacturing (ISIC D)", b"Mining"),
            raw.replace(b"China (mainland)", b"China, Macao Special Administrative Region"),
        ):
            with self.assertRaises((ValueError,)):
                acq.audit_csv(bad)

    def test_archive_and_numeric_checks(self) -> None:
        raw = csv_fixture()
        self.assertEqual(acq.extract_csv(zipped(raw)), ("UNdata_export.csv", raw))
        self.assertEqual(str(acq.parse_value("1,234.50")), "1234.50")
        self.assertIsNone(acq.parse_value(".."))
        self.assertEqual(acq.parse_value("0"), 0)
        for value in ("NaN", "-1", "1,23"):
            with self.assertRaises(ValueError):
                acq.parse_value(value)
        with self.assertRaises(zipfile.BadZipFile):
            acq.extract_csv(b"not an archive")

    def test_atomic_candidate_and_release_guard(self) -> None:
        raw = csv_fixture()
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "candidate"
            with patch.object(acq, "fetch", side_effect=[
                (source_page(), {}), (zipped(raw), {}),
                (source_page().replace(b"2026/03/04", b"2026/03/05"), {}),
            ]):
                with self.assertRaisesRegex(ValueError, "release changed"):
                    acq.acquire(output)
            self.assertFalse(output.exists())
            with patch.object(acq, "fetch", side_effect=[
                (source_page(), {}), (zipped(raw), {}), (source_page(), {}),
            ]):
                acq.acquire(output)
            self.assertEqual((output / "manufacturing.csv").read_bytes(), raw)
            self.assertTrue((output / "manifest.json").is_file())


if __name__ == "__main__":
    unittest.main()
