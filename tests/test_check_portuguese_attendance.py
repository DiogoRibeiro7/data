"""Deterministic, offline tests for the attendance source coverage receipt."""

import csv
import gzip
import tempfile
import unittest
from pathlib import Path

from scripts.check_portuguese_attendance import inspect, sha256


class CoverageTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "games.csv.gz"

    def write_rows(self, rows: list[list[str]]) -> str:
        """Create a synthetic source file and return its actual compressed hash."""
        with gzip.open(self.path, "wt", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow([
                "game_id", "competition_id", "season", "home_club_id",
                "away_club_id", "attendance", "stadium", "date",
            ])
            writer.writerows(rows)
        return sha256(self.path)

    def test_complete_schedule_and_missing_zero_distinction(self) -> None:
        rows = [
            [str(i * 18 + j), "PO1", "2025", str(i), str(j),
             "" if (i, j) == (0, 1) else "0.0" if (i, j) == (0, 2) else "4500",
             "Stadium", "2025-08-01"]
            for i in range(18) for j in range(18) if i != j
        ]
        rows += [["999", "GB1", "2025", "1", "2", "100", "", ""]]
        rows += [["998", "PO1", "2015", "1", "2", "100", "", ""]]
        receipt = inspect(self.path, self.write_rows(rows))
        last = receipt["seasons"][-1]
        self.assertEqual(receipt["total_matches"], 306)
        self.assertFalse(receipt["complete_schedule"])
        self.assertTrue(last["complete_round_robin"])
        self.assertEqual(last["missing_attendance"], 1)
        self.assertEqual(last["zero_attendance"], 1)
        self.assertEqual(last["positive_attendance"], 304)
        self.assertEqual(receipt["seasons"][0]["matches"], 0)

    def test_rejects_wrong_hash(self) -> None:
        self.write_rows([])
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            inspect(self.path, "0" * 64)

    def test_rejects_duplicate_fixture(self) -> None:
        rows = [
            ["1", "PO1", "2025", "1", "2", "100", "A", "2025-08-01"],
            ["2", "PO1", "2025", "1", "2", "200", "A", "2025-08-02"],
        ]
        with self.assertRaisesRegex(ValueError, "duplicate fixture"):
            inspect(self.path, self.write_rows(rows))

    def test_rejects_nonintegral_attendance(self) -> None:
        rows = [["1", "PO1", "2025", "1", "2", "1.5", "A", "2025-08-01"]]
        with self.assertRaisesRegex(ValueError, "Invalid attendance"):
            inspect(self.path, self.write_rows(rows))


if __name__ == "__main__":
    unittest.main()
