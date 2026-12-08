"""Tests for repository data validation."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

import yaml

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import generate_consumer_catalog as CONSUMER_CATALOG  # noqa: E402
import validate_repository as VALIDATOR  # noqa: E402


class RepositoryFixture:
    """Build a small temporary repository for validation tests."""

    def __init__(self) -> None:
        self._temp = tempfile.TemporaryDirectory()
        self.root = Path(self._temp.name)
        (self.root / "datasets").mkdir()
        (self.root / "datasets" / "README.md").write_text("# Datasets\n", encoding="utf-8")

    def close(self) -> None:
        """Release the temporary repository."""

        self._temp.cleanup()

    def write_catalogs(self) -> None:
        """Generate the expected catalog files."""

        problems = VALIDATOR.validate_repository(self.root, write_catalog=True)
        errors = [problem for problem in problems if problem.severity == "error"]
        if errors:
            raise AssertionError(errors)

    def add_legacy(self, slug: str, data: bytes = b"a,b\n1,2\n") -> Path:
        """Add one valid legacy quarantine package."""

        group = self.root / "legacy" / slug
        raw = group / "raw"
        raw.mkdir(parents=True)
        file_path = raw / "example.csv"
        file_path.write_bytes(data)
        (group / "README.md").write_text(f"# {slug}\n", encoding="utf-8")

        header = f"blob {len(data)}\0".encode("ascii")
        git_sha = hashlib.sha1(header + data, usedforsecurity=False).hexdigest()
        metadata: dict[str, Any] = {
            "schema_version": 0,
            "status": "legacy-quarantine",
            "id": slug,
            "title": f"Legacy {slug}",
            "source": {"publisher": "unknown", "url": None},
            "license": {"name": "unknown", "redistribution": "unknown"},
            "files": [{
                "path": "raw/example.csv",
                "original_path": "example.csv",
                "size_bytes": len(data),
                "git_blob_sha": git_sha,
            }],
        }
        (group / "metadata.yaml").write_text(
            yaml.safe_dump(metadata, sort_keys=False),
            encoding="utf-8",
        )
        return file_path

    def add_external(
        self,
        slug: str,
        *,
        schema_version: int = 1,
        publisher: object = "Fixture publisher",
        extra: dict[str, Any] | None = None,
    ) -> Path:
        """Add one external source record."""

        source = self.root / "external" / slug
        source.mkdir(parents=True)
        (source / "README.md").write_text(f"# {slug}\n", encoding="utf-8")
        metadata: dict[str, Any] = {
            "schema_version": schema_version,
            "status": "external-reference",
            "id": slug,
            "title": f"External {slug}",
            "publisher": publisher,
            "source_url": "https://example.test/source",
            "storage": "authoritative-upstream",
        }
        if extra:
            metadata.update(extra)
        metadata_path = source / "metadata.yaml"
        metadata_path.write_text(
            yaml.safe_dump(metadata, sort_keys=False),
            encoding="utf-8",
        )
        return metadata_path

    def add_canonical(
        self,
        slug: str,
        data: bytes = b"a,b\n1,2\n",
        *,
        sha256: str | None = None,
        redistribution: str = "allowed",
    ) -> Path:
        """Add one canonical dataset with valid metadata."""

        dataset = self.root / "datasets" / slug
        raw = dataset / "raw"
        raw.mkdir(parents=True)
        file_path = raw / "example.csv"
        file_path.write_bytes(data)
        (dataset / "README.md").write_text(f"# {slug}\n", encoding="utf-8")

        checksum = sha256 or hashlib.sha256(data).hexdigest()
        metadata: dict[str, Any] = {
            "schema_version": 1,
            "id": slug,
            "title": f"Dataset {slug}",
            "description": "Fixture dataset used by validator tests.",
            "domain": ["testing"],
            "source": {
                "publisher": "Fixture publisher",
                "url": "https://example.test/dataset",
                "retrieved_at": "2026-09-30",
                "snapshot": "v1",
            },
            "license": {
                "name": "CC0-1.0",
                "url": "https://creativecommons.org/publicdomain/zero/1.0/",
                "redistribution": redistribution,
            },
            "citation": {
                "text": "Fixture dataset",
                "url": "https://example.test/citation",
            },
            "files": [{
                "path": "raw/example.csv",
                "role": "raw",
                "format": "csv",
                "sha256": checksum,
            }],
            "lineage": [],
        }
        (dataset / "metadata.yaml").write_text(
            yaml.safe_dump(metadata, sort_keys=False),
            encoding="utf-8",
        )
        return file_path

    def set_lifecycle(self, dataset_id: str, lifecycle: dict[str, Any]) -> None:
        """Replace lifecycle metadata for one canonical dataset."""

        metadata_path = self.root / "datasets" / dataset_id / "metadata.yaml"
        metadata = yaml.safe_load(metadata_path.read_text(encoding="utf-8"))
        metadata["lifecycle"] = lifecycle
        metadata_path.write_text(
            yaml.safe_dump(metadata, sort_keys=False),
            encoding="utf-8",
        )

    def add_consumer(
        self,
        consumer_id: str,
        dataset_id: str,
        *,
        record_dataset_id: str | None = None,
        filename: str | None = None,
        path: str | None = None,
        sha256: str | None = None,
        registry_commit: str = "a" * 40,
        consumer_id_value: str | None = None,
        status: str = "active",
        migration: dict[str, Any] | None = None,
    ) -> Path:
        """Add one canonical consumer relationship record."""

        dataset_metadata_path = self.root / "datasets" / dataset_id / "metadata.yaml"
        dataset_metadata = yaml.safe_load(dataset_metadata_path.read_text(encoding="utf-8"))
        canonical_file = dataset_metadata["files"][0]
        resolved_dataset_id = record_dataset_id or dataset_id

        consumer_dir = self.root / "consumers" / consumer_id
        consumer_dir.mkdir(parents=True, exist_ok=True)
        record_path = consumer_dir / (filename or f"{resolved_dataset_id}.yaml")

        metadata: dict[str, Any] = {
            "schema_version": 1,
            "status": status,
            "consumer_id": consumer_id_value or consumer_id,
            "consumer_repository": f"DiogoRibeiro7/{consumer_id}",
            "dataset_id": resolved_dataset_id,
            "registry_layer": "canonical",
            "registry_repository": "DiogoRibeiro7/data",
            "registry_commit": registry_commit,
            "path": path or f"datasets/{dataset_id}/{canonical_file['path']}",
            "sha256": sha256 or canonical_file["sha256"],
            "consumer_commit": "b" * 40,
        }
        if migration is not None:
            metadata["migration"] = migration
        record_path.write_text(
            yaml.safe_dump(metadata, sort_keys=False),
            encoding="utf-8",
        )
        return record_path


class ValidatorTests(unittest.TestCase):
    """Exercise core repository invariants."""

    def setUp(self) -> None:
        self.fixture = RepositoryFixture()

    def tearDown(self) -> None:
        self.fixture.close()

    def errors(self) -> list[str]:
        """Return error messages from validation."""

        return [
            problem.message
            for problem in VALIDATOR.validate_repository(self.fixture.root)
            if problem.severity == "error"
        ]

    def test_empty_registry_with_generated_catalogs_is_valid(self) -> None:
        self.fixture.write_catalogs()
        self.assertEqual(self.errors(), [])

    def test_valid_canonical_dataset_is_catalogued(self) -> None:
        self.fixture.add_canonical("example-dataset")
        self.fixture.write_catalogs()
        self.assertEqual(self.errors(), [])
        catalog = json.loads(
            (self.fixture.root / "datasets" / "catalog.json").read_text(encoding="utf-8")
        )
        self.assertEqual(catalog["datasets"][0]["id"], "example-dataset")

    def test_canonical_schema_rejects_wrong_field_type(self) -> None:
        self.fixture.add_canonical("bad-domain")
        metadata_path = self.fixture.root / "datasets" / "bad-domain" / "metadata.yaml"
        metadata = yaml.safe_load(metadata_path.read_text(encoding="utf-8"))
        metadata["domain"] = "testing"
        metadata_path.write_text(yaml.safe_dump(metadata, sort_keys=False), encoding="utf-8")
        self.assertTrue(any("schema violation" in msg and "domain" in msg for msg in self.errors()))

    def test_canonical_schema_rejects_unknown_root_field(self) -> None:
        self.fixture.add_canonical("extra-field")
        metadata_path = self.fixture.root / "datasets" / "extra-field" / "metadata.yaml"
        metadata = yaml.safe_load(metadata_path.read_text(encoding="utf-8"))
        metadata["unexpected"] = "not allowed"
        metadata_path.write_text(yaml.safe_dump(metadata, sort_keys=False), encoding="utf-8")
        self.assertTrue(any("Additional properties are not allowed" in msg for msg in self.errors()))

    def test_source_updated_must_be_a_real_calendar_stamp(self) -> None:
        self.fixture.add_canonical("stamped")
        self.fixture.write_catalogs()
        metadata_path = self.fixture.root / "datasets" / "stamped" / "metadata.yaml"
        metadata = yaml.safe_load(metadata_path.read_text(encoding="utf-8"))
        for stamp, valid in (
            ("2026-11-11", True),
            ("2026-12-02T23:00:00+0100", True),
            ("2026-12-02T23:00:00+01:00", True),
            ("2026-02-30", False),
            ("2026-13-01", False),
            ("2026-12-02T24:00:00", False),
        ):
            with self.subTest(stamp=stamp):
                metadata["files"][0]["source_updated"] = stamp
                metadata_path.write_text(yaml.safe_dump(metadata, sort_keys=False), encoding="utf-8")
                stamp_errors = [msg for msg in self.errors() if "source_updated" in msg]
                self.assertEqual(stamp_errors == [], valid, stamp_errors)

    def test_canonical_lifecycle_is_optional_and_defaults_to_active(self) -> None:
        self.fixture.add_canonical("implicit-active")
        self.fixture.write_catalogs()

        self.assertEqual(self.errors(), [])

    def test_canonical_lifecycle_accepts_supported_fields(self) -> None:
        self.fixture.add_canonical("older-dataset", data=b"version,1\n")
        self.fixture.add_canonical("new-dataset", data=b"version,2\n")
        self.fixture.set_lifecycle(
            "older-dataset",
            {
                "status": "superseded",
                "superseded_by": "new-dataset",
                "deprecated_at": "2026-10-07",
            },
        )
        self.fixture.set_lifecycle(
            "new-dataset",
            {
                "status": "active",
                "supersedes": ["older-dataset"],
                "migration_note": "Consumers should migrate to the preferred replacement.",
            },
        )
        self.fixture.write_catalogs()

        self.assertEqual(self.errors(), [])

    def test_canonical_lifecycle_rejects_unknown_status(self) -> None:
        self.fixture.add_canonical("bad-lifecycle")
        metadata_path = self.fixture.root / "datasets" / "bad-lifecycle" / "metadata.yaml"
        metadata = yaml.safe_load(metadata_path.read_text(encoding="utf-8"))
        metadata["lifecycle"] = {"status": "retired"}
        metadata_path.write_text(
            yaml.safe_dump(metadata, sort_keys=False),
            encoding="utf-8",
        )

        self.assertTrue(
            any("schema violation" in msg and "lifecycle.status" in msg for msg in self.errors())
        )

    def test_superseded_lifecycle_requires_replacement_id(self) -> None:
        self.fixture.add_canonical("superseded-dataset")
        metadata_path = (
            self.fixture.root / "datasets" / "superseded-dataset" / "metadata.yaml"
        )
        metadata = yaml.safe_load(metadata_path.read_text(encoding="utf-8"))
        metadata["lifecycle"] = {"status": "superseded"}
        metadata_path.write_text(
            yaml.safe_dump(metadata, sort_keys=False),
            encoding="utf-8",
        )

        self.assertTrue(
            any(
                "schema violation" in msg
                and "superseded_by" in msg
                for msg in self.errors()
            )
        )

    def test_canonical_lifecycle_rejects_invalid_deprecation_date(self) -> None:
        self.fixture.add_canonical("bad-deprecation-date")
        metadata_path = (
            self.fixture.root / "datasets" / "bad-deprecation-date" / "metadata.yaml"
        )
        metadata = yaml.safe_load(metadata_path.read_text(encoding="utf-8"))
        metadata["lifecycle"] = {
            "status": "deprecated",
            "deprecated_at": "2026-02-30",
        }
        metadata_path.write_text(
            yaml.safe_dump(metadata, sort_keys=False),
            encoding="utf-8",
        )

        self.assertTrue(
            any(
                "schema violation" in msg
                and "deprecated_at" in msg
                for msg in self.errors()
            )
        )

    def test_lifecycle_graph_rejects_unknown_replacement_target(self) -> None:
        self.fixture.add_canonical("old-dataset")
        self.fixture.set_lifecycle(
            "old-dataset",
            {"status": "superseded", "superseded_by": "missing-dataset"},
        )

        self.assertTrue(
            any("unknown canonical dataset 'missing-dataset'" in msg for msg in self.errors())
        )

    def test_lifecycle_graph_rejects_self_supersession(self) -> None:
        self.fixture.add_canonical("same-dataset")
        self.fixture.set_lifecycle(
            "same-dataset",
            {"status": "superseded", "superseded_by": "same-dataset"},
        )

        self.assertTrue(
            any("dataset cannot supersede itself" in msg for msg in self.errors())
        )

    def test_lifecycle_graph_rejects_cycle(self) -> None:
        self.fixture.add_canonical("dataset-a")
        self.fixture.add_canonical("dataset-b")
        self.fixture.set_lifecycle(
            "dataset-a",
            {"status": "superseded", "superseded_by": "dataset-b"},
        )
        self.fixture.set_lifecycle(
            "dataset-b",
            {"status": "superseded", "superseded_by": "dataset-a"},
        )

        self.assertTrue(
            any("canonical lifecycle supersession cycle" in msg for msg in self.errors())
        )

    def test_lifecycle_graph_rejects_ambiguous_direct_replacements(self) -> None:
        self.fixture.add_canonical("old-dataset")
        self.fixture.add_canonical("replacement-a")
        self.fixture.add_canonical("replacement-b")
        self.fixture.set_lifecycle(
            "old-dataset",
            {"status": "superseded", "superseded_by": "replacement-a"},
        )
        self.fixture.set_lifecycle(
            "replacement-b",
            {"status": "active", "supersedes": ["old-dataset"]},
        )

        errors = self.errors()
        self.assertTrue(any("ambiguous direct replacements" in msg for msg in errors))
        self.assertTrue(
            any("but its superseded_by points to 'replacement-a'" in msg for msg in errors)
        )

    def test_lifecycle_graph_rejects_incomplete_reciprocal_declaration(self) -> None:
        self.fixture.add_canonical("old-dataset")
        self.fixture.add_canonical("replacement")
        self.fixture.add_canonical("other-old-dataset")
        self.fixture.set_lifecycle(
            "old-dataset",
            {"status": "superseded", "superseded_by": "replacement"},
        )
        self.fixture.set_lifecycle(
            "other-old-dataset",
            {"status": "superseded", "superseded_by": "replacement"},
        )
        self.fixture.set_lifecycle(
            "replacement",
            {"status": "active", "supersedes": ["other-old-dataset"]},
        )

        self.assertTrue(
            any(
                "supersedes list does not include 'old-dataset'" in msg
                for msg in self.errors()
            )
        )

    def test_lifecycle_graph_rejects_active_dataset_with_deprecation_date(self) -> None:
        self.fixture.add_canonical("active-dataset")
        self.fixture.set_lifecycle(
            "active-dataset",
            {"status": "active", "deprecated_at": "2026-10-07"},
        )

        self.assertTrue(
            any("deprecated_at is not valid" in msg for msg in self.errors())
        )

    def test_lifecycle_graph_requires_active_terminal_replacement(self) -> None:
        self.fixture.add_canonical("old-dataset")
        self.fixture.add_canonical("deprecated-replacement")
        self.fixture.set_lifecycle(
            "old-dataset",
            {"status": "superseded", "superseded_by": "deprecated-replacement"},
        )
        self.fixture.set_lifecycle(
            "deprecated-replacement",
            {"status": "deprecated", "deprecated_at": "2026-10-07"},
        )

        self.assertTrue(
            any("preferred replacement must be active" in msg for msg in self.errors())
        )

    def test_lifecycle_graph_accepts_valid_multi_step_chain(self) -> None:
        for dataset_id, payload in (
            ("dataset-v1", b"version,1\n"),
            ("dataset-v2", b"version,2\n"),
            ("dataset-v3", b"version,3\n"),
        ):
            self.fixture.add_canonical(dataset_id, data=payload)

        self.fixture.set_lifecycle(
            "dataset-v1",
            {"status": "superseded", "superseded_by": "dataset-v2"},
        )
        self.fixture.set_lifecycle(
            "dataset-v2",
            {
                "status": "superseded",
                "superseded_by": "dataset-v3",
                "supersedes": ["dataset-v1"],
            },
        )
        self.fixture.set_lifecycle(
            "dataset-v3",
            {"status": "active", "supersedes": ["dataset-v2"]},
        )
        self.fixture.write_catalogs()

        self.assertEqual(self.errors(), [])

    def test_external_schema_is_validated(self) -> None:
        self.fixture.add_external("example-source", publisher=123)
        self.assertTrue(any("schema violation" in msg and "publisher" in msg for msg in self.errors()))

    def test_external_schema_version_mismatch_fails(self) -> None:
        self.fixture.add_external("old-source", schema_version=2)
        errors = self.errors()
        self.assertTrue(any("schema violation" in msg and "schema_version" in msg for msg in errors))
        self.assertTrue(any("external schema_version must be 1" in msg for msg in errors))

    def test_legacy_schema_rejects_malformed_file_metadata(self) -> None:
        self.fixture.add_legacy("bad-legacy")
        metadata_path = self.fixture.root / "legacy" / "bad-legacy" / "metadata.yaml"
        metadata = yaml.safe_load(metadata_path.read_text(encoding="utf-8"))
        metadata["files"][0]["size_bytes"] = "not-an-integer"
        metadata_path.write_text(yaml.safe_dump(metadata, sort_keys=False), encoding="utf-8")
        self.assertTrue(any("schema violation" in msg and "size_bytes" in msg for msg in self.errors()))

    def test_external_resolution_evidence_actionable_is_valid(self) -> None:
        self.fixture.add_external(
            "review-source",
            extra={
                "redistribution": "unresolved",
                "resolution": {
                    "review_status": "actionable",
                    "last_reviewed": "2026-10-05",
                    "blocker_category": "redistribution-rights",
                    "blocker_summary": "Dataset-specific reuse terms are not yet explicit.",
                    "evidence": ["https://example.test/terms"],
                    "reviewer_note": "Recheck the publisher terms page.",
                    "next_action": "Review updated provider terms.",
                    "terminal": False,
                },
            },
        )
        self.fixture.write_catalogs()
        self.assertEqual(self.errors(), [])

    def test_legacy_resolution_evidence_terminal_is_valid(self) -> None:
        self.fixture.add_legacy("terminal-legacy")
        metadata_path = (
            self.fixture.root / "legacy" / "terminal-legacy" / "metadata.yaml"
        )
        metadata = yaml.safe_load(metadata_path.read_text(encoding="utf-8"))
        metadata["resolution"] = {
            "review_status": "terminal",
            "last_reviewed": "2026-10-05",
            "blocker_category": "historical-export-route",
            "blocker_summary": "Exact historical export cannot be reconstructed.",
            "evidence": ["https://example.test/archive"],
            "next_action": "Retain in legacy quarantine unless new evidence appears.",
            "terminal": True,
        }
        metadata_path.write_text(
            yaml.safe_dump(metadata, sort_keys=False),
            encoding="utf-8",
        )
        self.fixture.write_catalogs()
        self.assertEqual(self.errors(), [])

    def test_resolution_rejects_invalid_review_date(self) -> None:
        self.fixture.add_external(
            "bad-date",
            extra={
                "resolution": {
                    "review_status": "actionable",
                    "last_reviewed": "2026-02-30",
                    "blocker_category": "redistribution-rights",
                    "blocker_summary": "Terms are unclear.",
                    "evidence": ["https://example.test/terms"],
                    "next_action": "Recheck terms.",
                    "terminal": False,
                }
            },
        )
        self.assertTrue(
            any(
                "schema violation" in msg
                and "last_reviewed" in msg
                for msg in self.errors()
            )
        )

    def test_resolution_rejects_unknown_blocker_category(self) -> None:
        self.fixture.add_external(
            "bad-category",
            extra={
                "resolution": {
                    "review_status": "actionable",
                    "last_reviewed": "2026-10-05",
                    "blocker_category": "something-vague",
                    "blocker_summary": "Unknown blocker.",
                    "evidence": ["https://example.test/terms"],
                    "next_action": "Investigate.",
                    "terminal": False,
                }
            },
        )
        self.assertTrue(
            any(
                "schema violation" in msg
                and "blocker_category" in msg
                for msg in self.errors()
            )
        )

    def test_resolution_requires_evidence(self) -> None:
        self.fixture.add_external(
            "no-evidence",
            extra={
                "resolution": {
                    "review_status": "actionable",
                    "last_reviewed": "2026-10-05",
                    "blocker_category": "redistribution-rights",
                    "blocker_summary": "Terms are unclear.",
                    "evidence": [],
                    "next_action": "Find authoritative terms.",
                    "terminal": False,
                }
            },
        )
        self.assertTrue(
            any(
                "schema violation" in msg
                and "evidence" in msg
                for msg in self.errors()
            )
        )

    def test_resolution_rejects_malformed_evidence_uri(self) -> None:
        self.fixture.add_external(
            "bad-evidence-uri",
            extra={
                "resolution": {
                    "review_status": "actionable",
                    "last_reviewed": "2026-10-05",
                    "blocker_category": "redistribution-rights",
                    "blocker_summary": "Terms are unclear.",
                    "evidence": ["not a uri"],
                    "next_action": "Find authoritative terms.",
                    "terminal": False,
                }
            },
        )
        self.assertTrue(
            any(
                "schema violation" in msg
                and "evidence" in msg
                for msg in self.errors()
            )
        )


    def test_terminal_flag_must_match_review_status(self) -> None:
        self.fixture.add_external(
            "bad-terminal",
            extra={
                "resolution": {
                    "review_status": "terminal",
                    "last_reviewed": "2026-10-05",
                    "blocker_category": "dataset-vs-repository-licence-scope",
                    "blocker_summary": "No dataset-specific grant was found.",
                    "evidence": ["https://example.test/license"],
                    "next_action": "Keep external unless upstream terms change.",
                    "terminal": False,
                }
            },
        )
        self.assertTrue(
            any(
                "schema violation" in msg
                and "terminal" in msg
                for msg in self.errors()
            )
        )


    def test_checksum_mismatch_fails(self) -> None:
        self.fixture.add_canonical("bad-checksum", sha256="0" * 64)
        self.assertTrue(any("sha256 does not match file" in msg for msg in self.errors()))

    def test_restricted_redistribution_fails_for_stored_canonical_data(self) -> None:
        self.fixture.add_canonical("restricted-data", redistribution="restricted")
        self.assertTrue(any("requires redistribution=allowed" in msg for msg in self.errors()))

    def test_exact_duplicate_bytes_fail(self) -> None:
        payload = b"same bytes\n"
        self.fixture.add_legacy("legacy-copy", payload)
        self.fixture.add_canonical("canonical-copy", payload)
        self.assertTrue(any("duplicate SHA-256" in msg for msg in self.errors()))

    def test_legacy_git_blob_integrity_is_checked(self) -> None:
        path = self.fixture.add_legacy("legacy-data")
        self.fixture.write_catalogs()
        path.write_bytes(b"changed\n")
        self.assertTrue(any("git_blob_sha does not match stored Git blob" in msg for msg in self.errors()))

    def test_stale_catalog_fails(self) -> None:
        self.fixture.write_catalogs()
        self.fixture.add_canonical("new-dataset")
        self.assertTrue(any("catalog is stale" in msg for msg in self.errors()))

    def test_valid_consumer_relationship_is_accepted(self) -> None:
        self.fixture.add_canonical("example-dataset")
        self.fixture.add_consumer("example-consumer", "example-dataset")
        self.fixture.write_catalogs()
        self.assertEqual(self.errors(), [])

    def test_medium_research_lab_and_medium_blog_share_a_canonical_dataset(self) -> None:
        """Independent companions may retain distinct, valid pins to one source."""
        dataset = "example-dataset"
        self.fixture.add_canonical(dataset)
        legacy = self.fixture.add_consumer("medium-blog", dataset)
        original = yaml.safe_load(legacy.read_text(encoding="utf-8"))
        original["consumer_repository"] = "DiogoRibeiro7/Medium-Blog"
        legacy.write_text(yaml.safe_dump(original), encoding="utf-8")
        lab = self.fixture.add_consumer(
            "medium-research-lab", dataset, registry_commit="c" * 40,
        )
        record = yaml.safe_load(lab.read_text(encoding="utf-8"))
        record["consumer_commit"] = "d" * 40
        record["evidence_url"] = (
            "https://github.com/DiogoRibeiro7/medium-research-lab/blob/"
            + "d" * 40
            + "/studies/statistics/example/evidence.json"
        )
        record["notes"] = "Synthetic test of indirect canonical lineage via curated tables."
        lab.write_text(yaml.safe_dump(record), encoding="utf-8")
        before = legacy.read_bytes()

        self.fixture.write_catalogs()
        self.assertEqual(self.errors(), [])
        self.assertEqual(legacy.read_bytes(), before)
        catalog = CONSUMER_CATALOG.build_catalog(self.fixture.root / "consumers")
        self.assertEqual(
            {item["consumer_id"] for item in catalog["relationships"]},
            {"medium-blog", "medium-research-lab"},
        )

    def test_consumer_schema_rejects_floating_registry_ref(self) -> None:
        self.fixture.add_canonical("example-dataset")
        self.fixture.add_consumer(
            "example-consumer",
            "example-dataset",
            registry_commit="main",
        )
        self.assertTrue(
            any(
                "schema violation" in msg and "registry_commit" in msg
                for msg in self.errors()
            )
        )

    def test_consumer_missing_canonical_dataset_fails(self) -> None:
        self.fixture.add_canonical("example-dataset")
        self.fixture.add_consumer(
            "example-consumer",
            "example-dataset",
            record_dataset_id="missing-dataset",
            path="datasets/missing-dataset/raw/example.csv",
        )
        self.assertTrue(
            any(
                "canonical dataset 'missing-dataset' does not exist" in msg
                for msg in self.errors()
            )
        )

    def test_consumer_path_must_match_dataset(self) -> None:
        self.fixture.add_canonical("example-dataset")
        self.fixture.add_consumer(
            "example-consumer",
            "example-dataset",
            path="datasets/other-dataset/raw/example.csv",
        )
        self.assertTrue(
            any("path must belong to canonical dataset" in msg for msg in self.errors())
        )

    def test_consumer_checksum_must_match_canonical_metadata(self) -> None:
        self.fixture.add_canonical("example-dataset")
        self.fixture.add_consumer(
            "example-consumer",
            "example-dataset",
            sha256="0" * 64,
        )
        self.assertTrue(
            any(
                "sha256 does not match canonical dataset metadata" in msg
                for msg in self.errors()
            )
        )

    def test_consumer_identity_must_match_directory_and_filename(self) -> None:
        self.fixture.add_canonical("example-dataset")
        self.fixture.add_consumer(
            "example-consumer",
            "example-dataset",
            consumer_id_value="other-consumer",
            filename="wrong-name.yaml",
        )
        errors = self.errors()
        self.assertTrue(any("consumer_id must match directory" in msg for msg in errors))
        self.assertTrue(any("filename must be 'example-dataset.yaml'" in msg for msg in errors))

    def test_duplicate_consumer_dataset_relationship_fails(self) -> None:
        self.fixture.add_canonical("example-dataset")
        first = self.fixture.add_consumer("example-consumer", "example-dataset")
        duplicate = first.parent / "duplicate.yaml"
        duplicate.write_text(first.read_text(encoding="utf-8"), encoding="utf-8")

        self.assertTrue(
            any("duplicate consumer/dataset relationship" in msg for msg in self.errors())
        )

    def test_consumer_record_at_root_is_rejected(self) -> None:
        consumers = self.fixture.root / "consumers"
        consumers.mkdir(parents=True)
        (consumers / "bad.yaml").write_text("schema_version: 1\n", encoding="utf-8")

        self.assertTrue(
            any("consumer records must live under" in msg for msg in self.errors())
        )

    def test_consumer_yml_extension_is_rejected(self) -> None:
        self.fixture.add_canonical("example-dataset")
        path = self.fixture.add_consumer(
            "example-consumer",
            "example-dataset",
            filename="example-dataset.yml",
        )

        self.assertTrue(path.exists())
        self.assertTrue(
            any("consumer records must use the .yaml extension" in msg for msg in self.errors())
        )

    def test_active_consumer_of_superseded_dataset_requires_migration_state(self) -> None:
        self.fixture.add_canonical("old", data=b"old\n")
        self.fixture.add_canonical("new", data=b"new\n")
        self.fixture.set_lifecycle(
            "old",
            {"status": "superseded", "superseded_by": "new"},
        )
        self.fixture.set_lifecycle(
            "new",
            {"status": "active", "supersedes": ["old"]},
        )
        self.fixture.add_consumer("consumer", "old")

        self.assertTrue(
            any("requires explicit migration state" in msg for msg in self.errors())
        )

    def test_planned_migration_must_target_preferred_replacement(self) -> None:
        for dataset_id, payload in (
            ("old", b"old\n"),
            ("new", b"new\n"),
            ("other", b"other\n"),
        ):
            self.fixture.add_canonical(dataset_id, data=payload)
        self.fixture.set_lifecycle(
            "old",
            {"status": "superseded", "superseded_by": "new"},
        )
        self.fixture.set_lifecycle(
            "new",
            {"status": "active", "supersedes": ["old"]},
        )
        self.fixture.add_consumer(
            "consumer",
            "old",
            migration={"status": "planned", "target_dataset_id": "other"},
        )

        self.assertTrue(
            any("planned migration target must be preferred replacement 'new'" in msg for msg in self.errors())
        )

    def test_retained_consumer_on_superseded_dataset_is_valid_with_rationale(self) -> None:
        self.fixture.add_canonical("old", data=b"old\n")
        self.fixture.add_canonical("new", data=b"new\n")
        self.fixture.set_lifecycle(
            "old",
            {"status": "superseded", "superseded_by": "new"},
        )
        self.fixture.set_lifecycle(
            "new",
            {"status": "active", "supersedes": ["old"]},
        )
        self.fixture.add_consumer(
            "consumer",
            "old",
            migration={
                "status": "retained",
                "target_dataset_id": "new",
                "rationale": "Historical reproduction still requires the old snapshot.",
            },
        )
        self.fixture.write_catalogs()

        self.assertEqual(self.errors(), [])

    def test_active_consumer_of_active_dataset_rejects_migration_state(self) -> None:
        self.fixture.add_canonical("dataset")
        self.fixture.add_consumer(
            "consumer",
            "dataset",
            migration={"status": "required"},
        )

        self.assertTrue(
            any("must not declare migration state" in msg for msg in self.errors())
        )

    def test_migrated_state_requires_deprecated_relationship(self) -> None:
        self.fixture.add_canonical("old", data=b"old\n")
        self.fixture.add_canonical("new", data=b"new\n")
        self.fixture.set_lifecycle(
            "old",
            {"status": "superseded", "superseded_by": "new"},
        )
        self.fixture.set_lifecycle(
            "new",
            {"status": "active", "supersedes": ["old"]},
        )
        self.fixture.add_consumer(
            "consumer",
            "old",
            migration={"status": "migrated", "target_dataset_id": "new"},
        )

        self.assertTrue(
            any("active consumer migration status must be one of" in msg for msg in self.errors())
        )

    def test_deprecated_relationship_accepts_migrated_state(self) -> None:
        self.fixture.add_canonical("old", data=b"old\n")
        self.fixture.add_canonical("new", data=b"new\n")
        self.fixture.set_lifecycle(
            "old",
            {"status": "superseded", "superseded_by": "new"},
        )
        self.fixture.set_lifecycle(
            "new",
            {"status": "active", "supersedes": ["old"]},
        )
        self.fixture.add_consumer(
            "consumer",
            "old",
            status="deprecated",
            migration={"status": "migrated", "target_dataset_id": "new"},
        )
        self.fixture.add_consumer("consumer", "new")
        self.fixture.write_catalogs()

        self.assertEqual(self.errors(), [])

    def test_migrated_state_requires_active_target_relationship(self) -> None:
        self.fixture.add_canonical("old", data=b"old\n")
        self.fixture.add_canonical("new", data=b"new\n")
        self.fixture.set_lifecycle(
            "old",
            {"status": "superseded", "superseded_by": "new"},
        )
        self.fixture.set_lifecycle(
            "new",
            {"status": "active", "supersedes": ["old"]},
        )
        self.fixture.add_consumer(
            "consumer",
            "old",
            status="deprecated",
            migration={"status": "migrated", "target_dataset_id": "new"},
        )

        self.assertTrue(
            any(
                "requires an active consumer relationship to target dataset 'new'"
                in msg
                for msg in self.errors()
            )
        )

    def test_deprecated_consumer_may_reference_missing_dataset(self) -> None:
        self.fixture.add_canonical("example-dataset")
        self.fixture.add_consumer(
            "example-consumer",
            "example-dataset",
            record_dataset_id="old-dataset",
            path="datasets/old-dataset/raw/example.csv",
            status="deprecated",
        )
        self.fixture.write_catalogs()
        self.assertEqual(self.errors(), [])

    def test_deprecated_consumer_path_still_matches_dataset_id(self) -> None:
        self.fixture.add_canonical("example-dataset")
        self.fixture.add_consumer(
            "example-consumer",
            "example-dataset",
            record_dataset_id="old-dataset",
            path="datasets/other-dataset/raw/example.csv",
            status="deprecated",
        )
        self.assertTrue(
            any("path must belong to canonical dataset" in msg for msg in self.errors())
        )

    def test_consumer_uppercase_yaml_extension_is_rejected(self) -> None:
        self.fixture.add_canonical("example-dataset")
        path = self.fixture.add_consumer(
            "example-consumer",
            "example-dataset",
            filename="example-dataset.YAML",
        )

        self.assertTrue(path.exists())
        self.assertTrue(
            any("consumer records must use the .yaml extension" in msg for msg in self.errors())
        )

    def test_consumer_template_matches_schema(self) -> None:
        template_dir = self.fixture.root / "templates"
        template_dir.mkdir()
        source = Path(__file__).resolve().parents[1] / "templates" / "consumer-dataset.yaml"
        (template_dir / "consumer-dataset.yaml").write_text(
            source.read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        self.fixture.write_catalogs()
        self.assertEqual(self.errors(), [])


    def test_broken_dataset_link_fails(self) -> None:
        self.fixture.write_catalogs()
        (self.fixture.root / "datasets" / "README.md").write_text(
            "[missing](missing.md)\n",
            encoding="utf-8",
        )
        self.assertTrue(any("broken relative link" in msg for msg in self.errors()))


class GitIndexInventoryTests(unittest.TestCase):
    """Ensure repository hygiene scans real Git-tracked file paths."""

    def test_tracked_files_are_split_on_nul_and_untracked_are_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            nested = root / "folder" / "name with spaces.txt"
            nested.parent.mkdir()
            nested.write_text("tracked\n", encoding="utf-8")
            (root / "ordinary.csv").write_text("x\n", encoding="utf-8")
            (root / "untracked.tmp").write_text("ignored\n", encoding="utf-8")
            subprocess.run(
                [
                    "git",
                    "-C",
                    str(root),
                    "add",
                    "--",
                    "folder/name with spaces.txt",
                    "ordinary.csv",
                ],
                check=True,
            )

            paths = {
                path.relative_to(root).as_posix()
                for path in VALIDATOR.repository_files(root)
            }
            self.assertEqual(paths, {"folder/name with spaces.txt", "ordinary.csv"})

    def test_tracked_forbidden_file_names_are_rejected_in_git_checkout(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            forbidden = ("src/module.pyc", "notes/unfinished.tmp", ".DS_Store")
            for relative in forbidden:
                generated = root / relative
                generated.parent.mkdir(parents=True, exist_ok=True)
                generated.write_bytes(b"generated")
            subprocess.run(
                ["git", "-C", str(root), "add", "--", *forbidden],
                check=True,
            )

            problems: list[VALIDATOR.Problem] = []
            VALIDATOR.validate_forbidden_files(root, problems)
            flagged = {
                relative
                for relative in forbidden
                if any(
                    relative in problem.message and problem.severity == "error"
                    for problem in problems
                )
            }
            self.assertEqual(flagged, set(forbidden))


if __name__ == "__main__":
    unittest.main()
