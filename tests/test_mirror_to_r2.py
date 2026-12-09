"""Offline checks for the R2 mirror, with an in-memory stand-in for the S3 client."""

import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import yaml

from scripts.mirror_to_r2 import Budget, bucket_bytes, inventory, key_for, main, manifest, mirror, publish_manifest


class Missing(Exception):
    response = {"Error": {"Code": "404"}}


class FakeBucket:
    def __init__(self) -> None:
        self.objects: dict[str, bytes] = {}
        self.puts = 0

    def head_object(self, Bucket: str, Key: str) -> dict:
        if Key not in self.objects:
            raise Missing()
        return {"ContentLength": len(self.objects[Key])}

    def put_object(self, Bucket: str, Key: str, Body: bytes, **_: object) -> None:
        self.objects[Key] = Body
        self.puts += 1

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


def make_registry(root: Path, files: dict[str, dict[str, bytes]]) -> None:
    for dataset_id, contents in files.items():
        folder = root / "datasets" / dataset_id
        entries = []
        for name, body in contents.items():
            (folder / "raw").mkdir(parents=True, exist_ok=True)
            (folder / "raw" / name).write_bytes(body)
            entries.append({"path": f"raw/{name}", "sha256": hashlib.sha256(body).hexdigest()})
        (folder / "metadata.yaml").write_text(yaml.safe_dump({"id": dataset_id, "files": entries}))


