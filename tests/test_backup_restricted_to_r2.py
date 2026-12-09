"""Offline checks for the private R2 backups of restricted sources."""

import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import yaml

from scripts.mirror_to_r2 import Budget
from scripts.backup_restricted_to_r2 import back_up, key_for, load_requests, manifest_key, restore

FILES = {"https://host/a.xlsx": b"xlsx-bytes", "https://host/b.dta": b"dta-bytes"}
CONTRACT_URL = "https://raw.example/commit/data_sources/demo.json"


class Missing(Exception):
    response = {"Error": {"Code": "404"}}


class FakeBucket:
    def __init__(self) -> None:
        self.objects: dict[str, bytes] = {}

    def head_object(self, Bucket: str, Key: str) -> dict:
        if Key not in self.objects:
            raise Missing()
        return {"ContentLength": len(self.objects[Key])}

    def put_object(self, Bucket: str, Key: str, Body: bytes, **_: object) -> None:
        self.objects[Key] = Body

    def get_object(self, Bucket: str, Key: str) -> dict:
        return {"Body": io.BytesIO(self.objects[Key])}

    def list_objects_v2(self, Bucket: str, ContinuationToken: str | None = None, **_: object) -> dict:
        keys = sorted(self.objects)
        start = int(ContinuationToken or 0)
        page = keys[start:start + 2]
        more = start + 2 < len(keys)
        out = {"Contents": [{"Key": k, "Size": len(self.objects[k])} for k in page], "IsTruncated": more}
        if more:
            out["NextContinuationToken"] = str(start + 2)
        return out


def setup(root: Path) -> dict:
    record = root / "external" / "demo-source"
    record.mkdir(parents=True)
    record.joinpath("metadata.yaml").write_text(yaml.safe_dump(
        {"redistribution": "unresolved", "license": {"name": "No licence stated", "url": "https://host/"}}))
    (root / "private-backups").mkdir()
    request = {"external_record": "demo-source", "contract_url": CONTRACT_URL, "reason": "No licence stated."}
    (root / "private-backups" / "demo-source.json").write_text(json.dumps(request))
    contract = {"files": [{"path": "raw/a.xlsx", "url": "https://host/a.xlsx", "bytes": len(FILES["https://host/a.xlsx"]),
                           "sha256": hashlib.sha256(FILES["https://host/a.xlsx"]).hexdigest()},
                          {"path": "raw/b.dta", "url": "https://host/b.dta", "bytes": len(FILES["https://host/b.dta"]),
                           "sha256": hashlib.sha256(FILES["https://host/b.dta"]).hexdigest()}]}
    return {"request": request, "contract": contract}


def fetcher(contract: dict, files: dict, calls: list | None = None):
    def fetch(url: str) -> bytes:
        if calls is not None:
            calls.append(url)
        return json.dumps(contract).encode() if url == CONTRACT_URL else files[url]

    return fetch


