"""Capture public federal state-level economic controls as review-only candidates.

The analysis requires at least 2014–2024 controls for lagged 2015–2025
migration models. Keep the latest available observations in the raw bytes;
the actual usable model years depend on source overlap and vintage.
No Census API credentials or third-party tax tables are used here.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import re
import zipfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

from acquire_us_interstate_migration import STATE_FIPS, download

YEARS: Final = range(2014, 2025)
STATE_POSTAL: Final = frozenset(
    "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD "
    "MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD "
    "TN TX UT VT VA WA WV WI WY".split()
)
SOURCES: Final[dict[str, tuple[str, str]]] = {
    "SARPP.zip": ("https://apps.bea.gov/regional/zip/SARPP.zip", "bea"),
    "la.data.2.AllStatesU": (
        "https://download.bls.gov/pub/time.series/la/la.data.2.AllStatesU", "bls"
    ),
    "hpi_at_state.csv": (
        "https://www.fhfa.gov/hpi/download/quarterly_datasets/hpi_at_state.csv", "fhfa"
    ),
}


def decode(raw: bytes) -> str:
    """Decode federal text tables without changing archived source bytes."""
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252")


def numeric(value: str) -> float:
    """Require a finite number; do not silently coerce missingness to zero."""
    number = float(value.strip().replace(",", ""))
    if not math.isfinite(number):
        raise ValueError(f"Nonfinite observation: {value!r}")
    return number


def validate_bea(raw: bytes) -> dict[str, object]:
    """Check original BEA archive and the complete state RPP panel."""
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        members = archive.infolist()
        if sum(item.file_size for item in members) > 100 * 1024 * 1024:
            raise ValueError("Unexpectedly large expanded BEA archive")
        if archive.testzip() is not None:
            raise ValueError("Corrupt BEA archive member")
        tables = [
            item.filename for item in members
            if re.search(r"(?:^|/)SARPP_STATE(?:_|\.)", item.filename, re.I)
            and item.filename.lower().endswith(".csv")
        ]
        if len(tables) != 1:
            raise ValueError(f"Expected one SARPP state table, found {tables}")
        reader = csv.DictReader(io.StringIO(decode(archive.read(tables[0])), newline=""))
        required = {"GeoFIPS", "LineCode", "Description", "Unit"} | {
            str(year) for year in YEARS
        }
        if not required <= set(reader.fieldnames or []):
            raise ValueError(f"BEA state table missing columns: {sorted(required - set(reader.fieldnames or []))}")
        # RPP line 1 is the all-items price level; leave other series and
        # footnotes intact for the later curation and semantic review.
        observed: set[tuple[str, int]] = set()
        for row in reader:
            fips = (row.get("GeoFIPS") or "").strip().strip('"')
            if len(fips) != 5 or not fips.endswith("000") or fips[:2] not in STATE_FIPS:
                continue
            if (row.get("LineCode") or "").strip() != "1":
                continue
            for year in YEARS:
                key = (fips[:2], year)
                if key in observed or numeric(row[str(year)]) <= 0:
                    raise ValueError(f"Invalid or duplicate RPP observation: {key}")
                observed.add(key)
        expected = {(state, year) for state in STATE_FIPS for year in YEARS}
        if observed != expected:
            raise ValueError(f"Missing all-items RPP observations: {len(expected - observed)}")
        return {"member": tables[0], "validated_state_years": len(observed),
                "archive_members": sorted(archive.namelist())}


def validate_bls(raw: bytes) -> dict[str, object]:
    """Validate annual unadjusted state unemployment rates and employment levels."""
    lines = io.StringIO(decode(raw))
    header = lines.readline().strip().split()
    if header[:4] != ["series_id", "year", "period", "value"]:
        raise ValueError(f"Unexpected LAUS header: {header}")
    target = {
        f"LAUST{state}000000000000{measure}": (state, measure)
        for state in STATE_FIPS for measure in ("3", "5")
    }
    observed: set[tuple[str, str, int]] = set()
    for line in lines:
        fields = line.split()
        if len(fields) < 4 or fields[0] not in target or fields[2] != "M13":
            continue
        year = int(fields[1])
        if year not in YEARS:
            continue
        state, measure = target[fields[0]]
        key = (state, measure, year)
        value = numeric(fields[3])
        if key in observed or value < 0 or (measure == "3" and value > 100):
            raise ValueError(f"Invalid or duplicate LAUS observation: {key}")
        observed.add(key)
    expected = {(state, measure, year) for state in STATE_FIPS
                for measure in ("3", "5") for year in YEARS}
    if observed != expected:
        raise ValueError(f"Missing annual LAUS observations: {len(expected - observed)}; examples: {sorted(expected - observed)[:5]}")
    return {"validated_annual_observations": len(observed), "measures": ["unemployment_rate", "employment"]}


def validate_fhfa(raw: bytes) -> dict[str, object]:
    """Check the quarterly all-transactions state HPI panel, not house price levels."""
    reader = csv.reader(io.StringIO(decode(raw), newline=""))
    observed: set[tuple[str, int, int]] = set()
    for row in reader:
        if len(row) < 4:
            continue
        state = row[0].strip().upper()
        if state not in STATE_POSTAL:
            continue
        year, quarter = int(row[1]), int(row[2])
        if year not in YEARS:
            continue
        key = (state, year, quarter)
        if not 1 <= quarter <= 4 or key in observed or numeric(row[3]) <= 0:
            raise ValueError(f"Invalid or duplicate FHFA observation: {key}")
        observed.add(key)
    expected = {(state, year, quarter) for state in STATE_POSTAL
                for year in YEARS for quarter in range(1, 5)}
    if observed != expected:
        raise ValueError(f"Missing FHFA state-quarter observations: {len(expected - observed)}")
    return {"validated_state_quarters": len(observed)}


def acquire(output: Path) -> None:
    """Capture original responses after all source contracts pass."""
    if output.exists():
        raise FileExistsError(output)
    validators = {"bea": validate_bea, "bls": validate_bls, "fhfa": validate_fhfa}
    payloads: dict[str, bytes] = {}
    records: list[dict[str, object]] = []
    failures: list[str] = []
    for name, (url, family) in SOURCES.items():
        try:
            raw = download(url)
            checks = validators[family](raw)
        except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile) as exc:
            detail = f"{name}: {type(exc).__name__}: {exc}"
            failures.append(detail)
            print(f"Failed {detail}", flush=True)
            continue
        payloads[name] = raw
        records.append({"path": name, "url": url, "family": family,
                        "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
                        "retrieved_utc": datetime.now(UTC).isoformat(),
                        "validation": checks})
        print(f"Validated {name}: {checks}", flush=True)
    if failures:
        raise ValueError("Economic control acquisition failures:\n" + "\n".join(failures))
    output.mkdir(parents=True, exist_ok=False)
    for name, raw in payloads.items():
        (output / name).write_bytes(raw)
    manifest = {"status": "candidate-not-canonical", "required_years": list(YEARS),
                "files": records}
    (output / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


def main() -> None:
    """Acquire reviewable raw source responses."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    acquire(parser.parse_args().output)


if __name__ == "__main__":
    main()
