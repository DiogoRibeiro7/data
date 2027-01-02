#!/usr/bin/env python3
"""Audit exact lottery source archives without reading any survey records.

This is a provenance and availability check, not an empirical analysis.
The Stata reader opens headers and value-label tables only. The authors'
public replication documentation is attributed; only bounded relevant
excerpts, selected schema metadata, member hashes and public fiscal-table
structure are included in the review receipt. No raw archives are retained.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any
from xml.etree import ElementTree

if __package__:
    from .capture_lottery_sources import Fetcher, download
else:
    from capture_lottery_sources import Fetcher, download

ROOT = Path(__file__).resolve().parents[1]
CAPTURE = "capture-2027-01-02/identity.json"
ZENODO_IDENTITY = ROOT / "external/lockwood-allcott-taubinsky-sial-lotteries" / CAPTURE
CENSUS_IDENTITY = ROOT / "external/census-state-lottery-finances" / CAPTURE
DOC_TERMS = re.compile(
    r"restrict|confiden|synthetic|simulat|dummy|fake|access|permission|proprietary|"
    r"license|licence|TESS|AmeriSpeak|NORC|survey", re.IGNORECASE
)
COLUMN_TERMS = re.compile(
    r"lotter|spend|expen|income|weight|sample|wave|valid|qual|survey|state|month|"
    r"2019|2020|2021|play|bias|numer|literacy", re.IGNORECASE
)
EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
WORD_NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
MAX_XML_BYTES = 8 * 1024 * 1024


def verified_bytes(identity: dict[str, Any], fetch: Fetcher = download) -> bytes:
    """Fail closed if any source changed from the reviewed archive identity."""
    pin = identity["archive"]
    response = fetch(pin["url"], pin["bytes"])
    if len(response) != pin["bytes"]:
        raise ValueError("Pinned archive byte count differs")
    if hashlib.sha256(response).hexdigest() != pin["sha256"]:
        raise ValueError("Pinned archive SHA-256 differs")
    return response


def fingerprint(name: str, data: bytes) -> dict[str, Any]:
    """Describe the exact member bytes without including content."""
    return {"path": name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def clean_document_line(value: str) -> str:
    """Redact email addresses and strip excess whitespace from review excerpts."""
    return EMAIL.sub("[email redacted]", " ".join(value.split()))


def readme_excerpts(body: bytes) -> list[str]:
    """Extract bounded relevant paragraphs from the published DOCX README."""
    with zipfile.ZipFile(io.BytesIO(body)) as document:
        member = document.getinfo("word/document.xml")
        if member.file_size > MAX_XML_BYTES:
            raise ValueError("README XML exceeds inspection bound")
        root = ElementTree.fromstring(document.read(member))
    matches = []
    for paragraph in root.findall(".//w:p", WORD_NS):
        line = clean_document_line(
            "".join(node.text or "" for node in paragraph.findall(".//w:t", WORD_NS))
        )
        if DOC_TERMS.search(line):
            matches.append(line[:1200])
    # Prioritise paragraphs bearing directly on access, restrictions or synthetic data.
    priority = re.compile(r"restrict|confiden|synthetic|simulat|dummy|fake|permission|proprietary|licen", re.I)
    return sorted(matches, key=lambda line: not bool(priority.search(line)))[:25]


def stata_schema(body: bytes) -> dict[str, Any]:
    """Inspect Stata metadata only; do not call read(), iterate or load observations."""
    import pandas as pd

    with pd.read_stata(io.BytesIO(body), iterator=True, convert_categoricals=False) as reader:
        labels = reader.variable_labels()
        label_tables = reader.value_labels()
        # The pinned pandas 2.2.3 reader exposes the header's observation count and
        # variable-to-value-label-set mapping through these internal attributes.
        # Fail if the reader contract changes rather than reading the data to infer it.
        names = list(reader._varlist)
        table_names = list(reader._lbllist)
        if len(names) != len(table_names) or set(names) != set(labels):
            raise ValueError("Unexpected Stata header metadata")
        columns = []
        for name, table in zip(names, table_names, strict=True):
            column: dict[str, Any] = {
                "name": name,
                "variable_label": labels[name],
                "value_label_set": table or None,
            }
            if table and COLUMN_TERMS.search(f"{name} {labels[name]}"):
                values = label_tables.get(table, {})
                # These are codebook definitions, never observed values or frequencies.
                if len(values) <= 100:
                    column["codebook_values"] = {str(code): label for code, label in values.items()}
            columns.append(column)
        return {
            "header_observation_count": int(reader._nobs),
            "dataset_label": reader.data_label,
            "columns": columns,
            "records_read": 0,
        }


def codebook_schema(body: bytes) -> dict[str, Any]:
    """Inventory the labelled codebook sheets, without exporting workbook cells."""
    import openpyxl

    workbook = openpyxl.load_workbook(io.BytesIO(body), read_only=True, data_only=True)
    try:
        return {
            "sheets": [
                {"name": sheet.title, "rows": sheet.max_row, "columns": sheet.max_column}
                for sheet in workbook.worksheets
            ]
        }
    finally:
        workbook.close()


def inspect_zenodo(identity: dict[str, Any], fetch: Fetcher = download) -> dict[str, Any]:
    """Inspect only the three previously discovered, exact public archive members."""
    archive_bytes = verified_bytes(identity, fetch)
    paths = identity["review_members"]
    with zipfile.ZipFile(io.BytesIO(archive_bytes)) as archive:
        members = {key: archive.read(path) for key, path in paths.items()}
    return {
        "source": identity["source"],
        "source_release": identity["source_release"],
        "archive_sha256": identity["archive"]["sha256"],
        "members": {key: fingerprint(paths[key], body) for key, body in members.items()},
        "readme": {
            "attribution": "Lockwood, Allcott, Taubinsky and Sial, Zenodo DOI 10.5281/zenodo.10850867",
            "excerpts": readme_excerpts(members["readme"]),
            "scope": "Relevant excerpts of the publicly deposited README; not a legal or data-access determination.",
        },
        "survey_schema": stata_schema(members["survey"]),
        "codebook_schema": codebook_schema(members["codebook"]),
    }


def decode_public_text(data: bytes) -> str:
    """Decode federal table text with an explicit legacy fallback."""
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1252")


def inspect_csv(body: bytes) -> dict[str, Any]:
    """Record public fiscal file headers, row widths and a bounded structural sample."""
    rows = csv.reader(io.StringIO(decode_public_text(body), newline=""))
    header = next(rows, None)
    if not header:
        raise ValueError("Empty Census CSV")
    widths: Counter[int] = Counter()
    examples = []
    for row in rows:
        if not row:
            continue
        widths[len(row)] += 1
        if len(examples) < 3:
            examples.append(row[:20])
    return {"header": header, "rows_after_header": sum(widths.values()), "row_widths": dict(widths),
            "public_fiscal_examples": examples}


def inspect_census(identity: dict[str, Any], fetch: Fetcher = download) -> dict[str, Any]:
    """Inspect public-domain fiscal table layout and documentation, without curation."""
    body = verified_bytes(identity, fetch)
    with zipfile.ZipFile(io.BytesIO(body)) as archive:
        members = []
        for name in sorted(archive.namelist()):
            if name.endswith("/"):
                continue
            content = archive.read(name)
            member = fingerprint(name, content)
            if name.casefold().endswith(".csv"):
                member["csv"] = inspect_csv(content)
            elif name.casefold().endswith(".txt"):
                member["documentation_preview"] = [
                    line[:300] for line in decode_public_text(content).splitlines() if line.strip()
                ][:30]
            members.append(member)
    return {"source": identity["source"], "archive_sha256": identity["archive"]["sha256"],
            "members": members}


def main() -> int:
    """Save independent receipts and print bounded decision-relevant metadata."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source", choices=("both", "zenodo", "census"), default="both")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    failed = False
    tasks = {"zenodo": (ZENODO_IDENTITY, inspect_zenodo), "census": (CENSUS_IDENTITY, inspect_census)}
    for name, (path, inspect) in tasks.items():
        if args.source not in ("both", name):
            continue
        try:
            identity = json.loads(path.read_text(encoding="utf-8"))
            receipt = inspect(identity)
            with (args.output / f"{name}-audit.json").open("x", encoding="utf-8") as file:
                json.dump(receipt, file, ensure_ascii=False, indent=2)
                file.write("\n")
            if name == "zenodo":
                schema = receipt["survey_schema"]
                relevant = [column for column in schema["columns"] if COLUMN_TERMS.search(
                    f"{column['name']} {column['variable_label']}"
                )]
                summary = {
                    "source": receipt["source"],
                    "members": receipt["members"],
                    "readme": receipt["readme"],
                    "header_observation_count": schema["header_observation_count"],
                    "column_count": len(schema["columns"]),
                    "candidate_columns": relevant[:75],
                    "codebook_schema": receipt["codebook_schema"],
                    "records_read": schema["records_read"],
                }
            else:
                summary = receipt
            print(json.dumps(summary, ensure_ascii=False, indent=2))
        except (OSError, ValueError, RuntimeError, TypeError, KeyError, zipfile.BadZipFile) as exc:
            print(f"{name} inspection failed: {exc}")
            failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
