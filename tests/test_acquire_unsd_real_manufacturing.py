"""Offline regression checks for the UNSD AMA manufacturing candidate."""
from __future__ import annotations

import csv
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import acquire_unsd_real_manufacturing as acq

RELEASE = b'"2026-01-28T00:00:00"'
METADATA = acq.json_bytes({
    "serieCode": 24, "groupId": 202, "serieName": acq.TITLE,
    "unitMeasureType": acq.UNIT,
})


def observation(country: str, code: int, year: int, **overrides: object) -> dict[str, object]:
    """Build a provider-shaped observation."""
    return {
        "countryCode": code, "countryName": country, "fiscalYear": year,
        "serieCode": 24, "serieName": acq.TITLE, "itemId": 12,
        "itemName": acq.ITEM, "unit": acq.UNIT, "observationValue": 1234.5,
        "observationNote": None, **overrides,
    }


def observations() -> list[dict[str, object]]:
    rows = [
        observation(country, code, year)
        for country, code in (("China (mainland)", 156), ("United States", 840), ("Portugal", 620))
        for year in range(2000, 2025)
    ]
    rows.append(observation("Bulgaria", 100, 2024, observationValue=None))
    rows.append(observation("China (mainland)", 156, 2024,
                            itemId=11, itemName="Mining, Manufacturing, Utilities (ISIC C-E)"))
    return rows


def footnotes() -> bytes:
    row = {
        "countryCode": 156, "countryName": "China (mainland)", "fiscalYear": 2000,
        "itemId": 12, "itemName": acq.ITEM, "footnoteText": "Example source note",
        "groupID": 202,
    }
    return acq.json_bytes([row, {**row, "groupID": 201}])


class ManufacturingTests(unittest.TestCase):
    def test_release_and_series_metadata(self) -> None:
        self.assertEqual(acq.verify_release(RELEASE), "2026-01-28T00:00:00")
        acq.verify_series(METADATA)
        for bad in (b'"unknown"', b'null', b'"2026-13-01T00:00:00"'):
            with self.assertRaises(ValueError):
                acq.verify_release(bad)
        for bad in (METADATA.replace(b"2020", b"2015"),
                    METADATA.replace(b"202,", b"201,"),
                    METADATA.replace(b'US$', b'NCU')):
            with self.assertRaises(ValueError):
                acq.verify_series(bad)

    def test_filter_and_audit_missingness_and_geography(self) -> None:
        raw = acq.json_bytes(observations())
        data, rows = acq.manufacturing_csv(raw)
        audit = acq.audit_csv(data)
        self.assertEqual(rows, 77)
        self.assertEqual(audit["source_records"], 76)
        self.assertEqual(audit["coverage"]["CHN"]["observed"], 25)
        self.assertEqual(audit["coverage"]["CHN"]["absent"], 5)
        self.assertEqual(audit["coverage"]["BGR"]["explicit_nulls"], 1)
        self.assertEqual(audit["primary_common_years"], list(range(2000, 2025)))
        self.assertEqual(audit["complete_fixed_eu27_years"], [])
        self.assertEqual(set(acq.M49), set(acq.TARGETS))
        self.assertEqual(len(acq.TARGETS), 31)

    def test_reject_duplicate_wrong_series_and_geography(self) -> None:
        rows = observations()
        for overrides in (
            {"serieCode": 23}, {"unit": "NCU"}, {"itemName": "Mining"},
            {"countryCode": 344}, {"countryName": "China, Hong Kong SAR"},
            {"observationValue": "123"}, {"observationValue": -1},
            {"itemId": 19}, {"fiscalYear": 2025},
        ):
            with self.subTest(overrides=overrides), self.assertRaises(ValueError):
                acq.manufacturing_csv(acq.json_bytes([{**rows[0], **overrides}, *rows[1:]]))
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            acq.manufacturing_csv(acq.json_bytes(rows + [rows[0]]))
        without_china = [row for row in rows if row["countryCode"] != 156]
        with self.assertRaisesRegex(ValueError, "Fewer than 20"):
            acq.audit_csv(acq.manufacturing_csv(acq.json_bytes(without_china))[0])

    def test_decimal_and_footnote_projection(self) -> None:
        raw = acq.json_bytes(observations()).replace(b"1234.5", b"1234.567890123456789")
        data, _ = acq.manufacturing_csv(raw)
        self.assertIn(b"1234.567890123456789", data)
        self.assertIsNone(acq.parse_value(".."))
        self.assertEqual(acq.parse_value("0"), 0)
        for value in ("NaN", "-1", "1,23"):
            with self.assertRaises(ValueError):
                acq.parse_value(value)
        notes, count = acq.manufacturing_footnotes(footnotes())
        self.assertEqual(count, 1)
        self.assertIn(b"Example source note", notes)
        self.assertEqual(len(list(csv.DictReader(io.StringIO(notes.decode())))), 1)

    def test_atomic_candidate_and_release_guard(self) -> None:
        raw = acq.json_bytes(observations())
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "candidate"
            with patch.object(acq, "fetch", side_effect=[
                (RELEASE, {}), (METADATA, {}), (b'"2026-01-29T00:00:00"', {}),
            ]), patch.object(acq, "post", side_effect=[(raw, {}), (footnotes(), {})]):
                with self.assertRaisesRegex(ValueError, "release changed"):
                    acq.acquire(output)
            self.assertFalse(output.exists())
            with patch.object(acq, "fetch", side_effect=[
                (RELEASE, {}), (METADATA, {}), (RELEASE, {}),
            ]), patch.object(acq, "post", side_effect=[(raw, {}), (footnotes(), {})]) as query:
                acq.acquire(output)
            request = json.loads(query.call_args_list[0].args[1])
            self.assertEqual(request["paramCodes"], acq.COUNTRY_CODES)
            self.assertEqual(request["years"], sorted(acq.YEARS))
            self.assertEqual((output / "data-response.json").read_bytes(), raw)
            self.assertEqual((output / "footnotes-response.json").read_bytes(), footnotes())
            manifest = json.loads((output / "manifest.json").read_text())
            self.assertEqual(manifest["manufacturing_footnote_rows"], 1)
            self.assertEqual(manifest["schema_version"], 2)


if __name__ == "__main__":
    unittest.main()
