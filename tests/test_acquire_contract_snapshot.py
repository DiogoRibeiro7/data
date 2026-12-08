"""Offline checks for storing a consumer contract as a snapshot dataset."""

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import yaml

import scripts.acquire_contract_snapshot as acs
from scripts.acquire_contract_snapshot import acquire, select, stored_name, undo

FILES = {"https://host/a.zip": b"zip-bytes", "https://host/b.csv": b"x,y\n1,2\n"}
OTHER = {"dataset_id": "other-dataset", "rationale": "Kept."}


def setup(root: Path, redistribution: str = "allowed") -> dict:
    (root / "reports").mkdir()
    (root / "reports" / "canonical-adoption-policy.json").write_text(
        json.dumps({"baseline": {"snapshot": "s", "dataset_ids": ["x"]}, "exemptions": [OTHER]}, indent=2) + "\n"
    )
    (root / ".gitattributes").write_text("*.csv text eol=lf\n")
    record = root / "external" / "demo-source"
    record.mkdir(parents=True)
    record.joinpath("metadata.yaml").write_text(
        yaml.safe_dump(
            {
                "title": "Demo source",
                "publisher": "Demo publisher",
                "source_url": "https://host/",
                "redistribution": redistribution,
                "license": {"name": "CC BY 4.0", "url": "https://creativecommons.org/licenses/by/4.0/"},
                "consumers": ["medium-blog/demo"],
            }
        )
    )
    contract = {
        "files": [
            {"path": "raw/sale/a.zip", "url": "https://host/a.zip", "sha256": hashlib.sha256(FILES["https://host/a.zip"]).hexdigest()},
            {"path": "data/b.csv", "url": "https://host/b.csv", "sha256": hashlib.sha256(FILES["https://host/b.csv"]).hexdigest()},
        ]
    }
    return {
        "request": {"dataset_id": "demo-source-2026-12-02", "external_record": "demo-source", "contract_url": "https://host/contract.json", "domain": ["economics"]},
        "contract": contract,
    }


def fetcher(contract: dict, files: dict):
    def fetch(url: str) -> bytes:
        return json.dumps(contract).encode() if url.endswith("contract.json") else files[url]

    return fetch


class TestAcquireSnapshot(unittest.TestCase):
    def test_stored_name_drops_raw_and_data(self) -> None:
        self.assertEqual(stored_name("raw/Italiandata.csv"), "Italiandata.csv")
        self.assertEqual(stored_name("boem/231/data.zip"), "boem/231/data.zip")
        self.assertEqual(stored_name("data/raw/x.json"), "x.json")

    def test_matching_files_are_stored_with_record(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            s = setup(root)
            result = acquire(s["request"], root=root, fetch=fetcher(s["contract"], FILES), today="2026-12-02")
            self.assertEqual(result["revised"], [])
            target = root / "datasets" / "demo-source-2026-12-02"
            self.assertEqual((target / "raw/sale/a.zip").read_bytes(), b"zip-bytes")
            meta = yaml.safe_load((target / "metadata.yaml").read_text())
            self.assertEqual([f["path"] for f in meta["files"]], ["raw/sale/a.zip", "raw/b.csv"])
            self.assertEqual(meta["license"]["redistribution"], "allowed")
            self.assertIn("datasets/demo-source-2026-12-02/raw/** -text", (root / ".gitattributes").read_text())
            exemptions = json.loads((root / "reports" / "canonical-adoption-policy.json").read_text())["exemptions"]
            self.assertEqual([x["dataset_id"] for x in exemptions], ["other-dataset", "demo-source-2026-12-02"])
            self.assertIn("medium-blog/demo", exemptions[1]["rationale"])

    def test_undo_removes_folder_attribute_and_exemption_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            s = setup(root)
            acquire(s["request"], root=root, fetch=fetcher(s["contract"], FILES), today="2026-12-02")
            undo("demo-source-2026-12-02", root=root)
            self.assertFalse((root / "datasets" / "demo-source-2026-12-02").exists())
            self.assertEqual((root / ".gitattributes").read_text(), "*.csv text eol=lf\n")
            policy = json.loads((root / "reports" / "canonical-adoption-policy.json").read_text())
            self.assertEqual(policy["exemptions"], [OTHER])

    def test_revised_file_stops_without_writing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            s = setup(root)
            changed = dict(FILES, **{"https://host/b.csv": b"x,y\n1,3\n"})
            with self.assertRaises(SystemExit):
                acquire(s["request"], root=root, fetch=fetcher(s["contract"], changed), today="2026-12-02")
            self.assertFalse((root / "datasets").exists())

    def test_revised_file_stored_when_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            s = setup(root)
            s["request"]["allow_revised"] = True
            changed = dict(FILES, **{"https://host/b.csv": b"x,y\n1,3\n"})
            result = acquire(s["request"], root=root, fetch=fetcher(s["contract"], changed), today="2026-12-02")
            self.assertEqual(len(result["revised"]), 1)

    def test_path_prefixes_keep_one_source(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            s = setup(root)
            s["request"]["paths"] = ["data/"]
            acquire(s["request"], root=root, fetch=fetcher(s["contract"], FILES), today="2026-12-02")
            meta = yaml.safe_load((root / "datasets" / "demo-source-2026-12-02" / "metadata.yaml").read_text())
            self.assertEqual([f["path"] for f in meta["files"]], ["raw/b.csv"])
            self.assertIn("1 files", meta["description"])

    def test_unmatched_prefix_is_refused(self) -> None:
        items = [{"path": "ec/a.json"}, {"path": "om/b.csv"}]
        self.assertEqual(select(items, None), items)
        self.assertEqual(select(items, ["om/"]), [{"path": "om/b.csv"}])
        with self.assertRaises(SystemExit):
            select(items, ["eia930/"])

    def test_allowed_with_attribution_is_storable(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            s = setup(root, redistribution="allowed-with-attribution")
            acquire(s["request"], root=root, fetch=fetcher(s["contract"], FILES), today="2026-12-02")
            self.assertTrue((root / "datasets" / "demo-source-2026-12-02" / "raw" / "b.csv").exists())

    def test_restricted_source_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            s = setup(root, redistribution="unresolved")
            with self.assertRaises(SystemExit):
                acquire(s["request"], root=root, fetch=fetcher(s["contract"], FILES), today="2026-12-02")


if __name__ == "__main__":
    unittest.main()

    def test_large_file_needs_review_flag(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            s = setup(root)
            limit = acs.REVIEW_LARGE_FILE_BYTES
            acs.REVIEW_LARGE_FILE_BYTES = 5
            try:
                with self.assertRaises(SystemExit):
                    acquire(s["request"], root=root, fetch=fetcher(s["contract"], FILES), today="2026-12-02")
                self.assertFalse((root / "datasets" / "demo-source-2026-12-02").exists())
                request = dict(s["request"], large_file_reviewed=True)
                acquire(request, root=root, fetch=fetcher(s["contract"], FILES), today="2026-12-02")
            finally:
                acs.REVIEW_LARGE_FILE_BYTES = limit
            meta = yaml.safe_load((root / "datasets" / "demo-source-2026-12-02" / "metadata.yaml").read_text())
            self.assertTrue(all(f.get("large_file_reviewed") is True for f in meta["files"]))