class TestMirror(unittest.TestCase):
    def test_uploads_once_per_hash_and_skips_on_rerun(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_registry(root, {"a": {"x.csv": b"1,2\n", "y.zip": b"zip"}, "b": {"same.csv": b"1,2\n"}})
            items = inventory(root)
            self.assertEqual(len(items), 3)
            bucket = FakeBucket()
            first = mirror(bucket, "b", items, root=root)
            self.assertEqual((len(first["uploaded"]), first["objects"], first["failed"]), (2, 2, []))
            self.assertEqual(bucket.objects[key_for(hashlib.sha256(b"zip").hexdigest())], b"zip")
            second = mirror(bucket, "b", items, root=root, verify_all=True)
            self.assertEqual((second["uploaded"], len(second["present"]), second["verified"]), ([], 2, 2))
            self.assertEqual(bucket.puts, 2)

    def test_upload_past_the_storage_cap_is_refused_and_reported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_registry(root, {"a": {"x.csv": b"1,2\n", "y.zip": b"zip-bytes-longer"}})
            bucket = FakeBucket()
            bucket.objects["restricted/sha256/other"] = b"0123456789"
            budget = Budget(bucket_bytes(bucket, "b"), limit=16)
            result = mirror(bucket, "b", inventory(root), root=root, budget=budget)
            self.assertEqual(len(result["uploaded"]), 1)
            self.assertEqual(len(result["over_budget"]), 1)
            self.assertIn("16", result["over_budget"][0])
            self.assertLessEqual(budget.used, 16)
            self.assertEqual(bucket.puts, 1)

    def test_bucket_size_counts_every_page(self) -> None:
        bucket = FakeBucket()
        for i in range(5):
            bucket.objects[f"k{i}"] = b"x" * (i + 1)
        self.assertEqual(bucket_bytes(bucket, "b"), 15)

    def test_wrong_size_in_bucket_is_replaced(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_registry(root, {"a": {"x.csv": b"1,2\n"}})
            items = inventory(root)
            bucket = FakeBucket()
            bucket.objects[key_for(items[0]["sha256"])] = b"truncated-or-other"
            result = mirror(bucket, "b", items, root=root)
            self.assertEqual(len(result["replaced"]), 1)
            self.assertEqual(bucket.objects[key_for(items[0]["sha256"])], b"1,2\n")

    def test_corrupt_object_of_same_size_is_reported_by_full_check(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_registry(root, {"a": {"x.csv": b"1,2\n"}})
            items = inventory(root)
            bucket = FakeBucket()
            bucket.objects[key_for(items[0]["sha256"])] = b"1,3\n"
            self.assertEqual(mirror(bucket, "b", items, root=root)["failed"], [])
            self.assertEqual(len(mirror(bucket, "b", items, root=root, verify_all=True)["failed"]), 1)

    def test_local_mismatch_stops_before_any_upload(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_registry(root, {"a": {"x.csv": b"1,2\n"}})
            (root / "datasets" / "a" / "raw" / "x.csv").write_bytes(b"changed\n")
            with self.assertRaises(SystemExit):
                inventory(root)

    def test_manifest_maps_paths_to_keys(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_registry(root, {"a": {"x.csv": b"1,2\n"}})
            bucket = FakeBucket()
            doc = manifest(inventory(root), "abc123")
            keys = publish_manifest(bucket, "b", doc)
            self.assertEqual(keys, ["manifests/abc123.json", "manifests/latest.json"])
            stored = json.loads(bucket.objects["manifests/latest.json"])
            self.assertEqual(stored["files"][0]["path"], "datasets/a/raw/x.csv")
            self.assertEqual(stored["files"][0]["key"], key_for(hashlib.sha256(b"1,2\n").hexdigest()))

    def test_failed_mirror_does_not_publish_either_manifest(self) -> None:
        """A failed checksum result must not replace the last accepted pointers."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_registry(root, {"a": {"x.csv": b"1,2\n"}})
            items = inventory(root)
            bucket = FakeBucket()
            bucket.objects[key_for(items[0]["sha256"])] = b"1,3\n"
            bucket.objects["manifests/latest.json"] = b"prior accepted manifest"
            result = mirror(bucket, "b", items, root=root, verify_all=True)
            self.assertEqual(len(result["failed"]), 1)
            self.assertEqual(result["verified"], 0)
            with (
                patch("scripts.mirror_to_r2.inventory", return_value=items),
                patch("scripts.mirror_to_r2.client_from_env", return_value=(bucket, "b")),
                patch("scripts.mirror_to_r2.mirror", return_value=result),
                patch("scripts.mirror_to_r2.publish_manifest") as publish,
                patch.dict("os.environ", {"GITHUB_STEP_SUMMARY": ""}),
            ):
                self.assertEqual(main(["--verify-all"]), 1)
                publish.assert_not_called()
            self.assertEqual(bucket.objects["manifests/latest.json"], b"prior accepted manifest")
            self.assertEqual(bucket.puts, 0)

    def test_audit_only_reports_missing_and_corrupt_objects_without_writes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_registry(root, {"a": {"x.csv": b"good", "y.csv": b"missing", "z.csv": b"size"}})
            items = inventory(root)
            bucket = FakeBucket()
            by_path = {Path(item["path"]).name: item for item in items}
            bucket.objects[key_for(by_path["x.csv"]["sha256"])] = b"evil"
            bucket.objects[key_for(by_path["z.csv"]["sha256"])] = b"wrong size"
            before = dict(bucket.objects)
            result = mirror(bucket, "b", items, root=root, audit_only=True)
            self.assertEqual(result["verification_mode"], "full")
            self.assertEqual(len(result["failed"]), 3)
            self.assertEqual(result["verified"], 0)
            self.assertEqual(bucket.objects, before)
            self.assertEqual(bucket.puts, 0)

    def test_successful_audit_does_not_publish_manifests(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_registry(root, {"a": {"x.csv": b"good"}})
            items = inventory(root)
            bucket = FakeBucket()
            bucket.objects[key_for(items[0]["sha256"])] = b"good"
            with (
                patch("scripts.mirror_to_r2.inventory", return_value=items),
                patch("scripts.mirror_to_r2.client_from_env", return_value=(bucket, "b")),
                patch("scripts.mirror_to_r2.publish_manifest") as publish,
                patch.dict("os.environ", {"GITHUB_STEP_SUMMARY": ""}),
            ):
                self.assertEqual(main(["--audit-only"]), 0)
                publish.assert_not_called()
            self.assertEqual(bucket.puts, 0)

    def test_changed_local_bytes_are_not_uploaded(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_registry(root, {"a": {"x.csv": b"good"}})
            items = inventory(root)
            (root / items[0]["path"]).write_bytes(b"evil")
            bucket = FakeBucket()
            result = mirror(bucket, "b", items, root=root)
            self.assertEqual(len(result["failed"]), 1)
            self.assertEqual(bucket.puts, 0)


if __name__ == "__main__":
    unittest.main()
