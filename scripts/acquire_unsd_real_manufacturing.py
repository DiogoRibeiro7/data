"""Acquire the UNSD manufacturing-only constant-price series for review.

The UNdata record explicitly identifies manufacturing (ISIC D in the source
classification) and constant 2020 US dollars. Retrieve one published series,
not the entire national-accounts database. No promotion or cloud writes.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import zipfile
from datetime import datetime
from decimal import Decimal, InvalidOperation
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any
from urllib.parse import urlencode

from acquire_innovation_convergence import EU27, fetch, save

BASE = "https://data.un.org"
FILTER = "grID:202;currID:USD;pcFlag:0;itID:12"
SOURCE = f"{BASE}/Data.aspx?" + urlencode({"d": "SNAAMA", "f": FILTER})
DOWNLOAD = f"{BASE}/Handlers/DownloadHandler.ashx?" + urlencode(
    {"DataFilter": FILTER, "DataMartId": "SNAAMA", "Format": "csv", "c": "2,3,5,6"}
)
TERMS = f"{BASE}/Host.aspx?Content=UNdataUse"
FOOTNOTES = f"{BASE}/_Docs/UNdata_footnotes.xlsx"
START, END = 1995, 2024
YEARS = set(range(START, END + 1))
MAX_CSV_BYTES = 16 * 1024 * 1024
ITEM = "Manufacturing (ISIC D)"
TITLE = "Gross Value Added by Kind of Economic Activity at constant (2020) prices - US dollars"
# Use publisher labels, not substring matching. In particular, mainland China
# must not be combined with Hong Kong or Macao, and Europe is not the EU-27.
COUNTRY_NAMES = {
    "Austria": "AUT", "Belgium": "BEL", "Bulgaria": "BGR",
    "Croatia": "HRV", "Cyprus": "CYP", "Czechia": "CZE",
    "Denmark": "DNK", "Estonia": "EST", "Finland": "FIN",
    "France": "FRA", "Germany": "DEU", "Greece": "GRC",
    "Hungary": "HUN", "Ireland": "IRL", "Italy": "ITA",
    "Latvia": "LVA", "Lithuania": "LTU", "Luxembourg": "LUX",
    "Malta": "MLT", "Netherlands": "NLD", "Poland": "POL",
    "Portugal": "PRT", "Romania": "ROU", "Slovakia": "SVK",
    "Slovenia": "SVN", "Spain": "ESP", "Sweden": "SWE",
    "China (mainland)": "CHN", "United States": "USA",
    "United Kingdom of Great Britain and Northern Ireland": "GBR", "Japan": "JPN",
}
TARGETS = tuple(sorted(set(EU27) | {"CHN", "USA", "GBR", "JPN"}))


class PageText(HTMLParser):
    """Extract visible page text for the price-base and release checks."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.hidden = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style"}:
            self.hidden += 1

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style"} and self.hidden:
            self.hidden -= 1

    def handle_data(self, data: str) -> None:
        if not self.hidden:
            self.parts.append(data)


def verify_source_page(raw: bytes) -> str:
    """Refuse an unexpected indicator, price base or missing release stamp."""
    parser = PageText()
    parser.feed(raw.decode("utf-8-sig"))
    text = " ".join(" ".join(parser.parts).split())
    if TITLE.casefold() not in text.casefold() or ITEM not in text:
        raise ValueError("UNdata source page no longer identifies constant 2020 USD manufacturing")
    dates = set(re.findall(r"Last update in UNdata:\s*(\d{4}/\d{2}/\d{2})", text))
    if len(dates) != 1:
        raise ValueError("UNdata release stamp missing or ambiguous")
    return datetime.strptime(dates.pop(), "%Y/%m/%d").date().isoformat()


def extract_csv(raw: bytes) -> tuple[str, bytes]:
    """Read exactly one bounded CSV member without extracting archive paths."""
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        members = [entry for entry in archive.infolist() if not entry.is_dir()]
        if len(members) != 1 or not members[0].filename.lower().endswith(".csv"):
            raise ValueError("Expected one CSV in UNdata download archive")
        member = members[0]
        if not 0 < member.file_size <= MAX_CSV_BYTES:
            raise ValueError("Unexpected uncompressed CSV size")
        with archive.open(member) as stream:
            csv_bytes = stream.read(MAX_CSV_BYTES + 1)
        if len(csv_bytes) != member.file_size:
            raise ValueError("CSV size differs from archive declaration")
        return member.filename, csv_bytes


def parse_value(raw: str) -> Decimal | None:
    """Keep exact numeric precision; distinguish missing from observed zero."""
    value = raw.strip()
    if value in {"", "..", "..."}:
        return None
    if "," in value:
        if not re.fullmatch(r"[+-]?\d{1,3}(?:,\d{3})+(?:\.\d+)?", value):
            raise ValueError(f"Unexpected grouped numeric value: {value!r}")
        value = value.replace(",", "")
    try:
        result = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"Invalid observation: {value!r}") from exc
    if not result.is_finite() or result < 0:
        raise ValueError(f"Nonfinite or negative manufacturing value: {value!r}")
    return result


