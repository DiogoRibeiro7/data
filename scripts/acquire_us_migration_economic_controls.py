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
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Final
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from acquire_us_interstate_migration import STATE_FIPS, download

YEARS: Final = range(2014, 2025)
STATE_POSTAL: Final = frozenset(
    "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD "
    "MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD "
    "TN TX UT VT VA WA WV WI WY".split()
)
SOURCES: Final[dict[str, tuple[str, str]]] = {
    "SARPP.zip": ("https://apps.bea.gov/regional/zip/SARPP.zip", "bea"),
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


BLS_API: Final = "https://api.bls.gov/publicAPI/v1/timeseries/data/"
FRED_CSV: Final = "https://fred.stlouisfed.org/graph/fredgraph.csv"
BLS_SERIES: Final = tuple(
    f"LAUST{state}000000000000{measure}"
    for state in sorted(STATE_FIPS) for measure in ("3", "5")
)


def bls_requests() -> list[tuple[tuple[str, ...], range]]:
    """Plan ten requests within unregistered API limits (25 series, 10 years)."""
    return [
        (BLS_SERIES[offset:offset + 25], years)
        for years in (range(2014, 2024), range(2024, 2025))
        for offset in range(0, len(BLS_SERIES), 25)
    ]


def check_laus_value(series: str, value: str) -> None:
    """Check original BLS units without changing or imputing values."""
    number = numeric(value)
    measure = series.removesuffix("A")[-1]
    if number < 0 or (measure == "3" and number > 100) or (measure == "5" and number <= 0):
        raise ValueError(f"Invalid LAUS observation: {series}, {value}")


def validate_bls_response(
    raw: bytes, series_ids: tuple[str, ...], years: range,
) -> dict[str, object]:
    """Require published M13 observations, not a mean of rounded monthly rates."""
    response = json.loads(raw)
    if response.get("status") != "REQUEST_SUCCEEDED":
        raise ValueError(f"BLS API unsuccessful: {response.get('status')}: {response.get('message')}")
    results = response["Results"]
    # BLS documents both an object and a single-object array envelope.
    if isinstance(results, list):
        if len(results) != 1:
            raise ValueError("Unexpected BLS results envelope")
        results = results[0]
    observed: set[tuple[str, int]] = set()
    seen: set[str] = set()
    for series in results["series"]:
        series_id = series["seriesID"]
        if series_id not in series_ids or series_id in seen:
            raise ValueError(f"Unexpected or duplicate BLS series: {series_id}")
        seen.add(series_id)
        for row in series["data"]:
            year = int(row["year"])
            if row["period"] != "M13" or year not in years:
                continue
            key = (series_id, year)
            if key in observed:
                raise ValueError(f"Duplicate annual BLS observation: {key}")
            check_laus_value(series_id, row["value"])
            observed.add(key)
    expected = {(series, year) for series in series_ids for year in years}
    if observed != expected:
        raise ValueError(f"Missing annual LAUS observations: {len(expected - observed)}")
    return {"validated_annual_observations": len(observed), "annual_definition": "BLS M13"}


def validate_fred_response(raw: bytes, series_ids: tuple[str, ...]) -> dict[str, object]:
    """Validate FRED's published annual LAUS series (A suffix), not resampled data."""
    reader = csv.DictReader(io.StringIO(decode(raw), newline=""))
    fields = reader.fieldnames or []
    if not fields or fields[0].lower() not in {"date", "observation_date"}:
        raise ValueError("Unexpected FRED CSV date header")
    if len(fields) != len(set(fields)) or set(fields[1:]) != set(series_ids):
        raise ValueError("Unexpected FRED series inventory")
    observed: set[tuple[str, int]] = set()
    for row in reader:
        when = date.fromisoformat(row[fields[0]])
        if when.month != 1 or when.day != 1:
            raise ValueError(f"Nonannual FRED observation: {when}")
        if when.year not in YEARS:
            continue
        for series in series_ids:
            key = (series, when.year)
            if key in observed:
                raise ValueError(f"Duplicate FRED annual observation: {key}")
            check_laus_value(series, row[series])
            observed.add(key)
    expected = {(series, year) for series in series_ids for year in YEARS}
    if observed != expected:
        raise ValueError(f"Missing annual FRED LAUS observations: {len(expected - observed)}")
    return {"validated_annual_observations": len(observed), "annual_definition": "published annual LAUS"}


def post_bls(payload: dict[str, object]) -> bytes:
    """Request public, key-free BLS data using the documented POST signature."""
    request = Request(
        BLS_API, data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "research-data-registry/1.0"},
        method="POST",
    )
    with urlopen(request, timeout=40) as response:
        raw = response.read(10 * 1024 * 1024 + 1)
    if not raw or len(raw) > 10 * 1024 * 1024:
        raise ValueError("Empty or unexpectedly large BLS API response")
    return raw


