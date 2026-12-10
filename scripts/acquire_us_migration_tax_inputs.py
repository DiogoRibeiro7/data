"""Capture federal tax revenue and openly licensed recent tax schedules.

Public artifacts contain Census and CC BY 4.0 TaxMath source files only.
The optional ITEP inspection records workbook identity and sheet names,
not its bytes or cell contents. Its redistribution terms remain unresolved.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import zipfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Final
from xml.etree import ElementTree

from acquire_us_interstate_migration import download

CENSUS_URL: Final = (
    "https://www2.census.gov/programs-surveys/stc/datasets/historical/"
    "STC-Historical-DB.xlsx"
)
TAXMATH_BASE: Final = "https://taxmath.org/data/v9/"
ITEP_URL: Final = (
    "https://itep.org/wp-content/uploads/2026.2_ITEP-State-Tax-Rate-Historical-Data.xlsx"
)
# Publisher's immutable release manifest, reviewed 2026-12-09.
TAXMATH_FILES: Final[dict[str, tuple[int, int, str]]] = {
    "income-tax-jurisdictions.csv": (
        98076, 327, "1b0c2cef837dcb25fac7a9850382935d1e380d218868a83b5b63290f2e7addca"
    ),
    "income-tax-brackets.csv": (
        45514, 1216, "3c482541a90919fab0d9a833d2b0f2c2cef414a1bbc09e6f1f99ecbe469bf49a"
    ),
    "income-tax-sources.csv": (
        111132, 711, "bc7df131ff9472c20fe4f00c3f264eaa65e39c6de5d572195fad9437d5482a51"
    ),
}
NS: Final = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def digest(raw: bytes) -> str:
    """Return a SHA-256 identity for the exact response bytes."""
    return hashlib.sha256(raw).hexdigest()


def workbook_inventory(raw: bytes) -> list[str]:
    """Inspect a bounded XLSX package without extracting or evaluating cells."""
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        members = archive.infolist()
        if sum(item.file_size for item in members) > 150 * 1024 * 1024:
            raise ValueError("Unexpectedly large expanded XLSX workbook")
        if archive.testzip() is not None:
            raise ValueError("Corrupt XLSX package")
        names = set(archive.namelist())
        if not {"[Content_Types].xml", "xl/workbook.xml"} <= names:
            raise ValueError("Not an XLSX workbook")
        root = ElementTree.fromstring(archive.read("xl/workbook.xml"))
        sheets = [node.attrib["name"] for node in root.findall("x:sheets/x:sheet", NS)]
        if not sheets or len(sheets) != len(set(sheets)):
            raise ValueError("Missing or duplicate workbook sheets")
        if not any(name.startswith("xl/worksheets/sheet") and name.endswith(".xml")
                   for name in names):
            raise ValueError("No worksheet data in workbook")
        return sheets


def validate_census(raw: bytes) -> dict[str, object]:
    """Check the published historical workbook identity and record its layout."""
    sheets = workbook_inventory(raw)
    if not any("stchistoricaldb" in re.sub(r"[^a-z0-9]", "", name.lower())
               for name in sheets):
        raise ValueError(f"Unexpected historical STC sheet inventory: {sheets}")
    # Tax-code and state-year grid checks belong to the subsequent curation.
    return {"sheets": sheets, "validation_scope": "workbook inventory only"}


def validate_release_manifest(raw: bytes) -> None:
    """Require the reviewed release, licence and publisher-supplied checksums."""
    manifest = json.loads(raw)
    if manifest.get("version") != 9 or manifest.get("released") != "2026-11-26":
        raise ValueError("Unexpected TaxMath release")
    if manifest.get("license", {}).get("id") != "CC-BY-4.0":
        raise ValueError("Unexpected TaxMath licence")
    entries = manifest["files"]
    by_name = {item["name"]: item for item in entries}
    if len(by_name) != len(entries):
        raise ValueError("Duplicate release manifest entries")
    for name, (size, rows, sha) in TAXMATH_FILES.items():
        item = by_name[name]
        if (item["bytes"], item["rows"], item["sha256"]) != (size, rows, sha):
            raise ValueError(f"Release identity mismatch: {name}")


def validate_taxmath(name: str, raw: bytes) -> dict[str, object]:
    """Verify exact published bytes, CSV structure and publisher row count."""
    size, count, sha = TAXMATH_FILES[name]
    if len(raw) != size or digest(raw) != sha:
        raise ValueError(f"TaxMath byte identity mismatch: {name}")
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    fields = reader.fieldnames or []
    if not fields or len(fields) != len(set(fields)):
        raise ValueError(f"Missing or duplicate CSV headers: {name}")
    rows = 0
    for row in reader:
        if None in row or None in row.values():
            raise ValueError(f"Malformed CSV row: {name}")
        rows += 1
    if rows != count:
        raise ValueError(f"Unexpected TaxMath row count: {name}: {rows}")
    return {"rows": rows, "columns": fields, "validation_scope": "published bytes and CSV shape"}


def record(
    name: str, url: str, raw: bytes, publisher: str, licence: str,
    validation: dict[str, object],
) -> dict[str, object]:
    """Record source identity, provenance and the precise validation scope."""
    return {
        "path": name, "url": url, "publisher": publisher, "licence": licence,
        "bytes": len(raw), "sha256": digest(raw),
        "retrieved_utc": datetime.now(UTC).isoformat(), "validation": validation,
    }


def inspect_itep() -> dict[str, object]:
    """Inspect source availability only; never stage ITEP's restricted bytes."""
    receipt: dict[str, object] = {
        "url": ITEP_URL, "publisher": "ITEP", "release": "2026.2 (June 2026)",
        "licence": "redistribution-not-established",
        "raw_retained": False,
    }
    try:
        raw = download(ITEP_URL)
        sheets = workbook_inventory(raw)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, ElementTree.ParseError) as exc:
        receipt.update(status="unavailable", error=f"{type(exc).__name__}: {exc}")
    else:
        receipt.update(status="identity-reviewed", bytes=len(raw), sha256=digest(raw),
                       sheets=sheets, inspected_utc=datetime.now(UTC).isoformat())
    return receipt


