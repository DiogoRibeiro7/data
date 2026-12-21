"""Offline regression checks for scientific-output registration."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from promote_reviewed_scientific_output import check_coverage


class ReviewedScientificOutputTests(unittest.TestCase):
    def test_explicit_nulls_and_absent_observations_are_distinct(self) -> None:
        wdi = {
            "CHN": {
                "requested": 30, "records": 30, "observed": 28,
                "explicit_nulls": 2, "absent": 0,
                "first_observed": 1996, "last_observed": 2023,
            },
        }
        oecd = {
            "CHN": {
                "requested": 30, "records": 29, "observed": 29,
                "explicit_nulls": 0, "absent": 1,
                "first_observed": 1995, "last_observed": 2023,
            },
        }
        check_coverage(wdi, ("CHN",), 1996, 2023, explicit_nulls=True)
        check_coverage(oecd, ("CHN",), 1995, 2023, explicit_nulls=False)
        with self.assertRaisesRegex(ValueError, "Coverage differs"):
            check_coverage(wdi, ("CHN",), 1996, 2023, explicit_nulls=False)
        with self.assertRaisesRegex(ValueError, "Coverage differs"):
            check_coverage(oecd, ("CHN", "USA"), 1995, 2023, explicit_nulls=False)
        oecd["CHN"]["last_observed"] = 2024
        with self.assertRaisesRegex(ValueError, "Coverage differs"):
            check_coverage(oecd, ("CHN",), 1995, 2023, explicit_nulls=False)


if __name__ == "__main__":
    unittest.main()
