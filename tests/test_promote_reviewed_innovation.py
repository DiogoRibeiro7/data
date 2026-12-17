"""Offline integrity checks for reviewed innovation registration."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from promote_reviewed_innovation import sha256, verify_files


class ReviewedInnovationTests(unittest.TestCase):
    def fixture(self, candidate: Path) -> str:
        """Create a small immutable synthetic candidate."""
        raw = b"country,year,value\r\nCHN,2020,2.4\r\n"
        (candidate / "data.csv").write_bytes(raw)
        manifest = json.dumps({
            "files": [{"path": "data.csv", "bytes": len(raw), "sha256": sha256(raw)}]
        }).encode()
        (candidate / "manifest.json").write_bytes(manifest)
        return sha256(manifest)

    def test_exact_bytes_and_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            candidate = Path(tmp)
            pin = self.fixture(candidate)
            _, _, raw = verify_files(candidate, pin, {"data.csv"})
            self.assertIn(b"\r\n", raw["data.csv"])
            with self.assertRaisesRegex(ValueError, "manifest differs"):
                verify_files(candidate, "0" * 64, {"data.csv"})

    def test_tampering_and_unexpected_inventory_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            candidate = Path(tmp)
            pin = self.fixture(candidate)
            (candidate / "unexpected.json").write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "directory entries"):
                verify_files(candidate, pin, {"data.csv"})
            (candidate / "unexpected.json").unlink()
            (candidate / "data.csv").write_bytes(b"altered")
            with self.assertRaisesRegex(ValueError, "bytes differ"):
                verify_files(candidate, pin, {"data.csv"})


if __name__ == "__main__":
    unittest.main()
