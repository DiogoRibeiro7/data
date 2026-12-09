"""Capture the first federal inputs for the US interstate-migration study.

Raw responses and SHA-256 receipts are candidates, not canonical datasets.
Run: python scripts/acquire_us_interstate_migration.py --output us-migration-candidate
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Final
from urllib.request import Request, urlopen

CENSUS: Final = "https://www2.census.gov/programs-surveys/popest/datasets/2020-2025/state/totals/NST-EST2025-ALLDATA.csv"
IRS: Final = "https://www.irs.gov/pub/irs-soi/"
SOURCES: Final[dict[str, str]] = {
    "NST-EST2025-ALLDATA.csv": CENSUS,
    "stateoutflow2324.csv": IRS + "stateoutflow2324.csv",
    "stateinflow2324.csv": IRS + "stateinflow2324.csv",
}
YEARS: Final = tuple(range(2020, 2026))
STATE_FIPS: Final = frozenset(
    "01 02 04 05 06 08 09 10 11 12 13 15 16 17 18 19 20 21 22 23 "
    "24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 44 "
    "45 46 47 48 49 50 51 53 54 55 56".split()
)
CENSUS_COLUMNS: Final = {"SUMLEV", "STATE", "NAME", "ESTIMATESBASE2020"} | {
    f"{prefix}{year}"
    for year in YEARS
    for prefix in ("POPESTIMATE", "NPOPCHG_", "BIRTHS", "DEATHS",
                   "NATURALCHG", "INTERNATIONALMIG", "DOMESTICMIG", "RESIDUAL")
}


def csv_rows(raw: bytes) -> tuple[set[str], list[dict[str, str]]]:
    """Parse a federal CSV without changing its archived bytes."""
    try:
        decoded = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        decoded = raw.decode("cp1252")
    reader = csv.DictReader(io.StringIO(decoded, newline=""))
    if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames):
        raise ValueError("Missing or duplicate CSV headers")
    rows = list(reader)
    if not rows or any(None in row or None in row.values() for row in rows):
        raise ValueError("Empty or malformed CSV")
    return set(reader.fieldnames), rows


def validate_census(raw: bytes) -> int:
    """Check geography, complete component fields, and demographic accounting."""
    fields, rows = csv_rows(raw)
    if not CENSUS_COLUMNS <= fields:
        raise ValueError(f"Missing Census columns: {sorted(CENSUS_COLUMNS - fields)}")
    states = [r for r in rows if r["SUMLEV"].zfill(3) == "040"
              and r["STATE"].zfill(2) in STATE_FIPS]
    if len(states) != 51 or {r["STATE"].zfill(2) for r in states} != STATE_FIPS:
        raise ValueError("Expected exactly 50 states and DC")
    for row in states:
        previous = int(row["ESTIMATESBASE2020"])
        for year in YEARS:
            population = int(row[f"POPESTIMATE{year}"])
            natural = int(row[f"NATURALCHG{year}"])
            change = int(row[f"NPOPCHG_{year}"])
            if previous <= 0 or population <= 0:
                raise ValueError("Non-positive population")
            if natural != int(row[f"BIRTHS{year}"]) - int(row[f"DEATHS{year}"]):
                raise ValueError(f"Natural-change mismatch: {row['NAME']} {year}")
            if change != population - previous:
                raise ValueError(f"Population-change mismatch: {row['NAME']} {year}")
            components = natural + sum(int(row[f"{p}{year}"]) for p in
                                       ("DOMESTICMIG", "INTERNATIONALMIG", "RESIDUAL"))
            if change != components:
                raise ValueError(f"Component mismatch: {row['NAME']} {year}")
            previous = population
    return len(rows)


def validate_irs(raw: bytes) -> int:
    """Check the bilateral IRS schema without interpreting aggregate/suppressed rows."""
    fields, rows = csv_rows(raw)
    required = {"y1_statefips", "y2_statefips", "n1", "n2", "agi"}
    normalized = {field.lower().strip() for field in fields}
    if not required <= normalized:
        raise ValueError(f"Missing IRS fields: {sorted(required - normalized)}")
    # Keep all source rows, including non-state totals and suppression markers.
    return len(rows)


def download(url: str) -> bytes:
    """Fetch one public source with a bounded timeout and size."""
    request = Request(url, headers={"User-Agent": "research-data-registry/1.0"})
    limit = 20 * 1024 * 1024
    with urlopen(request, timeout=120) as response:
        raw = response.read(limit + 1)
    if not raw or len(raw) > limit:
        raise ValueError(f"Empty or unexpectedly large response: {url}")
    return raw


def acquire(output: Path) -> None:
    """Validate all responses before staging a new candidate directory."""
    if output.exists():
        raise FileExistsError(output)
    payloads: dict[str, bytes] = {}
    records: list[dict[str, str | int]] = []
    for name, url in SOURCES.items():
        raw = download(url)
        count = validate_census(raw) if name.startswith("NST-") else validate_irs(raw)
        payloads[name] = raw
        records.append({"path": name, "url": url, "bytes": len(raw), "rows": count,
                        "sha256": hashlib.sha256(raw).hexdigest(),
                        "retrieved_utc": datetime.now(UTC).isoformat()})
    output.mkdir(parents=True, exist_ok=False)
    for name, raw in payloads.items():
        (output / name).write_bytes(raw)
    manifest = {"status": "candidate-not-canonical", "files": records}
    (output / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


def main() -> None:
    """Parse the CLI and acquire the requested immutable candidates."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    acquire(parser.parse_args().output)


if __name__ == "__main__":
    main()
