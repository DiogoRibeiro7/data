"""Offline checks for the AMECO release watch."""

import hashlib
import io
import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts.check_ameco_release import compare, latest_snapshot, run


def make_zip(members: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, data in members.items():
            z.writestr(zipfile.ZipInfo(name, date_time=(2026, 11, 24, 0, 0, 0)), data)
    return buf.getvalue()


def write_snapshot(root: Path, dataset_id: str, retrieved: str, data: bytes) -> None:
    folder = root / "datasets" / dataset_id
    (folder / "raw").mkdir(parents=True)
    (folder / "raw" / "ameco0.zip").write_bytes(data)
    (folder / "metadata.yaml").write_text(
        f"id: {dataset_id}\n"
        f"source:\n  url: https://example.org/ameco0.zip\n  retrieved_at: '{retrieved}'\n"
        f"files:\n- path: raw/ameco0.zip\n  sha256: {hashlib.sha256(data).hexdigest()}\n",
        encoding="utf-8",
    )


class TestAmecoWatch(unittest.TestCase):
    def test_identical_file_is_not_a_change(self) -> None:
        data = make_zip({"AMECO1.TXT": b"a", "AMECO2.TXT": b"b"})
        result = compare(data, data)
        self.assertFalse(result["changed"])
        self.assertEqual(result["modified"], [])

    def test_member_changes_are_listed(self) -> None:
        old = make_zip({"AMECO1.TXT": b"a", "AMECO2.TXT": b"b"})
        new = make_zip({"AMECO1.TXT": b"a", "AMECO2.TXT": b"c", "AMECO3.TXT": b"d"})
        result = compare(old, new)
        self.assertTrue(result["changed"])
        self.assertEqual(result["modified"], ["AMECO2.TXT"])
        self.assertEqual(result["added"], ["AMECO3.TXT"])
        self.assertEqual(result["removed"], [])

    def test_latest_snapshot_is_the_newest_retrieval(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_snapshot(root, "ec-ameco-autumn-2026-2026-11-27", "2026-12-01", make_zip({"A.TXT": b"1"}))
            write_snapshot(root, "ec-ameco-spring-2027-2027-05-15", "2027-05-20", make_zip({"A.TXT": b"2"}))
            self.assertEqual(latest_snapshot(root).dataset_id, "ec-ameco-spring-2027-2027-05-15")

    def test_run_reports_a_new_release_without_network(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stored = make_zip({"AMECO1.TXT": b"a"})
            write_snapshot(root, "ec-ameco-autumn-2026-2026-11-27", "2026-12-01", stored)
            live = make_zip({"AMECO1.TXT": b"b"})
            _, result, text = run(fetch=lambda url: live, root=root)
            self.assertTrue(result["changed"])
            self.assertIn("differs from the stored snapshot", text)
            _, same, text = run(fetch=lambda url: stored, root=root)
            self.assertFalse(same["changed"])
            self.assertIn("Nothing to do", text)

    def test_corrupt_snapshot_stops(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_snapshot(root, "ec-ameco-autumn-2026-2026-11-27", "2026-12-01", make_zip({"A.TXT": b"1"}))
            (root / "datasets/ec-ameco-autumn-2026-2026-11-27/raw/ameco0.zip").write_bytes(b"not the bytes")
            with self.assertRaises(SystemExit):
                run(fetch=lambda url: b"", root=root)


if __name__ == "__main__":
    unittest.main()