def acquire(output: Path, *, inspect_historical_rates: bool = False) -> None:
    """Acquire review-only public candidates and an optional ITEP receipt."""
    if output.exists():
        raise FileExistsError(output)
    payloads: dict[str, bytes] = {}
    records: list[dict[str, object]] = []

    census = download(CENSUS_URL)
    census_checks = validate_census(census)
    name = "STC-Historical-DB.xlsx"
    payloads[name] = census
    records.append(record(name, CENSUS_URL, census, "US Census Bureau",
                          "US government work (review source terms)", census_checks))

    release = download(TAXMATH_BASE + "manifest.json")
    validate_release_manifest(release)
    name = "taxmath-v9-manifest.json"
    payloads[name] = release
    records.append(record(name, TAXMATH_BASE + "manifest.json", release, "TaxMath",
                          "CC-BY-4.0", {"release": 9}))
    for name in TAXMATH_FILES:
        raw = download(TAXMATH_BASE + name)
        checks = validate_taxmath(name, raw)
        payloads[name] = raw
        records.append(record(name, TAXMATH_BASE + name, raw, "TaxMath",
                              "CC-BY-4.0", checks))

    itep: dict[str, object] = (
        inspect_itep() if inspect_historical_rates
        else {"status": "not-inspected", "url": ITEP_URL, "raw_retained": False}
    )
    print(f"Validated {len(payloads)} public source files; ITEP: {itep['status']}", flush=True)
    output.mkdir(parents=True, exist_ok=False)
    for name, raw in payloads.items():
        (output / name).write_bytes(raw)
    manifest = {
        "status": "candidate-not-canonical",
        "files": records,
        "itep_historical_rates": itep,
        "taxmath_attribution": "Source: TaxMath (taxmath.org), version 9 (2026-11-26)",
        "remaining_gaps": [
            "Review Census historical state and tax-code coverage, units and missingness.",
            "Verify statutory-rate coverage and definitions for 2014-2021.",
            "Review TaxMath 2022-2025 citations and final/provisional statuses.",
            "Acquire or source-link state/local tax incidence and separate state/local collections.",
        ],
    }
    (output / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


def main() -> None:
    """Run the bounded public acquisition."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--inspect-itep", action="store_true",
                        help="Check downloadable workbook identity without retaining bytes")
    args = parser.parse_args()
    acquire(args.output, inspect_historical_rates=args.inspect_itep)


if __name__ == "__main__":
    main()
