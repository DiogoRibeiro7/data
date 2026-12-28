"""Offline regression tests for reviewed UNSD snapshot registration."""
from __future__ import annotations

import csv
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from acquire_unsd_real_manufacturing import M49, TARGETS
from promote_reviewed_unsd_manufacturing import (
    NOTE_EXCLUSION,
    NOTE_PRICES,
    NOTE_TAX,
    check_coverage,
    check_footnotes,
)


def reviewed_grid() -> dict[str, object]:
    """Synthetic structure matching the pinned review coverage."""
    coverage = {}
    for code in TARGETS:
        first = 2004 if code == "CHN" else 1995
        observed = list(range(first, 2025))
        n = len(observed)
        coverage[code] = {
            "requested": 30, "records": n, "observed": n, "positive": n,
            "explicit_nulls": 0, "absent": 30 - n, "first_observed": first,
            "last_observed": 2024, "observed_years": observed,
        }
    return {
        "coverage": coverage, "source_records": 921,
        "primary_common_years": list(range(2004, 2025)),
        "complete_fixed_eu27_years": list(range(1995, 2025)),
        "primary_and_eu27_common_years": list(range(2004, 2025)),
    }


def reviewed_notes() -> tuple[bytes, bytes]:
    """Build the reviewed note-key structure without any real observation values."""
    observations = io.StringIO(newline="")
    notes = io.StringIO(newline="")
    obs_writer = csv.writer(observations)
    note_writer = csv.writer(notes)
    obs_writer.writerow(["M49 code", "Year", "Observation note"])
    note_writer.writerow(["M49 code", "Year", "Footnote"])
    for country, code in M49.items():
        for year in range(2004 if country == "CHN" else 1995, 2025):
            obs_writer.writerow([code, year, ""])
            if country != "CHN" or year >= 2015:
                note_writer.writerow([code, year, NOTE_EXCLUSION])
            if country in {"CHN", "USA"}:
                note_writer.writerow([code, year, NOTE_TAX])
            if country == "JPN":
                note_writer.writerow([code, year, NOTE_PRICES])
    return notes.getvalue().encode(), observations.getvalue().encode()


class ReviewedManufacturingTests(unittest.TestCase):
    def test_exact_coverage(self) -> None:
        audit = reviewed_grid()
        check_coverage(audit)
        # A fabricated earlier China key or reduced EU panel must not pass.
        for key in ("source_records", "primary_and_eu27_common_years"):
            broken = reviewed_grid()
            broken[key] = 930 if key == "source_records" else list(range(1995, 2025))
            with self.assertRaises(ValueError):
                check_coverage(broken)

    def test_country_coverage_rejects_imputation(self) -> None:
        audit = reviewed_grid()
        coverage = audit["coverage"]
        assert isinstance(coverage, dict)
        coverage["CHN"]["absent"] = 0
        with self.assertRaisesRegex(ValueError, "CHN"):
            check_coverage(audit)

    def test_footnote_key_and_text_review(self) -> None:
        notes, observations = reviewed_notes()
        check_footnotes(notes, observations)
        for broken in (
            notes.replace(b"156,2015,", b"156,2014,", 1),
            notes.replace(NOTE_TAX.encode(), b"Different valuation note", 1),
            notes + b"156,2004,Extra note\r\n",
        ):
            with self.assertRaisesRegex(ValueError, "footnotes"):
                check_footnotes(broken, observations)


if __name__ == "__main__":
    unittest.main()
