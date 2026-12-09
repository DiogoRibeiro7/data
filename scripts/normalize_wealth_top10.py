#!/usr/bin/env python3
"""Normalize the exact CC0 DataverseNL v1.2 wealth workbook without imputation."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import re
import xml.etree.ElementTree as ET
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "datasets" / "alfani-schifano-wealth-top10"
SOURCE = DATASET / "raw" / "Wealth_Top10_percent_share.xlsx"
OUTPUT = DATASET / "derived" / "wealth_top10_observations.csv"
SOURCE_SHA256 = "95d5552aab4e3d3c2c54aa0acff4dd04f5eff23c7d05f1509aab20ed9d2bae8b"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
HEADER = ("Webmapper code", "Webmapper numeric code", "ccode", "country name",
          "start year", "end year", *(str(year) for year in range(1500, 2051)))
COLUMNS = ("webmapper_code", "webmapper_numeric_code", "ccode", "country_name",
           "start_year", "end_year", "year", "wealth_top10_percent", "source_row")


def column_number(address: str, row: int) -> int:
    """Convert an XLSX coordinate to a zero-based column; reject mismatched rows."""
    match = re.fullmatch(r"([A-Z]+)([1-9][0-9]*)", address)
    if match is None or int(match[2]) != row:
        raise ValueError(f"Invalid cell coordinate: {address}")
    number = 0
    for letter in match[1]:
        number = number * 26 + ord(letter) - ord("A") + 1
    return number - 1


def normalize(source: Path) -> bytes:
    """Produce stable UTF-8 CSV from the pinned workbook, preserving numeric lexemes."""
    payload = source.read_bytes()
    if hashlib.sha256(payload).hexdigest() != SOURCE_SHA256:
        raise ValueError("Workbook SHA-256 differs from reviewed DataverseNL v1.2")
    with ZipFile(io.BytesIO(payload)) as archive:
        workbook = ET.fromstring(archive.read("xl/workbook.xml"))
        sheets = workbook.findall(f"{NS}sheets/{NS}sheet")
        if len(sheets) != 1 or sheets[0].get("name") != "Sheet1":
            raise ValueError("Unexpected worksheet inventory")
        strings = ["".join(t.text or "" for t in node.iter(f"{NS}t"))
                   for node in ET.fromstring(archive.read("xl/sharedStrings.xml"))]
        sheet = ET.fromstring(archive.read("xl/worksheets/sheet1.xml"))
    if sheet.find(f"{NS}mergeCells") is not None or sheet.find(f".//{NS}f") is not None:
        raise ValueError("Merged or formula cells are unsupported")
    out = io.StringIO(newline="")
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(COLUMNS)
    previous_row = 0
    seen_header = False
    keys: set[tuple[str, int]] = set()
    country_names: set[str] = set()
    year_values: set[int] = set()
    for node in sheet.findall(f"{NS}sheetData/{NS}row"):
        row = int(node.attrib["r"])
        if row <= previous_row:
            raise ValueError("Duplicate or unordered source rows")
        previous_row = row
        cells: dict[int, tuple[str, str]] = {}
        for cell in node.findall(f"{NS}c"):
            column = column_number(cell.attrib["r"], row)
            if column in cells or not 0 <= column < len(HEADER):
                raise ValueError("Duplicate or unexpected source column")
            raw = cell.findtext(f"{NS}v")
            if raw is None or raw == "":
                continue
            kind = cell.get("t", "n")
            if kind not in {"n", "s"}:
                raise ValueError("Unsupported source cell type")
            value = strings[int(raw)] if kind == "s" else raw
            cells[column] = (value, kind)
        if row < 3:
            continue
        if row == 3:
            if tuple(cells.get(i, ("", ""))[0] for i in range(len(HEADER))) != HEADER:
                raise ValueError("Unexpected Webmapper header or years")
            seen_header = True
            continue
        values = [(i, value, kind) for i, (value, kind) in sorted(cells.items()) if i >= 6]
        if not values:
            continue  # Historical map entities without estimates are not observations.
        if not seen_header or any(i not in cells for i in range(6)):
            raise ValueError("Observation lacks source metadata")
        metadata = tuple(cells[i][0] for i in range(6))
        if any(not re.fullmatch(r"[0-9]+", metadata[i]) for i in (1, 2, 4, 5)):
            raise ValueError("Invalid source code or map year")
        for column, value, kind in values:
            year = int(HEADER[column])
            if kind != "n" or not Decimal(value).is_finite() or not 0 <= Decimal(value) <= 100:
                raise ValueError("Invalid wealth percentage")
            key = (metadata[2], year)
            if key in keys:
                raise ValueError("Duplicate country code and year")
            keys.add(key)
            country_names.add(metadata[3])
            year_values.add(year)
            writer.writerow((*metadata, year, value, row))
    if not seen_header or len(keys) != 240 or len(country_names) != 39:
        raise ValueError("Unexpected observation or country count")
    if len({code for code, _ in keys}) != 39 or (min(year_values), max(year_values)) != (1820, 2010):
        raise ValueError("Unexpected country code count or year range")
    return out.getvalue().encode("utf-8")


def main() -> None:
    """Generate or verify the committed derived file, without network access."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    payload = normalize(args.source)
    if args.check:
        if args.output.read_bytes() != payload:
            raise SystemExit("Derived wealth CSV differs from pinned workbook")
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(payload)
    print(f"240 observations: SHA-256 {hashlib.sha256(payload).hexdigest()}")


if __name__ == "__main__":
    main()
