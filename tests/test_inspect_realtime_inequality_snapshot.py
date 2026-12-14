"""Offline tests for pinned Realtime Inequality structural evidence."""

from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from scripts.inspect_realtime_inequality_snapshot import (
    ORIGIN, coverage, read_pinned, shape, unique_object,
)


class RealtimeSnapshotTests(unittest.TestCase):
    def test_pins_reject_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "raw").mkdir()
            file = root / "raw/metadata.json"
            raw = b'{"a":1}'
            file.write_bytes(raw)
            item = {"path": "raw/metadata.json", "url": ORIGIN + "metadata.json",
                    "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
            self.assertEqual(read_pinned(item, root), raw)
            file.write_bytes(b'{"a":2}')
            with self.assertRaises(ValueError):
                read_pinned(item, root)

    def test_duplicate_json_keys(self) -> None:
        with self.assertRaises(ValueError):
            json.loads('{"a":1,"a":2}', object_pairs_hook=unique_object)

    def test_unknown_nested_schema_is_not_approval(self) -> None:
        value = {"data": {"wealth": {"1976-01": [987654321]}}}
        self.assertEqual(coverage(value)["status"], "schema-mapping-required")
        self.assertNotIn("987654321", json.dumps(shape(value)))

    def test_wealth_records(self) -> None:
        columns = ["year", "month", "unit", "group", "wealth"]
        rows = [
            [1976, 1, "Adults", "Total", 987654321],
            [1976, 1, "Adults", "Top 0.01%", 123456789],
            [1976, 1, "Adults", "Top 0.01%", 123456789],
            [1976, 2, "Adults", "Bottom 50%", -100],
            [1976, 2, "Adults", "Total", None],
            [1976, 13, "Adults", "Total", 1],
        ]
        for payload in (
            {"data": [dict(zip(columns, row, strict=True)) for row in rows]},
            {"columns": columns, "data": rows},
            {"data": {col: [row[i] for row in rows] for i, col in enumerate(columns)}},
        ):
            with self.subTest(payload_type=type(payload["data"]).__name__):
                report = coverage(payload)
                self.assertEqual(report["status"], "candidate-grain-profiled")
                self.assertEqual(report["expected_months"], 609)
                self.assertEqual(report["diagnostics"]["duplicate_candidate_keys"], 1)
                self.assertEqual(report["diagnostics"]["invalid_periods"], 1)
                self.assertEqual(report["diagnostics"]["missing_wealth"], 1)
                self.assertEqual(report["paired_coverage"][0]["paired_valid_months"], 1)
                self.assertFalse(report["economic_semantics_verified"])
                self.assertNotIn("987654321", json.dumps(report))


if __name__ == "__main__":
    unittest.main()
