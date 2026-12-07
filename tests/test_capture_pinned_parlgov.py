"""Offline checks for pinned source evidence and SQLite inspection."""
from __future__ import annotations

import copy
import hashlib
import shutil
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import capture_pinned_parlgov as capture


def fixture_database(path: Path, *, include_cabinets: bool = True) -> None:
    """Create tiny synthetic tables and views, not actual electoral results."""
    connection = sqlite3.connect(path)
    try:
        connection.executescript("""
            CREATE TABLE party (party_id INTEGER, country_id INTEGER);
            INSERT INTO party VALUES (1, 1), (2, 1);
            CREATE VIEW view_party AS SELECT * FROM party;
            CREATE TABLE election (
                election_id INTEGER, party_id INTEGER, election_date TEXT,
                election_type TEXT, vote_share REAL
            );
            INSERT INTO election VALUES
                (100, 1, '2000-01-01', 'parliament', 40.0),
                (100, 2, '2000-01-01', 'parliament', NULL),
                (100, 2, '2000-01-01', 'parliament', 30.0);
            CREATE VIEW view_election AS SELECT * FROM election;
        """)
        if include_cabinets:
            connection.executescript("""
                CREATE TABLE cabinet (
                    cabinet_id INTEGER, party_id INTEGER, start_date TEXT,
                    prime_minister INTEGER
                );
                INSERT INTO cabinet VALUES (10, 1, '2000-01-02', 1);
                CREATE VIEW view_cabinet AS SELECT * FROM cabinet;
            """)
        connection.commit()
    finally:
        connection.close()


class PinnedCaptureTests(unittest.TestCase):
    def test_exact_original_evidence(self) -> None:
        plan, receipt = capture.read_evidence()
        self.assertEqual(plan["profile"], "parlgov-2024-v1")
        self.assertEqual(receipt["plan_sha256"], capture.PLAN_SHA256)
        self.assertEqual(len(receipt["files"]), 2)

    def test_changed_evidence_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            for name in ("plan.json", "receipt.json"):
                shutil.copyfile(capture.EVIDENCE / name, root / name)
            (root / "receipt.json").write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "receipt SHA-256 mismatch"):
                capture.read_evidence(root)

    def test_recovered_bytes_require_original_digest(self) -> None:
        content = b"synthetic data"
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            path = root / "file.db"
            path.write_bytes(content)
            receipt = {"files": [{"filename": path.name, "bytes": len(content),
                                  "sha256": hashlib.sha256(content).hexdigest()}]}
            capture.verify_recovered(root, receipt)
            bad = copy.deepcopy(receipt)
            bad["files"][0]["sha256"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "SHA-256/size mismatch"):
                capture.verify_recovered(root, bad)

    def test_read_only_schema_and_missingness(self) -> None:
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "fixture.db"
            fixture_database(path)
            before = capture.sha256(path)
            audit = capture.audit_database(path)
            self.assertEqual(audit["sqlite_integrity_check"], "ok")
            self.assertEqual(audit["relation_count"], 6)
            self.assertEqual(audit["database_sha256"], before)
            self.assertEqual(capture.sha256(path), before)
            result = audit["core_view_profiles"]["view_election"]
            self.assertEqual(result["rows"], 3)
            self.assertEqual(result["null_counts"]["vote_share"], 1)
            self.assertEqual(result["duplicate_key_groups"], 1)
            self.assertEqual(result["distinct_ids"]["election_id"], 1)
            self.assertEqual(result["date_ranges"]["election_date"]["minimum"], "2000-01-01")
            self.assertFalse(audit["analytical_semantics_reviewed"])

    def test_missing_core_view_is_not_a_valid_candidate(self) -> None:
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "fixture.db"
            fixture_database(path, include_cabinets=False)
            with self.assertRaisesRegex(ValueError, "Missing ParlGov core views: view_cabinet"):
                capture.audit_database(path)


if __name__ == "__main__":
    unittest.main()
