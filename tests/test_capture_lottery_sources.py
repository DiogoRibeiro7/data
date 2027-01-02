"""Offline tests for lottery source capture; no live requests or raw data."""
from __future__ import annotations

import hashlib
import io
import json
import unittest
import zipfile
from unittest.mock import patch

from scripts import capture_lottery_sources as capture


def make_zip(names: tuple[str, ...] = ("documentation.txt", "survey/sample.csv")) -> bytes:
    """Build a tiny synthetic archive with no personal information."""
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as archive:
        for name in names:
            archive.writestr(name, "synthetic fixture")
    return output.getvalue()


class LotteryCaptureTests(unittest.TestCase):
    def setUp(self) -> None:
        self.body = make_zip()
        self.md5 = hashlib.md5(self.body, usedforsecurity=False).hexdigest()
        self.metadata = {
            "id": capture.ZENODO_ID,
            "metadata": {
                "doi": capture.ZENODO_DOI,
                "license": {"id": "cc-by-4.0"},
            },
            "files": [
                {
                    "key": capture.ZENODO_NAME,
                    "size": len(self.body),
                    "checksum": f"md5:{self.md5}",
                },
            ],
        }

    def fetch(self, url: str, limit: int) -> bytes:
        responses = {
            capture.ZENODO_METADATA: json.dumps(self.metadata).encode(),
            capture.ZENODO_URL: self.body,
            capture.CENSUS_URL: self.body,
        }
        result = responses[url]
        if len(result) > limit:
            raise ValueError("fixture exceeds requested limit")
        return result

    def test_exact_version_and_inventory(self) -> None:
        with patch.object(capture, "ZENODO_MD5", self.md5):
            result = capture.capture_zenodo(self.fetch)
        self.assertEqual(result["sha256"], hashlib.sha256(self.body).hexdigest())
        self.assertEqual(result["publisher_md5"], self.md5)
        self.assertEqual(len(result["members"]), 2)
        self.assertNotIn("synthetic fixture", json.dumps(result))

    def test_wrong_version_rejected(self) -> None:
        self.metadata["id"] = 1
        with self.assertRaisesRegex(ValueError, "version"):
            capture.capture_zenodo(self.fetch)

    def test_wrong_licence_rejected(self) -> None:
        self.metadata["metadata"]["license"]["id"] = "other"
        with self.assertRaisesRegex(ValueError, "licence"):
            capture.capture_zenodo(self.fetch)

    def test_wrong_publisher_checksum_rejected(self) -> None:
        self.metadata["files"][0]["checksum"] = "md5:" + "0" * 32
        with self.assertRaisesRegex(ValueError, "Publisher checksum"):
            capture.capture_zenodo(self.fetch)

    def test_altered_archive_same_size_rejected(self) -> None:
        self.body = self.body[:-1] + bytes([self.body[-1] ^ 1])
        with patch.object(capture, "ZENODO_MD5", self.md5):
            with self.assertRaisesRegex(ValueError, "archive bytes"):
                capture.capture_zenodo(self.fetch)

    def test_census_capture_is_candidate(self) -> None:
        result = capture.capture_census(self.fetch)
        self.assertIsNone(result["upstream_checksum"])
        self.assertEqual(result["sha256"], hashlib.sha256(self.body).hexdigest())

    def test_archive_path_traversal_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "Unsafe"):
            capture.archive_inventory(make_zip(("../bad.csv",)))

    def test_non_zip_rejected(self) -> None:
        with self.assertRaises(zipfile.BadZipFile):
            capture.archive_inventory(b"<html>not an archive</html>")

    def test_expansion_limit(self) -> None:
        with patch.object(capture, "MAX_EXPANDED", 1):
            with self.assertRaisesRegex(ValueError, "Expanded"):
                capture.archive_inventory(self.body)


if __name__ == "__main__":
    unittest.main()
