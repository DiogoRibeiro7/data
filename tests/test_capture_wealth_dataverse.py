"""Offline tests for the pinned Dataverse source evidence."""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import capture_wealth_dataverse as capture


def fixture() -> dict:
    """Synthetic API metadata; no publisher data is embedded in the tests."""
    files = [
        {"restricted": False, "dataFile": {
            "id": index, "filename": f"file-{index}", "contentType": kind,
            "filesize": size, "checksum": {"type": "SHA-256", "value": "0" * 64},
        }}
        for index, (kind, size) in enumerate(capture.EXPECTED_FILES.items(), 1)
    ]
    return {"status": "OK", "data": {
        "datasetPersistentId": capture.DOI,
        "versionNumber": 1, "versionMinorNumber": 2, "versionState": "RELEASED",
        "license": {"uri": "https://creativecommons.org/publicdomain/zero/1.0/"},
        "files": files,
    }}


class DataverseCaptureTests(unittest.TestCase):
    def test_pinned_version_and_inventory(self) -> None:
        report = capture.inspect_metadata(json.dumps(fixture()).encode())
        self.assertTrue(report["cc0_uri_confirmed"])
        self.assertTrue(report["inventory_matches_harvest"])
        self.assertTrue(report["redistribution_review_required"])

    def test_wrong_version_refused(self) -> None:
        value = fixture()
        value["data"]["versionMinorNumber"] = 3
        with self.assertRaisesRegex(ValueError, "version 1.2"):
            capture.inspect_metadata(json.dumps(value).encode())

    def test_unresolved_license_retains_metadata_only(self) -> None:
        value = fixture()
        value["data"]["license"] = None
        with tempfile.TemporaryDirectory() as work:
            output = Path(work)
            with patch.object(capture, "fetch", return_value=json.dumps(value).encode()) as fetch:
                report = capture.capture(output)
            self.assertEqual(fetch.call_count, 1)
            self.assertEqual(report["status"], "metadata-only")
            self.assertEqual({p.name for p in output.iterdir()}, {"version.json", "receipt.json"})

    def test_checksum_mismatch_is_visible(self) -> None:
        payload = b"synthetic"
        row = {
            "content_type": "application/msword", "size_bytes": len(payload),
            "checksum": {"type": "SHA-256", "value": hashlib.sha256(payload).hexdigest()},
        }
        self.assertTrue(capture.verify_file(row, payload)["publisher_checksum_verified"])
        self.assertFalse(capture.verify_file(row, b"wrong")["publisher_checksum_verified"])
        self.assertIsNone(capture.verify_file(row, payload)["owner_workbook_matches"])

    def test_no_source_bytes_retained(self) -> None:
        with tempfile.TemporaryDirectory() as work:
            output = Path(work)
            payload = json.dumps(fixture()).encode()
            with patch.object(capture, "fetch", side_effect=[payload, b"x", b"y"]):
                report = capture.capture(output)
            self.assertEqual(report["status"], "captured-for-review")
            self.assertFalse(report["files"][0]["size_verified"])
            self.assertFalse(report["files"][0]["owner_workbook_matches"])
            self.assertEqual({p.name for p in output.iterdir()}, {"version.json", "receipt.json"})


if __name__ == "__main__":
    unittest.main()
