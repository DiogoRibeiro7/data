"""Offline contract tests for the reviewed artifact registration."""
import hashlib
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from promote_reviewed_us_migration import (
    Artifact, ARTIFACTS, DATASETS, read_candidate, register_adoption_exemptions,
)


class PromotionTests(unittest.TestCase):
    def test_explicit_allowlist(self) -> None:
        selected = [item for dataset in DATASETS for item in dataset.files]
        self.assertEqual(len(DATASETS), 7)
        self.assertEqual(len(selected), 36)
        self.assertEqual(len(set(selected)), 36)
        self.assertEqual(sum(a.count for a in ARTIFACTS), 47)
        self.assertFalse(any("fred" in name.lower() or "itep" in name.lower()
                             for _, name in selected))

    def test_adoption_exemptions_preserve_existing_policy(self) -> None:
        with TemporaryDirectory() as work:
            root = Path(work)
            policy_path = root / "reports" / "canonical-adoption-policy.json"
            policy_path.parent.mkdir()
            existing = {"dataset_id": "other-study", "rationale": "Existing reviewed exemption."}
            baseline = {"snapshot": "existing-snapshot", "dataset_ids": ["other-study"]}
            policy_path.write_text(json.dumps({"baseline": baseline, "exemptions": [existing]}))
            register_adoption_exemptions(root)
            result = json.loads(policy_path.read_text())
            self.assertEqual(result["baseline"], baseline)
            self.assertEqual(result["exemptions"][0], existing)
            new = result["exemptions"][1:]
            self.assertEqual({e["dataset_id"] for e in new}, {d.slug for d in DATASETS})
            self.assertEqual(len(new), 7)
            self.assertTrue(all("Remove" in e["rationale"] and
                                "medium-research-lab" in e["rationale"] for e in new))
            before = policy_path.read_bytes()
            register_adoption_exemptions(root)
            self.assertEqual(policy_path.read_bytes(), before)

    def test_exact_manifest_and_source_identity(self) -> None:
        with TemporaryDirectory() as work:
            root = Path(work)
            folder = root / "candidate"
            folder.mkdir()
            source = b"a,b\r\n1,2\r\n"
            (folder / "data.csv").write_bytes(source)
            manifest = json.dumps({
                "status": "candidate-not-canonical",
                "files": [{"path": "data.csv", "bytes": len(source),
                           "sha256": hashlib.sha256(source).hexdigest()}],
            }).encode()
            (folder / "manifest.json").write_bytes(manifest)
            artifact = Artifact("candidate", 1, 2, hashlib.sha256(manifest).hexdigest(), 1)
            self.assertEqual(set(read_candidate(root, artifact)), {"data.csv"})
            (folder / "data.csv").write_bytes(source.replace(b"\r\n", b"\n"))
            with self.assertRaisesRegex(ValueError, "Source identity mismatch"):
                read_candidate(root, artifact)
            (folder / "data.csv").write_bytes(source)
            (folder / "unexpected.csv").write_bytes(b"unexpected")
            with self.assertRaisesRegex(ValueError, "unexpected file inventory"):
                read_candidate(root, artifact)
            (folder / "unexpected.csv").unlink()
            (folder / "manifest.json").write_bytes(manifest + b"\n")
            with self.assertRaisesRegex(ValueError, "manifest identity mismatch"):
                read_candidate(root, artifact)


if __name__ == "__main__":
    unittest.main()
