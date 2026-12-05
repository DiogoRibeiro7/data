"""Tests for recording the provider's release stamp of stored files."""

from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "source_vintage.py"
SPEC = importlib.util.spec_from_file_location("source_vintage", SCRIPT)
assert SPEC and SPEC.loader
vintage = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = vintage
SPEC.loader.exec_module(vintage)

METADATA = """schema_version: 1
id: example
files:
- path: raw/eurostat.json
  role: raw
  sha256: aaa
  notes: 'JSON-stat response.'
- path: raw/worldbank.json
  role: raw
  sha256: bbb
- path: raw/table.csv
  role: raw
  sha256: ccc
lineage: []
"""


class SourceVintageTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.dataset = Path(self._tmp.name) / "example"
        raw = self.dataset / "raw"
        raw.mkdir(parents=True)
        (raw / "eurostat.json").write_text(
            json.dumps({"version": "2.0", "class": "dataset", "id": ["geo"], "updated": "2026-12-02T23:00:00+0100"}),
            encoding="utf-8",
        )
        (raw / "worldbank.json").write_text(
            json.dumps([{"page": 1, "pages": 1, "lastupdated": "2026-11-11"}, []]), encoding="utf-8"
        )
        (raw / "table.csv").write_text("a,b\n1,2\n", encoding="utf-8")
        (self.dataset / "metadata.yaml").write_text(METADATA, encoding="utf-8")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_reads_jsonstat_and_world_bank_stamps_only(self) -> None:
        self.assertEqual(vintage.read_stamp(self.dataset / "raw/eurostat.json"), "2026-12-02T23:00:00+0100")
        self.assertEqual(vintage.read_stamp(self.dataset / "raw/worldbank.json"), "2026-11-11")
        self.assertIsNone(vintage.read_stamp(self.dataset / "raw/table.csv"))

    def test_write_inserts_after_the_hash_and_changes_nothing_else(self) -> None:
        changes = vintage.plan(self.dataset)
        self.assertEqual(set(changes), {"raw/eurostat.json", "raw/worldbank.json"})
        before = yaml.safe_load((self.dataset / "metadata.yaml").read_text(encoding="utf-8"))
        vintage.write(self.dataset, changes)
        text = (self.dataset / "metadata.yaml").read_text(encoding="utf-8")
        after = yaml.safe_load(text)
        stamps = {entry["path"]: entry.get("source_updated") for entry in after["files"]}
        self.assertEqual(
            stamps,
            {"raw/eurostat.json": "2026-12-02T23:00:00+0100", "raw/worldbank.json": "2026-11-11", "raw/table.csv": None},
        )
        for entry in after["files"]:
            entry.pop("source_updated", None)
        self.assertEqual(after, before)
        self.assertIn("  sha256: aaa\n  source_updated: '2026-12-02T23:00:00+0100'\n", text)
        self.assertEqual(vintage.plan(self.dataset), {})

    def test_write_keeps_the_stamps_of_unchanged_files(self) -> None:
        vintage.write(self.dataset, vintage.plan(self.dataset))
        (self.dataset / "raw/eurostat.json").write_text(
            json.dumps({"version": "2.0", "class": "dataset", "id": ["geo"], "updated": "2026-12-04T11:00:00+0100"}),
            encoding="utf-8",
        )
        changes = vintage.plan(self.dataset)
        self.assertEqual(set(changes), {"raw/eurostat.json"})
        vintage.write(self.dataset, changes)
        after = yaml.safe_load((self.dataset / "metadata.yaml").read_text(encoding="utf-8"))
        stamps = {entry["path"]: entry.get("source_updated") for entry in after["files"]}
        self.assertEqual(stamps["raw/eurostat.json"], "2026-12-04T11:00:00+0100")
        self.assertEqual(stamps["raw/worldbank.json"], "2026-11-11")

    def test_impossible_calendar_stamps_are_not_read(self) -> None:
        for stamp in ("2026-02-30", "2026-13-01", "2026-11-11T24:00:00", "2026-11-11T10:00:00+2500"):
            (self.dataset / "raw/worldbank.json").write_text(
                json.dumps([{"page": 1, "pages": 1, "lastupdated": stamp}, []]), encoding="utf-8"
            )
            self.assertIsNone(vintage.read_stamp(self.dataset / "raw/worldbank.json"), stamp)

    def test_check_fails_until_stamps_are_recorded(self) -> None:
        root = Path(self._tmp.name)
        (root / "datasets").mkdir()
        self.dataset.rename(root / "datasets" / "example")
        args = ["--root", str(root), "--dataset", "example"]
        self.assertEqual(vintage.main([*args, "--check"]), 1)
        self.assertEqual(vintage.main([*args, "--write"]), 0)
        self.assertEqual(vintage.main([*args, "--check"]), 0)


if __name__ == "__main__":
    unittest.main()
