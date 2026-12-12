"""Offline tests for the farmland aggregates acquisition."""

import gzip
import hashlib
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from acquire_farmland_aggregates import (
    QUERIES,
    UK_FILES,
    US_COURTS,
    _HashingLines,
    eurostat_url,
    filter_nass,
    keep_landlord_row,
    validate_eurostat,
    validate_signature,
)

HEADER = "SOURCE_DESC\tAGG_LEVEL_DESC\tSHORT_DESC\tDOMAIN_DESC\tVALUE"
OWNED = "CENSUS\tNATIONAL\tAG LAND, OWNED - ACRES\tTOTAL\t(D)"
SIZED = "CENSUS\tNATIONAL\tFARM OPERATIONS - ACRES OPERATED\tAREA OPERATED\t5"
DROPPED = [
    "SURVEY\tNATIONAL\tAG LAND, OWNED - ACRES\tTOTAL\t1",
    "CENSUS\tCOUNTY\tAG LAND, OWNED - ACRES\tTOTAL\t1",
    "CENSUS\tNATIONAL\tCORN - ACRES\tTOTAL\t1",
    "CENSUS\tNATIONAL\tAG LAND, OWNED - ACRES\tAREA OPERATED\t1",
]


class FarmlandAggregatesTests(unittest.TestCase):
    def test_sources(self) -> None:
        for dataset in QUERIES:
            self.assertIn("geo=UK", eurostat_url(dataset))
        self.assertNotIn(2019, US_COURTS)
        self.assertFalse([name for name in UK_FILES if "Record-level" in name], "no record-level file")

    def test_validation(self) -> None:
        validate_eurostat({"class": "dataset", "value": {"0": 1}})
        for bad in ({"error": "x"}, {"class": "dataset", "value": {}}):
            with self.assertRaises(ValueError):
                validate_eurostat(bad)
        validate_signature("a.pdf", b"%PDF-1.7")
        with self.assertRaises(ValueError):
            validate_signature("a.pdf", b"<!doctype html>")

    def test_filter_keeps_national_census_rows_unchanged(self) -> None:
        kept = list(filter_nass([HEADER, *DROPPED, OWNED, SIZED]))
        self.assertEqual(["\t".join(row) for row in kept], [HEADER, OWNED, SIZED])
        with self.assertRaises(ValueError):
            list(filter_nass([HEADER, "CENSUS\tNATIONAL"]))

    def test_landlord_filter_keeps_survey_years_only(self) -> None:
        row = {"SOURCE_DESC": "CENSUS", "AGG_LEVEL_DESC": "NATIONAL", "YEAR": "2024", "DOMAIN_DESC": "LANDLORDS, COMBINED"}
        self.assertTrue(keep_landlord_row(row))
        for change in ({"YEAR": "2022"}, {"AGG_LEVEL_DESC": "REGION : MULTI-STATE"}, {"DOMAIN_DESC": "TOTAL"}):
            self.assertFalse(keep_landlord_row({**row, **change}))

    def test_stream_hash_and_truncation(self) -> None:
        raw = gzip.compress(b"a\nb\n")
        stream = _HashingLines(io.BytesIO(raw))
        self.assertEqual(list(stream), ["a", "b"])
        self.assertEqual(stream.digest.hexdigest(), hashlib.sha256(raw).hexdigest())
        with self.assertRaises(ValueError):
            list(_HashingLines(io.BytesIO(raw[:-9])))


if __name__ == "__main__":
    unittest.main()
