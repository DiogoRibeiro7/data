"""Offline tests for source promotion safeguards; live CI checks real source bytes."""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import promote_reviewed_parlgov as promotion


class PromotionTests(unittest.TestCase):
    def make_root(self, root: Path) -> None:
        (root / "datasets").mkdir()
        (root / "reports").mkdir()
        (root / "reports" / "canonical-adoption-policy.json").write_text(
            '{"baseline":{"snapshot":"fixture","dataset_ids":[]},"exemptions":[]}\n',
            encoding="utf-8",
        )

    def test_existing_dataset_is_never_replaced(self) -> None:
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            self.make_root(root)
            existing = root / "datasets" / promotion.SLUG
            existing.mkdir()
            marker = existing / "keep"
            marker.write_text("unchanged", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                promotion.promote(root / "absent", root)
            self.assertEqual(marker.read_text(), "unchanged")

    def test_duplicate_exemption_rejected(self) -> None:
        policy = {"baseline": {}, "exemptions": [
            {"dataset_id": promotion.SLUG, "rationale": "existing"}
        ]}
        with self.assertRaisesRegex(ValueError, "already exists"):
            promotion.adoption_policy(policy)

    def test_invalid_candidate_leaves_registry_unchanged(self) -> None:
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            self.make_root(root)
            policy = root / "reports" / "canonical-adoption-policy.json"
            original = policy.read_bytes()
            with self.assertRaisesRegex(ValueError, "Expected regular file"):
                promotion.promote(root / "absent", root)
            self.assertEqual(policy.read_bytes(), original)
            self.assertEqual(list((root / "datasets").iterdir()), [])

    def test_stages_approved_bytes_and_metadata(self) -> None:
        # Exercise only staging with a mocked verifier; never claim fixture
        # bytes are accepted source data. The live workflow verifies real bytes.
        raw = b"synthetic test only"
        record = promotion.ReviewedFile(
            "example.db", "sqlite", hashlib.sha256(raw).hexdigest(),
            "https://example.org/file", "2026-12-03", raw
        )
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            self.make_root(root)
            with patch.object(promotion, "verify_candidate", return_value=(record,)):
                target = promotion.promote(root / "candidate", root)
            self.assertEqual((target / "raw/example.db").read_bytes(), raw)
            metadata = json.loads((target / "metadata.yaml").read_text())
            self.assertEqual(metadata["files"][0]["sha256"], record.sha256)
            self.assertEqual(metadata["lineage"], [])
            policy = json.loads((root / "reports/canonical-adoption-policy.json").read_text())
            self.assertEqual(policy["exemptions"][0]["dataset_id"], promotion.SLUG)


if __name__ == "__main__":
    unittest.main()
