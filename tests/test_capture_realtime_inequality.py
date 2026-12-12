"""Offline tests for Realtime Inequality source evidence."""

from __future__ import annotations

import gzip
import hashlib
import unittest

from scripts.capture_realtime_inequality import candidate_path, inspect_body, public_url


class CaptureRealtimeTests(unittest.TestCase):
    def test_public_url(self) -> None:
        self.assertEqual(public_url("https://example.org/data.csv?token=secret#x"), "https://example.org/data.csv")
        self.assertIsNone(public_url("https://name:secret@example.org/data.csv"))
        self.assertIsNone(public_url("http://example.org/data.csv"))
        self.assertFalse(candidate_path("https://example.org/microfiles/file.csv", "fetch", "text/csv"))

    def test_aggregate_identity(self) -> None:
        raw = (
            b"year,month,unit,group,wealth,population\n"
            b"1976,1,Adults,Total,1000,100\n"
            b"1976,1,Adults,Top 0.01%,100,1\n"
            b"1976,2,Adults,Total,1100,100\n"
        )
        result = inspect_body(raw)
        self.assertEqual(result["sha256"], hashlib.sha256(raw).hexdigest())
        self.assertTrue(result["aggregate_wealth_schema"])
        self.assertTrue(result["has_top_001_percent"])
        self.assertTrue(result["has_total"])
        self.assertEqual(result["first_month"], "1976-01")
        self.assertEqual(result["last_month"], "1976-02")
        self.assertEqual(result["duplicate_period_unit_group_keys"], 0)
        self.assertNotIn("wealth", result.keys())
        compressed = gzip.compress(raw)
        self.assertEqual(inspect_body(compressed)["sha256"], hashlib.sha256(compressed).hexdigest())

    def test_duplicate_and_invalid_period(self) -> None:
        result = inspect_body(
            b"year,month,unit,group,wealth\n1976,1,Adults,Total,100\n"
            b"1976,1,Adults,Total,100\n1976,13,Adults,Total,100\n"
        )
        self.assertEqual(result["duplicate_period_unit_group_keys"], 1)
        self.assertEqual(result["invalid_periods"], 1)

    def test_unknown_format_is_not_aggregate_approval(self) -> None:
        self.assertFalse(inspect_body(b'{"wealth": [1, 2]}')["aggregate_wealth_schema"])
        self.assertFalse(inspect_body(b"date,value\n1976-01,3\n")["aggregate_wealth_schema"])


if __name__ == "__main__":
    unittest.main()
