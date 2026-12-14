"""Offline tests of the Backblaze Drive Stats reduction on synthetic zips.

The real zips (about 35 GB) are not stored here; the workflow
build-backblaze-drive-lifetimes.yml reduces them and checks the stored files.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import reduce_backblaze_drive_stats as bb

OLD_HEADER = "date,serial_number,model,capacity_bytes,failure,smart_1_normalized,smart_1_raw,smart_9_normalized,smart_9_raw"
NEW_HEADER = (
    "date,serial_number,model,capacity_bytes,failure,datacenter,cluster_id,vault_id,pod_id,pod_slot_num,"
    "is_legacy_format,smart_1_normalized,smart_1_raw,smart_9_normalized,smart_9_raw,smart_12_raw"
)


def old_row(day: str, serial: str, model: str, cap: str, fail: str, poh: str) -> str:
    return f"{day},{serial},{model},{cap},{fail},100,0,98,{poh}"


def new_row(day: str, serial: str, model: str, cap: str, fail: str, poh: str) -> str:
    return f"{day},{serial},{model},{cap},{fail},phx1,0,1001,7,12,False,100,0,97,{poh},4"


def make_zip(path: Path, days: dict[str, list[str]], header: str, folder: str, crlf: bool = False, bom: bool = False,
             cr_days: tuple[str, ...] = ()) -> None:
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for day, rows in days.items():
            end = "\r" if day in cr_days else "\r\n" if crlf else "\n"
            text = ("﻿" if bom else "") + header + end + end.join(rows) + end
            archive.writestr(f"{folder}/{day}.csv", text)
            archive.writestr(f"__MACOSX/{folder}/._{day}.csv", "junk")
        archive.writestr(f"{folder}/", "")


class ReductionTest(unittest.TestCase):
    def setUp(self) -> None:
        self.saved = bb.ZIPS
        bb.ZIPS = ("data_2013.zip", "data_2014.zip")
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.zips = self.root / "zips"
        self.zips.mkdir()
        make_zip(
            self.zips / "data_2013.zip",
            {
                "2013-04-11": [
                    old_row("2013-04-11", "A1", "ST4000DM000", "4000787030016", "0", "1200"),
                    old_row("2013-04-11", "B2", "Hitachi HDS5C3030ALA630", "-1", "0", ""),
                    old_row("2013-04-11", "C3", "WDC WD30EFRX", "3000592982016", "0", "50"),
                ],
                "2013-04-10": [
                    old_row("2013-04-10", "A1", "ST4000DM000", "4000787030016", "0", "1176"),
                    old_row("2013-04-10", "B2", "Hitachi HDS5C3030ALA630", "3000592982016", "0", "8000"),
                ],
                "2013-04-13": [
                    old_row("2013-04-13", "A1", "ST4000DM000", "4000787030016", "0", "1248"),
                    old_row("2013-04-13", "A1", "ST4000DM000", "4000787030016", "0", "1248"),
                    old_row("2013-04-13", "C3", "WDC WD30EFRX", "3000592982016", "1", "98"),
                    "2013-04-13,,ST4000DM000,4000787030016,0,100,0,98,1",
                    "2013-04-13,D4",
                ],
            },
            OLD_HEADER,
            "2013",
            cr_days=("2013-04-11",),
        )
        make_zip(
            self.zips / "data_2014.zip",
            {
                "2014-01-01": [
                    new_row("2014-01-01", "A1", "ST4000DM000", "4000787030016", "0", "7000"),
                    new_row("2014-01-01", "B2", "HGST HDS5C3030ALA630", "3000592982016", "0", "14000"),
                    new_row("2014-01-01", "C3", "WDC WD30EFRX", "3000592982016", "0", "120"),
                    new_row("2014-01-01", "E5", "ST8000DM002", "8001563222016", "1", "nan"),
                ],
            },
            NEW_HEADER,
            "data_2014",
            crlf=True,
            bom=True,
        )

    def tearDown(self) -> None:
        bb.ZIPS = self.saved
        self.tmp.cleanup()

    def reduce_all(self, inventory: dict | None = None) -> Path:
        partials = self.root / "partials"
        for name in bb.ZIPS:
            bb.reduce_zip(self.zips / name, partials, inventory or {})
        return partials

    def build(self, output: str = "built", inventory: dict | None = None, require_pins: bool = False) -> Path:
        out = self.root / output
        bb.combine(self.reduce_all(inventory), out, inventory or {}, require_pins)
        return out

    def rows(self, out: Path) -> dict[str, dict[str, str]]:
        found = {}
        for path in sorted(out.glob("drive_lifetimes_*.csv")):
            with path.open(encoding="utf-8", newline="") as handle:
                for row in csv.DictReader(handle):
                    found[row["serial_number"]] = row
        return found

    def test_drives_are_reduced_across_zips(self) -> None:
        out = self.build()
        rows = self.rows(out)
        self.assertEqual(sorted(rows), ["A1", "B2", "C3", "E5"])
        a1 = rows["A1"]
        self.assertEqual((a1["first_date"], a1["last_date"], a1["days_observed"]), ("2013-04-10", "2014-01-01", "4"))
        self.assertEqual((a1["poh_first"], a1["poh_first_date"], a1["poh_last"], a1["poh_last_date"]),
                         ("1176", "2013-04-10", "7000", "2014-01-01"))
        self.assertEqual(a1["failure_date"], "")
        b2 = rows["B2"]
        self.assertEqual(b2["model"], "HGST HDS5C3030ALA630")
        self.assertEqual(b2["models_seen"], "Hitachi HDS5C3030ALA630|HGST HDS5C3030ALA630")
        self.assertEqual(b2["capacity_bytes"], "3000592982016")
        self.assertEqual((b2["poh_first"], b2["poh_last"]), ("8000", "14000"))
        c3 = rows["C3"]
        self.assertEqual((c3["failure_date"], c3["failure_rows"], c3["last_date"]), ("2013-04-13", "1", "2014-01-01"))
        e5 = rows["E5"]
        self.assertEqual((e5["failure_date"], e5["poh_first"], e5["poh_first_date"]), ("2014-01-01", "", ""))
        self.assertEqual(sorted(p.name for p in out.glob("drive_lifetimes_*.csv")),
                         ["drive_lifetimes_2013.csv", "drive_lifetimes_2014.csv"])

    def test_profile_and_daily_counts(self) -> None:
        out = self.build()
        profile = json.loads((out / bb.PROFILE).read_text(encoding="utf-8"))
        totals = profile["totals"]
        self.assertEqual(totals["missing_days"][:3], ["2013-04-12", "2013-04-14", "2013-04-15"])
        self.assertEqual(totals["drives"], 4)
        self.assertEqual(totals["drives_failed"], 2)
        self.assertEqual(totals["drives_seen_after_failure"], 1)
        self.assertEqual(totals["drives_with_model_change"], 1)
        self.assertEqual(totals["duplicate_rows"], 1)
        first = profile["zips"][0]
        self.assertEqual(first["skipped_rows"], {"no_serial": 1, "short_row": 1})
        self.assertEqual(first["daily_files"], 3)
        self.assertEqual(len(profile["headers"]), 2)
        with (out / bb.DAILY).open(encoding="utf-8", newline="") as handle:
            daily = list(csv.DictReader(handle))
        self.assertEqual([(d["date"], d["drives"], d["failures"]) for d in daily],
                         [("2013-04-10", "2", "0"), ("2013-04-11", "3", "0"), ("2013-04-13", "2", "1"),
                          ("2014-01-01", "4", "1")])

    def test_same_zips_give_same_bytes_and_comparison_detects_change(self) -> None:
        first = self.build("one")
        observed = json.loads((first / "inventory-observed.json").read_text(encoding="utf-8"))
        inventory = {item["name"]: item for item in observed["zips"]}
        second = self.build("two", inventory, require_pins=True)
        self.assertEqual(bb.compare(second, first), [])
        (first / bb.DAILY).write_text("date,drives,failures\n", encoding="utf-8")
        self.assertEqual(bb.compare(second, first), [bb.DAILY])

    def test_pins_are_checked(self) -> None:
        path = self.zips / "data_2013.zip"
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        good = {"data_2013.zip": {"name": "data_2013.zip", "bytes": path.stat().st_size, "sha256": digest}}
        self.assertTrue(bb.reduce_zip(path, self.root / "p", good)["pinned"])
        bad = {"data_2013.zip": {"name": "data_2013.zip", "bytes": path.stat().st_size, "sha256": "0" * 64}}
        with self.assertRaises(bb.PinError):
            bb.reduce_zip(path, self.root / "p", bad)
        with self.assertRaises(bb.PinError):
            self.build("unpinned", require_pins=True)

    def test_command_line(self) -> None:
        bb.ZIPS = self.saved
        self.assertEqual(len(bb.ZIPS), 45)
        self.assertEqual(bb.ZIPS[3], "data_Q1_2016.zip")
        self.assertEqual(bb.ZIPS[-1], "data_Q2_2026.zip")
        self.assertEqual(bb.url_for("data_Q4_2025.zip"),
                         "https://f001.backblazeb2.com/file/Backblaze-Hard-Drive-Data/data_Q4_2025.zip")
        with self.assertRaises(KeyError):
            bb.url_for("data_Q3_2026.zip")


if __name__ == "__main__":
    unittest.main()