class TestRestrictedBackup(unittest.TestCase):
    def test_stores_matching_files_under_restricted_prefix(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            s = setup(root)
            self.assertEqual(load_requests(root), [s["request"]])
            bucket = FakeBucket()
            result = back_up(bucket, "b", s["request"], root=root, fetch=fetcher(s["contract"], FILES), today="2026-12-02")
            self.assertEqual((result["stored"], result["differs"], result["failed"]), (["raw/a.xlsx", "raw/b.dta"], [], []))
            sha = hashlib.sha256(b"xlsx-bytes").hexdigest()
            self.assertEqual(bucket.objects[key_for(sha)], b"xlsx-bytes")
            self.assertTrue(key_for(sha).startswith("restricted/sha256/"))
            manifest = json.loads(bucket.objects[manifest_key("demo-source")])
            self.assertEqual(manifest["licence"]["redistribution"], "unresolved")
            self.assertEqual(manifest["files"][0]["source_url"], "https://host/a.xlsx")

    def test_paths_keep_only_the_named_source(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            s = setup(root)
            bucket = FakeBucket()
            calls: list = []
            request = dict(s["request"], paths=["raw/b"])
            result = back_up(bucket, "b", request, root=root, fetch=fetcher(s["contract"], FILES, calls))
            self.assertEqual(result["stored"], ["raw/b.dta"])
            self.assertNotIn("https://host/a.xlsx", calls)
            with self.assertRaises(SystemExit):
                back_up(bucket, "b", dict(request, paths=["tts/"]), root=root, fetch=fetcher(s["contract"], FILES))

    def test_second_run_downloads_nothing_but_the_contract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            s = setup(root)
            bucket = FakeBucket()
            back_up(bucket, "b", s["request"], root=root, fetch=fetcher(s["contract"], FILES))
            calls: list = []
            result = back_up(bucket, "b", s["request"], root=root, fetch=fetcher(s["contract"], FILES, calls), verify_all=True)
            self.assertEqual((result["stored"], len(result["present"]), result["failed"]), ([], 2, []))
            self.assertEqual(calls, [CONTRACT_URL])

    def test_changed_upstream_file_is_reported_not_stored(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            s = setup(root)
            bucket = FakeBucket()
            changed = dict(FILES, **{"https://host/b.dta": b"revised"})
            result = back_up(bucket, "b", s["request"], root=root, fetch=fetcher(s["contract"], changed))
            self.assertEqual(result["stored"], ["raw/a.xlsx"])
            self.assertEqual(len(result["differs"]), 1)
            self.assertNotIn(key_for(hashlib.sha256(b"revised").hexdigest()), bucket.objects)

    def test_unreachable_host_is_reported_and_other_files_continue(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            s = setup(root)
            bucket = FakeBucket()
            inner = fetcher(s["contract"], FILES)

            def fetch(url: str) -> bytes:
                if url == "https://host/a.xlsx":
                    raise RuntimeError("HTTP Error 403: Forbidden")
                return inner(url)

            result = back_up(bucket, "b", s["request"], root=root, fetch=fetch)
            self.assertEqual(result["stored"], ["raw/b.dta"])
            self.assertEqual(len(result["unreachable"]), 1)
            self.assertIn("403", result["unreachable"][0])
            manifest = json.loads(bucket.objects[manifest_key("demo-source")])
            self.assertEqual([f["path"] for f in manifest["files"]], ["raw/b.dta"])

    def test_file_uploaded_by_hand_is_found_and_listed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            s = setup(root)
            bucket = FakeBucket()
            for body in FILES.values():
                bucket.objects[key_for(hashlib.sha256(body).hexdigest())] = body
            calls: list = []
            result = back_up(bucket, "b", s["request"], root=root, fetch=fetcher(s["contract"], FILES, calls), verify_all=True)
            self.assertEqual((len(result["present"]), result["failed"], calls), (2, [], [CONTRACT_URL]))
            self.assertEqual(len(json.loads(bucket.objects[manifest_key("demo-source")])["files"]), 2)

    def test_file_past_the_storage_cap_is_not_downloaded(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            s = setup(root)
            bucket = FakeBucket()
            calls: list = []
            budget = Budget(used=0, limit=len(b"xlsx-bytes"))
            result = back_up(bucket, "b", s["request"], root=root, fetch=fetcher(s["contract"], FILES, calls), budget=budget)
            self.assertEqual(result["stored"], ["raw/a.xlsx"])
            self.assertEqual(len(result["over_budget"]), 1)
            self.assertNotIn("https://host/b.dta", calls)

    def test_restore_writes_contract_paths_and_checks_hashes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            s = setup(root)
            bucket = FakeBucket()
            back_up(bucket, "b", s["request"], root=root, fetch=fetcher(s["contract"], FILES))
            written = restore(bucket, "b", "demo-source", root / "out")
            self.assertEqual((root / "out" / "raw" / "b.dta").read_bytes(), b"dta-bytes")
            self.assertEqual(len(written), 2)
            bucket.objects[key_for(hashlib.sha256(b"dta-bytes").hexdigest())] = b"tampered"
            with self.assertRaises(SystemExit):
                restore(bucket, "b", "demo-source", root / "out2")


if __name__ == "__main__":
    unittest.main()
