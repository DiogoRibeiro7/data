#!/usr/bin/env python3
"""Verify the frozen games source and report Portuguese league coverage."""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

EXPECTED_SHA256 = "142561989017d379bcf9e72bad0b87e0996bae0e7b710ebb3def9255f464c741"
SEASONS = tuple(range(2016, 2026))
REQUIRED = {
    "game_id", "competition_id", "season", "home_club_id", "away_club_id",
    "attendance", "stadium", "date",
}
MISSING = {"", "na", "n/a", "nan", "null"}


def sha256(path: Path) -> str:
    """Hash the original compressed bytes, not a recompressed export."""
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def whole_number(value: str, column: str) -> int:
    """Accept nonnegative integer values, including CSV integral floats."""
    value = value.strip()
    if not re.fullmatch(r"[0-9]+(?:\.0+)?", value):
        raise ValueError(f"Invalid {column}: {value!r}")
    return int(value.split(".")[0])


@dataclass
class SeasonCoverage:
    """Accumulate fixture and attendance coverage without estimating demand."""

    pairs: set[tuple[int, int]] = field(default_factory=set)
    clubs: set[int] = field(default_factory=set)
    missing_attendance: int = 0
    zero_attendance: int = 0
    positive_attendance: int = 0
    missing_stadium: int = 0
    missing_date: int = 0

    def summary(self, season: int) -> dict[str, Any]:
        """Check directed round-robin completeness against the expected format."""
        complete = (
            len(self.clubs) == 18
            and self.pairs == {(h, a) for h in self.clubs for a in self.clubs if h != a}
        )
        return {
            "season_start": season,
            "expected_matches": 306,
            "matches": len(self.pairs),
            "clubs": len(self.clubs),
            "complete_round_robin": complete,
            "missing_attendance": self.missing_attendance,
            "zero_attendance": self.zero_attendance,
            "positive_attendance": self.positive_attendance,
            "missing_stadium": self.missing_stadium,
            "missing_date": self.missing_date,
        }


def inspect(path: Path, expected_sha: str = EXPECTED_SHA256) -> dict[str, Any]:
    """Validate a pinned gzip CSV and return aggregate source coverage."""
    actual_sha = sha256(path)
    if actual_sha != expected_sha:
        raise ValueError(f"Compressed source SHA-256 mismatch: {actual_sha}")
    coverage = {season: SeasonCoverage() for season in SEASONS}
    game_ids: set[int] = set()
    with gzip.open(path, "rt", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, strict=True)
        headers = reader.fieldnames or []
        if not REQUIRED.issubset(headers) or len(headers) != len(set(headers)):
            raise ValueError("Missing or repeated source columns")
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"Malformed CSV row {reader.line_num}")
            if row["competition_id"] != "PO1":
                continue
            season = whole_number(row["season"], "season")
            if season not in coverage:
                continue
            game_id = whole_number(row["game_id"], "game_id")
            home = whole_number(row["home_club_id"], "home_club_id")
            away = whole_number(row["away_club_id"], "away_club_id")
            state = coverage[season]
            pair = (home, away)
            if home == away or game_id in game_ids or pair in state.pairs:
                raise ValueError(f"Invalid or duplicate fixture: {game_id}")
            game_ids.add(game_id)
            state.pairs.add(pair)
            state.clubs.update(pair)
            attendance = row["attendance"].strip()
            if attendance.lower() in MISSING:
                state.missing_attendance += 1
            elif whole_number(attendance, "attendance") == 0:
                state.zero_attendance += 1
            else:
                state.positive_attendance += 1
            state.missing_stadium += int(row["stadium"].strip().lower() in MISSING)
            state.missing_date += int(row["date"].strip().lower() in MISSING)

    summaries = [coverage[season].summary(season) for season in SEASONS]
    return {
        "schema_version": 1,
        "competition_id": "PO1",
        "source_sha256": actual_sha,
        "source_bytes": path.stat().st_size,
        "total_matches": len(game_ids),
        "expected_total_matches": 3060,
        "complete_schedule": all(item["complete_round_robin"] for item in summaries),
        "seasons": summaries,
    }


def main() -> None:
    """Write a deterministic JSON receipt; never export the match rows."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    receipt = inspect(args.input)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