def audit_csv(raw: bytes) -> dict[str, Any]:
    """Validate the source slice and report its observed target-country grid."""
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    header = next(reader, [])
    required = ("Country or Area", "Year", "Item", "Value")
    if len(set(header)) != len(header) or not set(required).issubset(header):
        raise ValueError(f"Unexpected UNdata CSV columns: {header}")
    ix = {key: header.index(key) for key in required}
    seen: set[tuple[str, int]] = set()
    values: dict[tuple[str, int], Decimal | None] = {}
    footer = False
    footer_rows = 0
    for row in reader:
        if not row or not any(cell.strip() for cell in row):
            continue
        if row[0].strip().rstrip(":").casefold() in {"footnote", "footnotes", "source", "sources"}:
            footer = True
        if footer:
            # Keep source footnotes in the unchanged CSV; never parse them as
            # observations, and refuse a data record after a footer.
            if len(row) == len(header) and row[ix["Year"]].strip().isdigit():
                raise ValueError("Unexpected data row after footer")
            footer_rows += 1
            continue
        if len(row) != len(header):
            raise ValueError("Unexpected CSV row width")
        country = row[ix["Country or Area"]].strip()
        item = row[ix["Item"]].strip()
        year = int(row[ix["Year"]].strip())
        if not country or item != ITEM or not 1970 <= year <= 2100:
            raise ValueError(f"Unexpected UNdata observation: {country}/{item}/{year}")
        key = (country, year)
        if key in seen:
            raise ValueError(f"Duplicate UNdata country-year: {key}")
        seen.add(key)
        value = parse_value(row[ix["Value"]])
        code = COUNTRY_NAMES.get(country)
        if code is not None and year in YEARS:
            target_key = (code, year)
            if target_key in values:
                raise ValueError(f"Duplicate target country-year: {target_key}")
            values[target_key] = value
    coverage: dict[str, Any] = {}
    observed_years: dict[str, set[int]] = {}
    for code in TARGETS:
        present = {year: v for (c, year), v in values.items() if c == code}
        observed = {year for year, v in present.items() if v is not None}
        positive = {year for year, v in present.items() if v is not None and v > 0}
        observed_years[code] = positive
        coverage[code] = {
            "requested": len(YEARS), "records": len(present),
            "observed": len(observed), "positive": len(positive),
            "explicit_nulls": len(present) - len(observed),
            "absent": len(YEARS) - len(present),
            "first_observed": min(observed, default=None),
            "last_observed": max(observed, default=None),
            "observed_years": sorted(observed),
        }
    # The candidate must materially improve on the single WDI China cell.
    # Require a substantial positive common comparison window, but do not
    # fabricate balance or fill the missing years.
    primary = set.intersection(*(observed_years[c] for c in ("CHN", "USA", "PRT")))
    if len(primary) < 20:
        raise ValueError("Fewer than 20 positive common China/US/Portugal years")
    complete_eu = set.intersection(*(observed_years[c] for c in EU27))
    return {
        "source_records": len(seen), "footer_rows": footer_rows,
        "coverage": coverage,
        "primary_common_years": sorted(primary),
        "complete_fixed_eu27_years": sorted(complete_eu),
        "primary_and_eu27_common_years": sorted(primary & complete_eu),
    }


def acquire(output: Path) -> None:
    """Publish a review-only candidate folder after all validations pass."""
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".unsd-manufacturing-", dir=output.parent) as tmp:
        stage = Path(tmp) / "snapshot"
        stage.mkdir()
        page, page_info = fetch(SOURCE)
        release = verify_source_page(page)
        raw, info = fetch(DOWNLOAD)
        member, csv_bytes = extract_csv(raw)
        audit = audit_csv(csv_bytes)
        # Recheck the release after the download; a changing release cannot
        # be treated as one snapshot. This does not prove atomic server reads.
        page_after, after_info = fetch(SOURCE)
        if verify_source_page(page_after) != release:
            raise ValueError("UNdata release changed during acquisition")
        records = [
            save(stage, "source-page.html", page, page_info),
            save(stage, "manufacturing.zip", raw, info, archive_member=member),
            save(stage, "manufacturing.csv", csv_bytes, {
                "derived_from": "manufacturing.zip", "archive_member": member,
                "transformation": "byte-exact extraction only",
            }),
            save(stage, "source-page-after.html", page_after, after_info),
        ]
        manifest = {
            "schema_version": 1, "status": "candidate-not-canonical",
            "publisher": "United Nations Statistics Division (UNdata, SNAAMA)",
            "source": SOURCE, "source_updated": release,
            "reuse_policy": TERMS, "source_footnotes": FOOTNOTES,
            "scope": "european-paradox-real-manufacturing",
            "indicator": ITEM, "unit": "constant 2020 US dollars",
            "start": START, "end": END, "target_countries": list(TARGETS),
            "files": records, "audit": audit, "review_required": True,
            "interpretation_limits": [
                "Independent UNSD vintage, not an interpolation of the WDI series.",
                "Do not splice constant 2015 and constant 2020 dollar levels.",
                "Use same-source real indices and common observed endpoints.",
                "Fixed EU-27 total requires complete members in consistent units.",
                "The source includes estimates; review country methods and footnotes.",
                "The archive includes the single manufacturing series for all countries and years; analysis selects the declared target grid.",
            ],
        }
        (stage / "manifest.json").write_text(
            json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8",
        )
        stage.rename(output)


def main() -> None:
    """Command-line entry point for the bounded source acquisition."""
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    acquire(args.output)
    print(f"Review-only candidate saved to {args.output}")


if __name__ == "__main__":
    main()
