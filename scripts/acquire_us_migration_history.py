"""Capture historical US migration candidates without re-fetching approved inputs.

Census Vintage 2020 is used only for pre-2020 observations.
IRS bilateral releases cover filing-year pairs 2015–16 through 2022–23;
gross migration files extend through 2023–24. The 2023–24 bilateral files
and Census Vintage 2025 were captured by the preceding workflow.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

from acquire_us_interstate_migration import (
    IRS, STATE_FIPS, csv_rows, download, validate_irs,
)

CENSUS_HISTORY_URL: Final = (
    "https://www2.census.gov/programs-surveys/popest/datasets/"
    "2010-2020/national/totals/nst-est2020-alldata.csv"
)
CENSUS_HISTORY_YEARS: Final = range(2015, 2020)
BILATERAL_START_YEARS: Final = range(2015, 2023)
GROSS_START_YEARS: Final = range(2015, 2024)


def pair_code(year: int) -> str:
    """Encode the consecutive IRS filing-year pair."""
    if year not in GROSS_START_YEARS:
        raise ValueError(f"Unsupported filing year: {year}")
    return f"{year % 100:02d}{(year + 1) % 100:02d}"


def sources() -> dict[str, tuple[str, str, str]]:
    """Return filename -> (URL, source family, vintage)."""
    entries = {
        "nst-est2020-alldata.csv": (
            CENSUS_HISTORY_URL, "census", "2020-evaluation-estimates"
        )
    }
    for year in BILATERAL_START_YEARS:
        code = pair_code(year)
        vintage = f"{year}-{year + 1}"
        for direction in ("inflow", "outflow"):
            name = f"state{direction}{code}.csv"
            entries[name] = (IRS + name, direction, vintage)
    for year in GROSS_START_YEARS:
        name = f"{pair_code(year)}inmigall.csv"
        entries[name] = (IRS + name, "gross", f"{year}-{year + 1}")
    return entries


def normalized_rows(raw: bytes) -> tuple[set[str], list[dict[str, str]]]:
    """Normalize field names for validation, preserving the original bytes."""
    fields, rows = csv_rows(raw)
    normalized = {name.strip().lower() for name in fields}
    if len(normalized) != len(fields):
        raise ValueError("Duplicate normalized column names")
    return normalized, [
        {key.strip().lower(): value.strip() for key, value in row.items()}
        for row in rows
    ]


def validate_census_history(raw: bytes) -> int:
    """Validate Vintage 2020 (NATURALINC, not the newer NATURALCHG)."""
    fields, rows = normalized_rows(raw)
    required = {"sumlev", "state", "name"} | {
        f"{prefix}{year}"
        for year in CENSUS_HISTORY_YEARS
        for prefix in ("popestimate", "births", "deaths", "naturalinc",
                       "domesticmig", "internationalmig", "residual")
    }
    if not required <= fields:
        raise ValueError(f"Historical Census missing: {sorted(required - fields)}")
    states = [row for row in rows if row["sumlev"].zfill(3) == "040"
              and row["state"].zfill(2) in STATE_FIPS]
    if len(states) != 51 or {r["state"].zfill(2) for r in states} != STATE_FIPS:
        raise ValueError("Historical Census lacks complete unique state coverage")
    for row in states:
        for year in CENSUS_HISTORY_YEARS:
            if int(row[f"popestimate{year}"]) <= 0:
                raise ValueError(f"Invalid population: {row['name']} {year}")
            natural = int(row[f"naturalinc{year}"])
            if natural != int(row[f"births{year}"]) - int(row[f"deaths{year}"]):
                raise ValueError(f"Natural-change mismatch: {row['name']} {year}")
            for prefix in ("domesticmig", "internationalmig", "residual"):
                int(row[f"{prefix}{year}"])
    return len(rows)


def validate_bilateral(raw: bytes, direction: str) -> int:
    """Validate schema and complete reporting-state coverage; preserve totals."""
    if direction not in {"inflow", "outflow"}:
        raise ValueError(f"Unknown flow direction: {direction}")
    count = validate_irs(raw)
    _, rows = normalized_rows(raw)
    reporting_key = "y2_statefips" if direction == "inflow" else "y1_statefips"
    states = {row[reporting_key].zfill(2) for row in rows}
    if not STATE_FIPS <= states:
        raise ValueError(f"Missing reporting states: {sorted(STATE_FIPS - states)}")
    return count


def validate_gross(raw: bytes) -> int:
    """Validate state/AGI dimensions and all-age total-return fields."""
    fields, rows = normalized_rows(raw)
    required = {"statefips", "agi_stub", "total_n1_0", "total_n2_0"}
    if not required <= fields:
        raise ValueError(f"Gross migration missing: {sorted(required - fields)}")
    keys: set[tuple[str, int]] = set()
    for row in rows:
        state = row["statefips"].zfill(2)
        if state not in STATE_FIPS:
            continue
        band = int(row["agi_stub"])
        if not 0 <= band <= 7 or (state, band) in keys:
            raise ValueError(f"Invalid or duplicate gross key: {state}, {band}")
        keys.add((state, band))
    if {state for state, band in keys if band == 0} != STATE_FIPS:
        raise ValueError("Gross file missing state-level all-income totals")
    if not any(band > 0 for _, band in keys):
        raise ValueError("Gross file has no income strata")
    return len(rows)


def acquire(output: Path) -> None:
    """Write all exact source responses and a checksum receipt after validation."""
    if output.exists():
        raise FileExistsError(output)
    payloads: dict[str, bytes] = {}
    records: list[dict[str, str | int]] = []
    failures: list[str] = []
    for name, (url, family, vintage) in sources().items():
        # Report all incompatible source responses in one run, but never stage
        # an incomplete or unvalidated candidate as a successful acquisition.
        try:
            raw = download(url)
            if family == "census":
                count = validate_census_history(raw)
            elif family == "gross":
                count = validate_gross(raw)
            else:
                count = validate_bilateral(raw, family)
        except (OSError, ValueError) as exc:
            detail = f"{name}: {type(exc).__name__}: {exc}"
            failures.append(detail)
            print(f"Failed {detail}", flush=True)
            continue
        payloads[name] = raw
        records.append({
            "path": name, "url": url, "family": family, "vintage": vintage,
            "bytes": len(raw), "rows": count,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "retrieved_utc": datetime.now(UTC).isoformat(),
        })
        print(f"Validated {name}: {count} rows", flush=True)
    if failures:
        raise ValueError("Source acquisition failures:\n" + "\n".join(failures))
    output.mkdir(parents=True, exist_ok=False)
    for name, raw in payloads.items():
        (output / name).write_bytes(raw)
    manifest = {
        "status": "candidate-not-canonical",
        "irs_matching_break": "2022-2023",
        "census_history_use": "2015-2019 only; preserve vintage boundary",
        "files": records,
    }
    (output / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


def main() -> None:
    """Acquire historical source candidates from the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    acquire(parser.parse_args().output)


if __name__ == "__main__":
    main()
