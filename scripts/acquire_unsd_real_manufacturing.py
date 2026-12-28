"""Acquire the UNSD manufacturing-only constant-price series for review.

Use the documented UNSD AMA API for constant 2020 US dollar value added.
The API returns all activities; retain the exact response and select only
manufacturing (item 12). No promotion or cloud writes.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import time
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from acquire_innovation_convergence import AGENT, EU27, MAX_BYTES, fetch, save

BASE = "https://unstats.un.org/unsd/amaapi/api"
SOURCE = "https://unstats.un.org/unsd/snaama/"
API_DOCS = "https://unstats.un.org/unsd/amaapi/swagger/index.html"
SERIES = f"{BASE}/Series/24"
DOWNLOAD = f"{BASE}/Data/basic/24"
RELEASE = f"{BASE}/Data/lastupdated"
FOOTNOTES = f"{BASE}/Data/footnotes"
TERMS = "https://data.un.org/Host.aspx?Content=UNdataUse"
START, END = 1995, 2024
YEARS = set(range(START, END + 1))
ITEM_ID = 12
SERIES_ID = 24
GROUP_ID = 202
ITEM = "Manufacturing (ISIC D)"
TITLE = "Value Added by Economic Activity, at constant 2020 prices - US Dollars"
UNIT = "US$"
# UN M49 codes disambiguate country/area names and fixed membership.
M49 = {
    "AUT": 40, "BEL": 56, "BGR": 100, "HRV": 191, "CYP": 196,
    "CZE": 203, "DNK": 208, "EST": 233, "FIN": 246, "FRA": 250,
    "DEU": 276, "GRC": 300, "HUN": 348, "IRL": 372, "ITA": 380,
    "LVA": 428, "LTU": 440, "LUX": 442, "MLT": 470, "NLD": 528,
    "POL": 616, "PRT": 620, "ROU": 642, "SVK": 703, "SVN": 705,
    "ESP": 724, "SWE": 752, "CHN": 156, "USA": 840, "GBR": 826,
    "JPN": 392,
}
ISO_BY_M49 = {value: key for key, value in M49.items()}
COUNTRY_CODES = sorted(ISO_BY_M49)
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


def json_bytes(value: Any) -> bytes:
    """Encode the precise request body recorded in the candidate."""
    return json.dumps(value, separators=(",", ":"), allow_nan=False).encode("utf-8")


def decode_json(raw: bytes) -> Any:
    """Decode provider numbers without rounding their decimal representation."""
    return json.loads(raw, parse_float=Decimal)


def verify_release(raw: bytes) -> str:
    """Require the documented API release timestamp."""
    value = decode_json(raw)
    if not isinstance(value, str) or not re.fullmatch(
        r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", value,
    ):
        raise ValueError(f"Unexpected UNSD release timestamp: {value!r}")
    return datetime.fromisoformat(value).isoformat()


def verify_series(raw: bytes) -> None:
    """Reject metadata for a different group, price base or currency."""
    data = decode_json(raw)
    expected = {
        "serieCode": SERIES_ID, "groupId": GROUP_ID, "serieName": TITLE,
        "unitMeasureType": UNIT,
    }
    if not isinstance(data, dict) or any(data.get(k) != v for k, v in expected.items()):
        raise ValueError("Unexpected UNSD series metadata")


def post(url: str, body: bytes) -> tuple[bytes, dict[str, Any]]:
    """Read the documented query-only POST endpoint with bounded retries."""
    for attempt in range(3):
        try:
            request = Request(url, data=body, headers={
                "User-Agent": AGENT, "Accept-Encoding": "identity",
                "Accept": "application/json", "Content-Type": "application/json",
            })
            with urlopen(request, timeout=120) as response:
                raw = response.read(MAX_BYTES + 1)
                if not 0 < len(raw) <= MAX_BYTES:
                    raise ValueError(f"Unexpected response size: {url}")
                if response.headers.get("Content-Encoding", "identity") != "identity":
                    raise ValueError("Unexpected content encoding")
                if response.headers.get_content_type() != "application/json":
                    raise ValueError("Expected UNSD JSON response")
                return raw, {
                    "url": url, "response_url": response.geturl(),
                    "method": "POST", "retrieved_utc": datetime.now(UTC).isoformat(),
                    "http_last_modified": response.headers.get("Last-Modified"),
                    "http_etag": response.headers.get("ETag"),
                    "content_type": response.headers.get("Content-Type"),
                }
        except HTTPError as exc:
            if (exc.code != 429 and not 500 <= exc.code < 600) or attempt == 2:
                raise
        except (URLError, TimeoutError, ConnectionError):
            if attempt == 2:
                raise
        time.sleep(2**attempt)
    raise RuntimeError("Unreachable retry state")


def check_country_year(row: dict[str, Any]) -> tuple[int, int]:
    """Require an explicitly requested country and year, with matching label."""
    code, year = row.get("countryCode"), row.get("fiscalYear")
    if type(code) is not int or code not in ISO_BY_M49:
        raise ValueError(f"Unexpected UNSD M49 code: {code!r}")
    if type(year) is not int or year not in YEARS:
        raise ValueError(f"Unexpected UNSD year: {year!r}")
    if COUNTRY_NAMES.get(row.get("countryName")) != ISO_BY_M49[code]:
        raise ValueError(f"Unexpected UNSD country label: {row.get('countryName')!r}")
    return code, year


def manufacturing_csv(raw: bytes) -> tuple[bytes, int]:
    """Select item 12 from the exact published constant-price API response."""
    rows = decode_json(raw)
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a nonempty UNSD data array")
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["Country or Area", "Year", "Item", "Value", "M49 code", "Observation note"])
    seen: set[tuple[int, int, int]] = set()
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Expected UNSD observation object")
        code, year = check_country_year(row)
        if (row.get("serieCode"), row.get("serieName"), row.get("unit")) != (
            SERIES_ID, TITLE, UNIT,
        ):
            raise ValueError("Unexpected UNSD observation series or unit")
        item = row.get("itemId")
        if type(item) is not int:
            raise ValueError("Missing or invalid UNSD item ID")
        key = (code, year, item)
        if key in seen:
            raise ValueError(f"Duplicate UNSD API key: {key}")
        seen.add(key)
        if item != ITEM_ID:
            if row.get("itemName") == ITEM:
                raise ValueError("Manufacturing label attached to another item ID")
            continue
        if row.get("itemName") != ITEM:
            raise ValueError("Unexpected manufacturing label")
        if "observationValue" not in row:
            raise ValueError("Manufacturing observation value field missing")
        value = row["observationValue"]
        if value is not None and type(value) not in (int, Decimal):
            raise ValueError("Unexpected manufacturing observation value type")
        if value is not None:
            parse_value(str(value))
        note = row.get("observationNote")
        if note is not None and not isinstance(note, str):
            raise ValueError("Unexpected observation note")
        writer.writerow([row["countryName"], year, ITEM, value, code, note])
    return stream.getvalue().encode("utf-8"), len(rows)


def manufacturing_footnotes(raw: bytes) -> tuple[bytes, int]:
    """Keep the original footnotes plus a filtered constant-price item slice."""
    rows = decode_json(raw)
    if not isinstance(rows, list):
        raise ValueError("Expected UNSD footnote array")
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["M49 code", "Country or Area", "Year", "Item", "Footnote"])
    count = 0
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Expected UNSD footnote object")
        code, year = check_country_year(row)
        if row.get("groupID") != GROUP_ID or row.get("itemId") != ITEM_ID:
            continue
        if row.get("itemName") != ITEM or not isinstance(row.get("footnoteText"), str):
            raise ValueError("Unexpected UNSD manufacturing footnote")
        writer.writerow([code, row["countryName"], year, ITEM, row["footnoteText"]])
        count += 1
    return stream.getvalue().encode("utf-8"), count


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
        release_raw, release_info = fetch(RELEASE)
        release = verify_release(release_raw)
        metadata, metadata_info = fetch(SERIES)
        verify_series(metadata)
        body = json_bytes({"paramCodes": COUNTRY_CODES, "years": sorted(YEARS)})
        raw, info = post(DOWNLOAD, body)
        csv_bytes, api_rows = manufacturing_csv(raw)
        audit = audit_csv(csv_bytes)
        footnote_body = json_bytes([COUNTRY_CODES, [SERIES_ID], sorted(YEARS)])
        footnote_raw, footnote_info = post(FOOTNOTES, footnote_body)
        footnote_csv, footnote_count = manufacturing_footnotes(footnote_raw)
        release_after, after_info = fetch(RELEASE)
        if verify_release(release_after) != release:
            raise ValueError("UNSD release changed during acquisition")
        records = [
            save(stage, "release.json", release_raw, release_info),
            save(stage, "series.json", metadata, metadata_info),
            save(stage, "data-request.json", body, {"request_url": DOWNLOAD}),
            save(stage, "data-response.json", raw, info, request="data-request.json"),
            save(stage, "manufacturing.csv", csv_bytes, {
                "derived_from": "data-response.json", "item_id": ITEM_ID,
                "transformation": "item filter and CSV projection; decimal text preserved",
            }),
            save(stage, "footnotes-request.json", footnote_body, {"request_url": FOOTNOTES}),
            save(stage, "footnotes-response.json", footnote_raw, footnote_info,
                 request="footnotes-request.json"),
            save(stage, "manufacturing-footnotes.csv", footnote_csv, {
                "derived_from": "footnotes-response.json", "group_id": GROUP_ID,
                "item_id": ITEM_ID,
            }),
            save(stage, "release-after.json", release_after, after_info),
        ]
        manifest = {
            "schema_version": 2, "status": "candidate-not-canonical",
            "publisher": "United Nations Statistics Division (SNAAMA)",
            "source": SOURCE, "api_documentation": API_DOCS, "source_updated": release,
            "reuse_policy": TERMS, "source_footnotes": FOOTNOTES,
            "scope": "european-paradox-real-manufacturing",
            "indicator": ITEM, "unit": "constant 2020 US dollars",
            "series_id": SERIES_ID, "item_id": ITEM_ID,
            "start": START, "end": END, "target_countries": list(TARGETS),
            "files": records, "audit": audit, "review_required": True,
            "api_response_rows": api_rows, "manufacturing_footnote_rows": footnote_count,
            "interpretation_limits": [
                "Independent UNSD vintage, not an interpolation of the WDI series.",
                "Do not splice constant 2015 and constant 2020 dollar levels.",
                "Use same-source real indices and common observed endpoints.",
                "Fixed EU-27 total requires complete members in consistent units.",
                "The source includes estimates; review country methods and footnotes.",
                "API returns all activities in series 24; select manufacturing item 12 only.",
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
