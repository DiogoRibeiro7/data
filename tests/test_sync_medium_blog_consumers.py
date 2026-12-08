"""Offline tests for deriving Medium-Blog consumer records from its data_sources contracts."""

from __future__ import annotations

import base64
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

import yaml

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "sync_medium_blog_consumers.py"
SPEC = importlib.util.spec_from_file_location("sync_medium_blog_consumers", SCRIPT)
assert SPEC and SPEC.loader
sync = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = sync
SPEC.loader.exec_module(sync)

REGISTRY_COMMIT = "a" * 40
HEAD = "b" * 40
CONTRACT_COMMIT = "c" * 40
OLD_COMMIT = "d" * 40
SHA_1 = "1" * 64
SHA_2 = "2" * 64
DATASET = "example-dataset-2026-12-05"


def contract(**overrides: Any) -> dict[str, Any]:
    raw: dict[str, Any] = {
        "schema_version": 1,
        "dataset": DATASET,
        "layer": "canonical",
        "repository": "DiogoRibeiro7/data",
        "commit": REGISTRY_COMMIT,
        "folder": "example-folder",
        "files": [
            {
                "path": "example-folder/data/a.csv",
                "url": f"https://raw.githubusercontent.com/DiogoRibeiro7/data/{REGISTRY_COMMIT}/datasets/{DATASET}/raw/a.csv",
                "sha256": SHA_1,
            },
            {"path": "raw/b.csv", "sha256": SHA_2},
        ],
    }
    raw.update(overrides)
    return raw


class FakeClient:
    """Answers the handful of REST paths the sync uses."""

    def __init__(self, contracts: dict[str, dict[str, Any]], on_branch: set[str]) -> None:
        self.contracts = contracts
        self.on_branch = on_branch

    def get_json(self, path: str) -> Any:
        base = "repos/DiogoRibeiro7/Medium-Blog/"
        assert path.startswith(base), path
        rest = path[len(base) :]
        if rest.startswith("commits/"):
            return {"sha": HEAD}
        if rest.startswith("contents/data_sources?"):
            return [{"type": "file", "name": name} for name in sorted(self.contracts)]
        if rest.startswith("contents/data_sources/"):
            name = rest.split("/", 2)[2].split("?", 1)[0]
            payload = json.dumps(self.contracts[name]).encode()
            return {"content": base64.b64encode(payload).decode()}
        if rest.startswith("commits?"):
            return [{"sha": CONTRACT_COMMIT}]
        if rest.startswith("compare/"):
            commit = rest.split("/", 1)[1].split("...", 1)[0]
            return {"status": "ahead" if commit in self.on_branch else "diverged"}
        raise AssertionError(f"unexpected path {path}")


class SyncTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        dataset_dir = self.root / "datasets" / DATASET
        dataset_dir.mkdir(parents=True)
        metadata = {"files": [{"path": "raw/a.csv", "sha256": SHA_1}, {"path": "raw/b.csv", "sha256": SHA_2}]}
        (dataset_dir / "metadata.yaml").write_text(yaml.safe_dump(metadata), encoding="utf-8")
        self.records = self.root / "consumers" / "medium-blog"
        self.records.mkdir(parents=True)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def run_sync(self, contracts: dict[str, dict[str, Any]], on_branch: set[str] | None = None) -> Any:
        runner = sync.Sync(FakeClient(contracts, on_branch or set()), self.root, "main")
        return runner, runner.plan()

    def test_registry_path_prefers_raw_url(self) -> None:
        parsed = sync.parse_contract("x.json", contract())
        self.assertEqual(
            [path for path, _ in parsed.files],
            [f"datasets/{DATASET}/raw/a.csv", f"datasets/{DATASET}/raw/b.csv"],
        )

    def test_single_file_contract_shape(self) -> None:
        parsed = sync.parse_contract(
            "x.json", {"dataset": DATASET, "commit": REGISTRY_COMMIT, "path": "raw/a.csv", "sha256": SHA_1}
        )
        self.assertEqual(parsed.files, ((f"datasets/{DATASET}/raw/a.csv", SHA_1),))

    def test_missing_record_is_created_from_the_contract_commit(self) -> None:
        runner, plan = self.run_sync({f"{DATASET}.json": contract()})
        self.assertEqual(list(plan.create), [DATASET])
        record = plan.create[DATASET]
        self.assertEqual(record["consumer_commit"], CONTRACT_COMMIT)
        self.assertEqual(record["registry_commit"], REGISTRY_COMMIT)
        self.assertEqual(record["path"], f"datasets/{DATASET}/raw/a.csv")
        self.assertTrue(record["evidence_url"].endswith(f"/blob/{CONTRACT_COMMIT}/data_sources/{DATASET}.json"))
        self.assertTrue(record["notes"].startswith(sync.MARKER))
        runner.write(plan)
        written = yaml.safe_load((self.records / f"{DATASET}.yaml").read_text(encoding="utf-8"))
        self.assertEqual(written, record)

    def test_medium_blog_sync_preserves_independent_lab_record(self) -> None:
        """Creating and updating Medium-Blog records must not change lab records."""
        lab = self.root / "consumers" / "medium-research-lab" / f"{DATASET}.yaml"
        lab.parent.mkdir(parents=True)
        record = {
            "schema_version": 1,
            "status": "active",
            "consumer_id": "medium-research-lab",
            "consumer_repository": "DiogoRibeiro7/medium-research-lab",
            "dataset_id": DATASET,
            "registry_layer": "canonical",
            "registry_repository": "DiogoRibeiro7/data",
            "registry_commit": REGISTRY_COMMIT,
            "path": f"datasets/{DATASET}/raw/a.csv",
            "sha256": SHA_1,
            "consumer_commit": OLD_COMMIT,
            "notes": "Independent synthetic test relationship.",
        }
        lab.write_text(yaml.safe_dump(record), encoding="utf-8")
        before = lab.read_bytes()

        runner, plan = self.run_sync({f"{DATASET}.json": contract()})
        self.assertEqual(list(plan.create), [DATASET])
        runner.write(plan)
        self.assertEqual(lab.read_bytes(), before)

        updated = contract(files=[{"path": "raw/b.csv", "sha256": SHA_2}])
        runner, plan = self.run_sync({f"{DATASET}.json": updated})
        self.assertEqual(list(plan.update), [DATASET])
        runner.write(plan)
        self.assertEqual(lab.read_bytes(), before)
        legacy = yaml.safe_load(
            (self.records / f"{DATASET}.yaml").read_text(encoding="utf-8")
        )
        self.assertEqual(legacy["consumer_id"], "medium-blog")
        self.assertEqual(legacy["path"], f"datasets/{DATASET}/raw/b.csv")
        self.assertEqual(legacy["sha256"], SHA_2)

    def test_existing_record_on_the_branch_is_left_alone(self) -> None:
        existing = sync.build_record(
            DATASET, [sync.parse_contract(f"{DATASET}.json", contract())],
            {f"datasets/{DATASET}/raw/a.csv": SHA_1, f"datasets/{DATASET}/raw/b.csv": SHA_2}, None, OLD_COMMIT,
        )
        (self.records / f"{DATASET}.yaml").write_text(sync.render_record(existing), encoding="utf-8")
        _, plan = self.run_sync({f"{DATASET}.json": contract()}, on_branch={OLD_COMMIT})
        self.assertEqual(plan.unchanged, [DATASET])
        self.assertFalse(plan.pending)

    def test_unmerged_consumer_commit_is_replaced_and_hand_notes_kept(self) -> None:
        existing = {
            "schema_version": 1, "status": "active", "consumer_id": "medium-blog",
            "consumer_repository": "DiogoRibeiro7/Medium-Blog", "dataset_id": DATASET,
            "registry_layer": "canonical", "registry_repository": "DiogoRibeiro7/data",
            "registry_commit": REGISTRY_COMMIT, "path": f"datasets/{DATASET}/raw/b.csv", "sha256": SHA_2,
            "consumer_commit": OLD_COMMIT, "evidence_url": "https://example.invalid", "notes": "Written by hand.",
        }
        (self.records / f"{DATASET}.yaml").write_text(yaml.safe_dump(existing), encoding="utf-8")
        _, plan = self.run_sync({f"{DATASET}.json": contract()})
        record = plan.update[DATASET]
        self.assertEqual(record["consumer_commit"], CONTRACT_COMMIT)
        self.assertEqual(record["path"], f"datasets/{DATASET}/raw/b.csv")
        self.assertEqual(record["notes"], "Written by hand.")

    def test_invalid_and_partly_stale_contracts(self) -> None:
        stale = contract()
        stale["files"][1]["sha256"] = "9" * 64
        contracts = {
            f"{DATASET}.json": stale,
            "broken.json": contract(commit="abc123"),
            "elsewhere.json": contract(layer="external"),
        }
        _, plan = self.run_sync(contracts)
        self.assertIn("broken.json", plan.skipped)
        self.assertIn("elsewhere.json", plan.skipped)
        self.assertIn(f"{DATASET}.json", plan.warnings)
        self.assertEqual(plan.create[DATASET]["path"], f"datasets/{DATASET}/raw/a.csv")

    def test_contract_without_matching_bytes_is_skipped(self) -> None:
        bad = contract()
        for entry in bad["files"]:
            entry["sha256"] = "9" * 64
        _, plan = self.run_sync({f"{DATASET}.json": bad})
        self.assertIn(f"{DATASET}.json", plan.skipped)
        self.assertFalse(plan.pending)

    def test_two_contracts_for_one_dataset(self) -> None:
        second = contract(folder="second-folder", files=[{"path": "raw/b.csv", "sha256": SHA_2}])
        contracts = {"z-second.json": second, "a-first.json": contract()}
        runner, plan = self.run_sync(contracts)
        record = plan.create[DATASET]
        # No contract is named after the dataset, so the first by name is the primary one.
        self.assertTrue(record["evidence_url"].endswith(f"/blob/{CONTRACT_COMMIT}/data_sources/a-first.json"))
        self.assertEqual(record["path"], f"datasets/{DATASET}/raw/a.csv")
        self.assertIn("from data_sources/a-first.json", record["notes"])
        self.assertIn("Folder example-folder reads 2 file(s)", record["notes"])
        self.assertIn("Folder second-folder reads 1 file(s)", record["notes"])
        self.assertLess(record["notes"].index("a-first.json"), record["notes"].index("z-second.json"))
        named = {**contracts, f"{DATASET}.json": contract(folder="named-folder")}
        _, plan = self.run_sync(named)
        self.assertTrue(plan.create[DATASET]["evidence_url"].endswith(f"/data_sources/{DATASET}.json"))
        runner.write(plan)
        written = yaml.safe_load((self.records / f"{DATASET}.yaml").read_text(encoding="utf-8"))
        self.assertEqual(written, plan.create[DATASET])

    def test_stale_branch_sentence_is_dropped_from_hand_notes(self) -> None:
        notes = (
            "Reads two files and compares the output. Consumer commit on branch some-folder of Medium-Blog\n"
            "(not yet merged). Kept by hand."
        )
        existing = {
            "schema_version": 1, "status": "active", "consumer_id": "medium-blog",
            "consumer_repository": "DiogoRibeiro7/Medium-Blog", "dataset_id": DATASET,
            "registry_layer": "canonical", "registry_repository": "DiogoRibeiro7/data",
            "registry_commit": REGISTRY_COMMIT, "path": f"datasets/{DATASET}/raw/b.csv", "sha256": SHA_2,
            "consumer_commit": OLD_COMMIT, "evidence_url": "https://example.invalid", "notes": notes,
        }
        (self.records / f"{DATASET}.yaml").write_text(yaml.safe_dump(existing), encoding="utf-8")
        _, plan = self.run_sync({f"{DATASET}.json": contract()})
        self.assertEqual(
            plan.update[DATASET]["notes"], "Reads two files and compares the output. Kept by hand."
        )

    def test_commit_and_checksums_must_be_lowercase_hex(self) -> None:
        with self.assertRaises(ValueError):
            sync.parse_contract("x.json", contract(commit="A" * 40))
        with self.assertRaises(ValueError):
            sync.parse_contract("x.json", contract(commit="g" * 40))
        upper = contract()
        upper["files"][0]["sha256"] = "F" * 64
        with self.assertRaises(ValueError):
            sync.parse_contract("x.json", upper)

    def test_check_reports_unreadable_contracts_apart_from_drift(self) -> None:
        class Unreachable:
            def __init__(self, token: str | None) -> None:
                pass

            def get_json(self, path: str) -> Any:
                raise RuntimeError("HTTP 503")

        original = sync.UrllibClient
        sync.UrllibClient = Unreachable
        try:
            self.assertEqual(sync.main(["--root", str(self.root), "--check"]), 2)
        finally:
            sync.UrllibClient = original


if __name__ == "__main__":
    unittest.main()
