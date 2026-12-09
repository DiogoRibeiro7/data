"""Offline checks for candidate WDI acquisition."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlparse

from scripts.acquire_wdi_gdp_resilience import (
    COUNTRIES, EUROPEAN_PARADOX_COUNTRIES, EUROPEAN_PARADOX_INDICATORS,
    INDICATORS, PROFILES, acquire, parse_page, validate_rows,
)


def row(year: int = 2020, value: float | None = 1.0) -> dict:
    return {"countryiso3code": "PRT", "date": str(year),
            "indicator": {"id": "GDP"}, "value": value}


class TestWdiCandidate(unittest.TestCase):
    def test_page(self) -> None:
        header = {"page": 1, "pages": 1, "total": 1}
        self.assertEqual(parse_page(json.dumps([header, [row()]]).encode(), 1),
                         (header, [row()]))

    def test_error_envelope(self) -> None:
        with self.assertRaises(ValueError):
            parse_page(b'[{"message": "error"}]', 1)

    def test_wrong_page(self) -> None:
        with self.assertRaises(ValueError):
            parse_page(b'[{"page": 2, "pages": 2}, []]', 1)

    def test_null_and_absent_are_distinct(self) -> None:
        result = validate_rows([row(), row(2021, None)], "GDP",
                               ("PRT",), 2020, 2022)
        self.assertEqual(result["explicit_nulls"], 1)
        self.assertEqual(result["absent_cells"], 1)
        self.assertEqual(result["complete_years"], [2020])

    def test_duplicate_rejected(self) -> None:
        with self.assertRaises(ValueError):
            validate_rows([row(), row()], "GDP", ("PRT",), 2020, 2020)

    def test_invalid_value_rejected(self) -> None:
        with self.assertRaises(ValueError):
            validate_rows([row(value=float("nan"))], "GDP", ("PRT",), 2020, 2020)

    def test_wrong_indicator_rejected(self) -> None:
        with self.assertRaises(ValueError):
            validate_rows([row()], "OTHER", ("PRT",), 2020, 2020)

    def test_wrong_country_rejected(self) -> None:
        with self.assertRaises(ValueError):
            validate_rows([row()], "GDP", ("ESP",), 2020, 2020)


class TestWdiProfiles(unittest.TestCase):
    def test_existing_profile_is_unchanged(self) -> None:
        self.assertEqual(PROFILES["gdp-resilience"], (COUNTRIES, INDICATORS))

    def test_european_paradox_requests_only_missing_series(self) -> None:
        self.assertTrue({"USA", "CHN", "PRT", "EUU", "GBR", "JPN"} <=
                        set(EUROPEAN_PARADOX_COUNTRIES))
        self.assertEqual(len(EUROPEAN_PARADOX_COUNTRIES), 32)
        self.assertNotIn("SP.POP.TOTL", EUROPEAN_PARADOX_INDICATORS)
        self.assertNotIn("SL.GDP.PCAP.EM.KD", EUROPEAN_PARADOX_INDICATORS)
        self.assertTrue(set(INDICATORS).isdisjoint(EUROPEAN_PARADOX_INDICATORS))

    def test_unknown_profile_refused_before_network(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "candidate"
            with patch("scripts.acquire_wdi_gdp_resilience.request") as request:
                with self.assertRaises(ValueError):
                    acquire(output, 2019, 2019, profile="unknown")
                request.assert_not_called()
            self.assertFalse(output.exists())

    def test_profile_manifest_records_vintage_and_exact_files(self) -> None:
        def response(url: str) -> bytes:
            path = urlparse(url).path
            indicator = path.rsplit("/", 1)[-1]
            if path.startswith("/v2/indicator/"):
                return json.dumps([{}, [{"id": indicator, "source": {"id": "2"}}]]).encode()
            rows = [
                {"countryiso3code": country, "date": "2019",
                 "indicator": {"id": indicator}, "value": 1.0}
                for country in EUROPEAN_PARADOX_COUNTRIES
            ]
            return json.dumps([{
                "page": 1, "pages": 1, "total": len(rows),
                "sourceid": "2", "lastupdated": "2026-11-11",
            }, rows]).encode()

        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "candidate"
            with patch("scripts.acquire_wdi_gdp_resilience.request", side_effect=response):
                acquire(output, 2019, 2019, profile="european-paradox")
            manifest = json.loads((output / "manifest.json").read_text())
            self.assertEqual(manifest["profile"], "european-paradox")
            self.assertTrue(manifest["reuse_vintage_matches"])
            self.assertEqual(len(manifest["files"]), 2 * len(EUROPEAN_PARADOX_INDICATORS))
            self.assertEqual(set(manifest["coverage"]), set(EUROPEAN_PARADOX_INDICATORS))
            self.assertTrue(all(
                item["complete_years"] == [2019]
                for item in manifest["coverage"].values()
            ))
