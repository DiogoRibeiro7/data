"""Offline checks for the R2 mirror, with an in-memory stand-in for the S3 client."""

import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import yaml

from scripts.mirror_to_r2 import inventory, key_for, manifest, mirror, publish_manifest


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


if __name__ == "__main__":
    unittest.main()
