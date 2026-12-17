#!/usr/bin/env python3
"""One tidy table of European population by UN World Population Prospects revision.

Reads the three stored snapshots (archive zips 1992 to 2002, R package tables 2010 to 2019, WPP 2024
CSV files), keeps the sovereign European countries with at least 100 thousand inhabitants and writes
``datasets/un-wpp-europe-tidy-2026-12-16/derived``:

- ``population_by_revision.csv``: total population in thousands every five years, by revision and
  variant (estimate, medium, high, low, lower80, upper80, lower95, upper95 where published).
- ``wpp2024_annual.csv``: WPP 2024 annual population by variant, 1950 to 2100.
- ``wpp2024_components.csv``: births, deaths and net migration, medium variant, 1950 to 2100.

Every input is checked against the SHA-256 in its dataset's metadata before it is read. No value is
interpolated or adjusted. Needs xlrd for the 1992 to 1996 workbooks.

    python -I scripts/build_un_wpp_europe_tidy.py
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import io
import re
import zipfile
from collections.abc import Iterator
from pathlib import Path

import xlrd
import yaml

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = "un-wpp-archive-revisions-1992-2002-2026-12-16"
R_TABLES = "un-wpp-revisions-2010-2019-r-tables-2026-12-16"
CURRENT = "un-wpp-2024-total-population-indicators-2026-12-16"
OUTPUT = ROOT / "datasets" / "un-wpp-europe-tidy-2026-12-16" / "derived"

COUNTRIES = {
    8: ("ALB", "Albania"), 40: ("AUT", "Austria"), 112: ("BLR", "Belarus"), 56: ("BEL", "Belgium"),
    70: ("BIH", "Bosnia and Herzegovina"), 100: ("BGR", "Bulgaria"), 191: ("HRV", "Croatia"),
    203: ("CZE", "Czechia"), 208: ("DNK", "Denmark"), 233: ("EST", "Estonia"), 246: ("FIN", "Finland"),
    250: ("FRA", "France"), 276: ("DEU", "Germany"), 300: ("GRC", "Greece"), 348: ("HUN", "Hungary"),
    352: ("ISL", "Iceland"), 372: ("IRL", "Ireland"), 380: ("ITA", "Italy"), 412: ("XKX", "Kosovo"),
    428: ("LVA", "Latvia"), 440: ("LTU", "Lithuania"), 442: ("LUX", "Luxembourg"), 470: ("MLT", "Malta"),
    498: ("MDA", "Moldova"), 499: ("MNE", "Montenegro"), 528: ("NLD", "Netherlands"),
    807: ("MKD", "North Macedonia"), 578: ("NOR", "Norway"), 616: ("POL", "Poland"),
    620: ("PRT", "Portugal"), 642: ("ROU", "Romania"), 643: ("RUS", "Russia"), 688: ("SRB", "Serbia"),
    703: ("SVK", "Slovakia"), 705: ("SVN", "Slovenia"), 724: ("ESP", "Spain"), 752: ("SWE", "Sweden"),
    756: ("CHE", "Switzerland"), 804: ("UKR", "Ukraine"), 826: ("GBR", "United Kingdom"),
}
Row = tuple[int, int, int, str, float]  # revision, location, year, variant, thousand


def sha256(body: bytes) -> str:
    return hashlib.sha256(body).hexdigest()


def stored(dataset: str, name: str) -> bytes:
    """A raw file of a registry dataset, refused when it differs from its metadata."""
    folder = ROOT / "datasets" / dataset
    metadata = yaml.safe_load((folder / "metadata.yaml").read_text(encoding="utf-8"))
    pins = {item["path"]: item["sha256"] for item in metadata["files"]}
    body = (folder / "raw" / name).read_bytes()
    if pins[f"raw/{name}"] != sha256(body):
        raise SystemExit(f"{dataset}/raw/{name}: digest differs from metadata.yaml")
    return body


def from_workbook(revision: int) -> Iterator[Row]:
    """The 1992, 1994 and 1996 workbooks: one sheet per variant, years in the header row."""
    archive = zipfile.ZipFile(io.BytesIO(stored(ARCHIVE, f"WPP{revision}-Excel-files.zip")))
    book = xlrd.open_workbook(file_contents=archive.read(f"WPP{revision}_TOTAL_POPULATION_BOTH_SEXES.xls"))
    variants = {"ESTIMATES": "estimate", "MEDIUM": "medium", "HIGH": "high", "LOW": "low"}
    for sheet_name, variant in variants.items():
        sheet = book.sheet_by_name(sheet_name)
        years: dict[int, int] = {}
        code_column = None
        for i in range(sheet.nrows):
            values = sheet.row_values(i)
            if "Country code" in values:
                code_column = values.index("Country code")
            found = {j: int(float(v)) for j, v in enumerate(values) if re.fullmatch(r"(19|20)\d\d(\.0)?", str(v))}
            if len(found) >= 5 and not years:
                years = found
                continue
            if years and code_column is not None and values[code_column] in COUNTRIES:
                for column, year in years.items():
                    yield revision, int(values[code_column]), year, variant, float(values[column])


def from_csv_archive(revision: int) -> Iterator[Row]:
    """The 1998, 2000 and 2002 CSV archives: annual and interpolated, so only every fifth year is kept."""
    archive = zipfile.ZipFile(io.BytesIO(stored(ARCHIVE, f"WPP{revision}-CSV-data.zip")))
    variants = {"Medium": "medium", "High": "high", "Low": "low"}
    with archive.open(f"WPP{revision}_TotalPopulationBySex.csv") as handle:
        for row in csv.DictReader(io.TextIOWrapper(handle, encoding="latin-1")):
            year, code = int(row["Time"]), int(row["LocID"])
            if code in COUNTRIES and year % 5 == 0 and row["Variant"] in variants:
                variant = variants[row["Variant"]]
                last_estimate = {1998: 1995, 2000: 2000, 2002: 2000}[revision]
                if variant == "medium" and year <= last_estimate:
                    variant = "estimate"
                if row["PopTotal"]:
                    yield revision, code, year, variant, float(row["PopTotal"])


def r_table(package: str, name: str) -> list[dict[str, str]]:
    text = stored(R_TABLES, f"{package}/{name}.txt").decode("utf-8", errors="replace")
    return list(csv.DictReader(io.StringIO(text), delimiter="\t"))


def from_r_tables(revision: int) -> Iterator[Row]:
    """Sums over sex and age of the R package tables; limits are published as totals."""
    package = f"wpp{revision}"
    last_estimate = {2010: 2010, 2012: 2010, 2015: 2015, 2017: 2015, 2019: 2020}[revision]
    tables = [("popF", None), ("popM", None)]
    if revision > 2010:
        tables += [("popFprojMed", "medium"), ("popMprojMed", "medium")]
    totals: dict[tuple[int, int, str], float] = {}
    counts: dict[tuple[int, int, str], int] = {}
    for name, variant in tables:
        for row in r_table(package, name):
            code = int(row["country_code"])
            if code not in COUNTRIES:
                continue
            for column, value in row.items():
                if re.fullmatch(r"\d{4}", column or "") and value not in ("", "NA"):
                    year = int(column)
                    kind = variant or ("estimate" if year <= last_estimate else "medium")
                    key = (code, year, kind)
                    totals[key] = totals.get(key, 0.0) + float(value)
                    counts[key] = counts.get(key, 0) + 1
    if len({n for (_, year, _), n in counts.items() if year >= 1990}) != 1:
        raise SystemExit(f"{package}: age groups missing for some country and year")
    for (code, year, kind), total in totals.items():
        yield revision, code, year, kind, total
    if revision > 2010:
        for suffix, kind in (("80l", "lower80"), ("80u", "upper80"), ("95l", "lower95"), ("95u", "upper95")):
            for row in r_table(package, f"popproj{suffix}"):
                code = int(row["country_code"])
                if code in COUNTRIES:
                    for column, value in row.items():
                        if re.fullmatch(r"\d{4}", column or "") and value not in ("", "NA"):
                            yield revision, code, int(column), kind, float(value)


def current(name: str) -> Iterator[dict[str, str]]:
    body = gzip.decompress(stored(CURRENT, name)).decode("utf-8-sig")
    for row in csv.DictReader(io.StringIO(body)):
        if row["LocID"].isdigit() and int(row["LocID"]) in COUNTRIES:
            yield row


def slug(variant: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", variant.lower()).strip("_")


def write(path: Path, header: list[str], rows: list[list[object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
    print(path.name, len(rows), "rows", sha256(path.read_bytes()))


def main() -> None:
    rows: list[Row] = []
    for revision in (1992, 1994, 1996):
        rows += from_workbook(revision)
    for revision in (1998, 2000, 2002):
        rows += from_csv_archive(revision)
    for revision in (2010, 2012, 2015, 2017, 2019):
        rows += from_r_tables(revision)

    annual: list[list[object]] = []
    for row in current("WPP2024_TotalPopulationBySex.csv.gz"):
        code, year, total = int(row["LocID"]), int(row["Time"]), float(row["PopTotal"])
        variant = slug(row["Variant"])
        kind = "estimate" if variant == "medium" and year <= 2023 else variant
        annual.append([COUNTRIES[code][0], year, kind, f"{total:.3f}"])
        short = {"medium": "medium", "lower_80_pi": "lower80", "upper_80_pi": "upper80",
                 "lower_95_pi": "lower95", "upper_95_pi": "upper95", "high": "high", "low": "low",
                 "estimate": "estimate"}.get(kind)
        if year % 5 == 0 and short:
            rows.append((2024, code, year, short, total))

    seen: dict[tuple[int, int, int, str], float] = {}
    for revision, code, year, variant, value in rows:
        key = (revision, code, year, variant)
        if key in seen:
            raise SystemExit(f"duplicate {key}")
        if not value > 0:
            raise SystemExit(f"non-positive population {key}")
        seen[key] = value
    table = [[r, code, *COUNTRIES[code], year, variant, f"{value:.3f}"]
             for (r, code, year, variant), value in sorted(seen.items())]
    write(OUTPUT / "population_by_revision.csv",
          ["revision", "un_code", "iso3", "country", "year", "variant", "population_thousand"], table)
    write(OUTPUT / "wpp2024_annual.csv", ["iso3", "year", "variant", "population_thousand"], sorted(annual))
    components = [[COUNTRIES[int(r["LocID"])][0], int(r["Time"]), r["TPopulation1Jan"], r["TPopulation1July"],
                   r["Births"], r["Deaths"], r["NetMigrations"], r["TFR"], r["LEx"]]
                  for r in current("WPP2024_Demographic_Indicators_Medium.csv.gz")]
    write(OUTPUT / "wpp2024_components.csv",
          ["iso3", "year", "population_1jan_thousand", "population_1jul_thousand", "births_thousand",
           "deaths_thousand", "net_migration_thousand", "total_fertility", "life_expectancy"], sorted(components))


if __name__ == "__main__":
    main()
