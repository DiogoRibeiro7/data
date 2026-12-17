"""Offline tests of the Backblaze SMART landmark extraction on synthetic zips.

The real zips are not stored here; the workflow build-backblaze-smart-landmarks.yml
downloads the two landmark zips, extracts the landmark days and checks the stored files.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import io
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_backblaze_smart_landmarks as bl  # noqa: E402

HEADER = (
    "date,serial_number,model,capacity_bytes,failure,datacenter,cluster_id,vault_id,pod_id,pod_slot_num,"
    "is_legacy_format,smart_1_normalized,smart_1_raw,smart_5_raw,smart_9_raw,smart_188_raw,smart_197_raw"
)


def make_zip(path: Path, days: dict[str, list[str]], header: str = HEADER, crlf: bool = False) -> None:
    end = "\r\n" if crlf else "\n"
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for day, rows in days.items():
            archive.writestr(f"data_Q1_2024/{day}.csv", "\ufeff" + header + end + end.join(rows) + end)
            archive.writestr(f"__MACOSX/data_Q1_2024/._{day}.csv", "junk")


def pin(path: Path, name: str) -> dict[str, dict[str, object]]:
    data = path.read_bytes()
    return {name: {"name": name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}}


def read_snapshot(path: Path) -> list[dict[str, str]]:
    return list(csv.DictReader(io.StringIO(gzip.decompress(path.read_bytes()).decode("utf-8"))))


class LandmarkTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.zip = self.dir / "data_Q1_2024.zip"
        make_zip(self.zip, {
            "2024-01-01": [
                "2024-01-01,ZB,ST12000NM0008,12000138625024,0,phx1,0,1001,7,12,False,100,82000123,0,33000,"
                "4295032833,8",
                "2024-01-01,ZA,HUH721212ALN604,12000138625024,1,phx1,0,1001,8,3,False,100,0,16,41000.0,,0",
                "2024-01-01,ZA,HUH721212ALN604,12000138625024,0,phx1,0,1001,8,3,False,100,0,16,41000,,0",
                "2024-01-01,,ST4000DM000,4000787030016,0,phx1,0,1001,8,4,False,100,0,0,1,,0",
                "2024-01-01,ZC,ST4000DM000,-1,0,phx1,0,1001,8,5,False,100,9223372036854775807,x,7,,",
                "2024-01-01,ZD,ST4000DM000",
            ],
            "2024-01-02": ["2024-01-02,ZE,ST4000DM000,4000787030016,0,phx1,0,1001,8,4,False,100,0,0,1,,0"],
        })
        self.inventory = pin(self.zip, "data_Q1_2024.zip")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_snapshot_rows(self) -> None:
        out = self.dir / "built"
        part = bl.snapshot(self.zip, out, self.inventory)
        rows = read_snapshot(out / "smart_landmark_2024-01-01.csv.gz")
        self.assertEqual([r["serial_number"] for r in rows], ["ZA", "ZB", "ZC"])
        self.assertEqual(list(rows[0]), list(bl.OUTPUT_FIELDS))
        za, zb, zc = rows
        self.assertEqual(za["failure"], "1")  # first row of a serial wins
        self.assertEqual(za["smart_9_raw"], "41000")  # 41000.0 kept as an integer
        self.assertEqual(za["smart_188_raw"], "")
        self.assertEqual(zb["smart_188_raw"], "4295032833")
        self.assertEqual(zb["pod_id"], "7")
        self.assertEqual(zb["smart_3_raw"], "")  # attribute absent from the header
        self.assertEqual(zc["capacity_bytes"], "")
        self.assertEqual(zc["smart_1_raw"], "9223372036854775807")  # exact, no float rounding
        self.assertEqual(zc["smart_5_raw"], "")  # not an integer
        self.assertEqual(part["drives"], 3)
        self.assertEqual(part["duplicate_serial_rows"], 1)
        self.assertEqual(part["no_serial_rows"], 1)
        self.assertEqual(part["short_rows"], 1)
        self.assertEqual(part["failure_rows"], 1)
        self.assertEqual(part["smart_not_integer"], {"smart_5_raw": 1})
        self.assertEqual(part["smart_reported"]["smart_9_raw"], 3)
        self.assertIn("smart_3_raw", part["smart_absent_from_header"])

    def test_pin_mismatch_and_unpinned(self) -> None:
        bad = {"data_Q1_2024.zip": {"name": "data_Q1_2024.zip", "bytes": 1, "sha256": "0" * 64}}
        with self.assertRaises(bl.PinError):
            bl.snapshot(self.zip, self.dir / "a", bad)
        with self.assertRaises(bl.PinError):
            bl.snapshot(self.zip, self.dir / "b", {})

    def test_gzip_is_deterministic_and_line_endings_do_not_matter(self) -> None:
        bl.snapshot(self.zip, self.dir / "one", self.inventory)
        bl.snapshot(self.zip, self.dir / "two", self.inventory)
        name = "smart_landmark_2024-01-01.csv.gz"
        self.assertEqual((self.dir / "one" / name).read_bytes(), (self.dir / "two" / name).read_bytes())
        crlf = self.dir / "crlf" / "data_Q1_2024.zip"
        crlf.parent.mkdir()
        rows = gzip.decompress((self.dir / "one" / name).read_bytes())
        with zipfile.ZipFile(self.zip) as archive:
            text = archive.read("data_Q1_2024/2024-01-01.csv").decode("utf-8")
        with zipfile.ZipFile(crlf, "w") as archive:
            archive.writestr("2024-01-01.csv", text.replace("\n", "\r\n"))
        bl.snapshot(crlf, self.dir / "three", pin(crlf, "data_Q1_2024.zip"))
        self.assertEqual(gzip.decompress((self.dir / "three" / name).read_bytes()), rows)

    def test_finish_and_compare(self) -> None:
        out = self.dir / "built"
        bl.snapshot(self.zip, out, self.inventory)
        second = self.dir / "data_Q1_2025.zip"
        make_zip(second, {"2025-01-01": [
            "2025-01-01,ZB,ST12000NM0008,12000138625024,0,phx1,0,1001,7,12,False,100,1,0,41760,4295032833,8",
        ]})
        bl.snapshot(second, out, pin(second, "data_Q1_2025.zip"))
        profile = bl.finish(out)
        self.assertEqual([item["landmark"] for item in profile["landmarks"]], ["2024-01-01", "2025-01-01"])
        self.assertEqual(sorted(p.name for p in out.iterdir()), [
            "smart_landmark_2024-01-01.csv.gz", "smart_landmark_2025-01-01.csv.gz", "smart_landmarks_profile.json",
        ])
        stored = self.dir / "stored"
        stored.mkdir()
        for path in out.iterdir():
            data = path.read_bytes()
            if path.suffix == ".gz":
                data = gzip.compress(gzip.decompress(data), compresslevel=1, mtime=5)  # other gzip bytes
            (stored / path.name).write_bytes(data)
        self.assertEqual(bl.compare(out, stored), [])
        profile_path = stored / "smart_landmarks_profile.json"
        profile_path.write_text(profile_path.read_text().replace("2024-01-01", "2024-01-02", 1))
        self.assertEqual(bl.compare(out, stored), ["smart_landmarks_profile.json"])
        self.assertEqual(json.loads((out / "smart_landmarks_profile.json").read_text())["version"], bl.VERSION)

    def test_missing_landmark_day(self) -> None:
        other = self.dir / "other" / "data_Q1_2024.zip"
        other.parent.mkdir()
        make_zip(other, {"2024-01-02": ["2024-01-02,ZE,M,1,0,a,0,1,1,1,False,1,1,1,1,1,1"]})
        with self.assertRaises(ValueError):
            bl.snapshot(other, self.dir / "x", pin(other, "data_Q1_2024.zip"))


if __name__ == "__main__":
    unittest.main()