def receipt(
    name: str, url: str, family: str, raw: bytes, checks: dict[str, object],
    **extra: object,
) -> dict[str, object]:
    """Record exact response identity, provider and request provenance."""
    return {"path": name, "url": url, "family": family,
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "retrieved_utc": datetime.now(UTC).isoformat(),
            "validation": checks, **extra}


def acquire_laus() -> tuple[dict[str, bytes], list[dict[str, object]], dict[str, str]]:
    """Use one complete LAUS distribution channel; never mix partial vintages."""
    payloads: dict[str, bytes] = {}
    records: list[dict[str, object]] = []
    try:
        for index, (series_ids, years) in enumerate(bls_requests(), start=1):
            payload: dict[str, object] = {
                "seriesid": list(series_ids), "startyear": str(years.start),
                "endyear": str(years.stop - 1),
            }
            raw = post_bls(payload)
            checks = validate_bls_response(raw, series_ids, years)
            name = f"bls-laus-{index:02d}.json"
            payloads[name] = raw
            records.append(receipt(name, BLS_API, "bls", raw, checks,
                                   method="POST", request=payload, publisher="BLS"))
        return payloads, records, {"channel": "BLS public API v1"}
    except (OSError, ValueError, KeyError, TypeError) as exc:
        # The Federal Reserve republishes the same official annual BLS series.
        # Discard ALL partial API responses before switching to a second source.
        reason = f"{type(exc).__name__}: {exc}"
        print(f"BLS API unavailable or incomplete: {reason}; trying published FRED annual series", flush=True)

    payloads.clear()
    records.clear()
    for offset in range(0, len(BLS_SERIES), 10):
        series_ids = tuple(series + "A" for series in BLS_SERIES[offset:offset + 10])
        url = FRED_CSV + "?" + urlencode({
            "id": ",".join(series_ids), "cosd": "2014-01-01", "coed": "2025-12-31",
        })
        raw = download(url)
        checks = validate_fred_response(raw, series_ids)
        name = f"fred-laus-{offset // 10 + 1:02d}.csv"
        payloads[name] = raw
        records.append(receipt(name, url, "bls-via-fred", raw, checks,
                               method="GET", publisher="BLS", distributor="FRED"))
    return payloads, records, {"channel": "FRED published annual BLS series", "api_failure": reason}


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
    validators = {"bea": validate_bea, "fhfa": validate_fhfa}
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
        records.append(receipt(name, url, family, raw, checks))
        print(f"Validated {name}: {checks}", flush=True)
    laus_channel: dict[str, str] = {}
    try:
        laus_payloads, laus_records, laus_channel = acquire_laus()
        payloads.update(laus_payloads)
        records.extend(laus_records)
        print(f"Validated LAUS: {laus_channel}", flush=True)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        detail = f"LAUS: {type(exc).__name__}: {exc}"
        failures.append(detail)
        print(f"Failed {detail}", flush=True)
    if failures:
        raise ValueError("Economic control acquisition failures:\n" + "\n".join(failures))
    output.mkdir(parents=True, exist_ok=False)
    for name, raw in payloads.items():
        (output / name).write_bytes(raw)
    manifest = {"status": "candidate-not-canonical", "required_years": list(YEARS),
                "laus": laus_channel, "files": records}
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
