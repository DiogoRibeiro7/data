"""Identify aggregate public data served by Realtime Inequality.

This read-only capture records file identities and structural summaries, not
source observations. It never authenticates, downloads microfiles, publishes
data or grants a redistribution licence.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit, urlunsplit

SITE = "https://realtimeinequality.org/"
MAX_BYTES = 48 * 1024 * 1024
MAX_RESPONSES = 40
HISTORICAL_FIELDS = {"year", "month", "unit", "group", "wealth"}
RELEASE_PATTERN = re.compile(
    r"Monthly data through [A-Za-z]+ \d{4}\s*[—–-]\s*updated \d{1,2} [A-Za-z]+ \d{4}"
)


def public_url(url: str) -> str | None:
    """Return a reproducible HTTPS address, omitting query/fragment credentials."""
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname or parts.username or parts.password:
        return None
    return urlunsplit((parts.scheme, parts.netloc, parts.path, "", ""))


def candidate_path(url: str, resource_type: str, content_type: str) -> bool:
    """Select public data responses, not HTML, scripts or obvious microfiles."""
    safe = public_url(url)
    if not safe:
        return False
    path = urlsplit(safe).path.lower()
    if any(term in path for term in ("microfile", "microdata", "/analytics", "/tracking")):
        return False
    return path.endswith((".csv", ".csv.gz", ".json", ".json.gz")) or (
        resource_type in {"fetch", "xhr"} and any(
            term in content_type.lower() for term in ("csv", "json", "octet-stream", "gzip")
        )
    )


def inspect_csv(body: bytes) -> dict[str, Any]:
    """Summarize a CSV without exposing individual observations or values."""
    text = body.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text, newline=""))
    columns = reader.fieldnames or []
    if not columns or len(columns) > 500 or len(set(columns)) != len(columns):
        raise ValueError("Invalid or repeated CSV header")
    if len(columns) < 2 or any(len(name) > 200 for name in columns):
        raise ValueError("Unrecognized CSV header")
    lookup = {name.strip().lower(): name for name in columns}
    is_aggregate = HISTORICAL_FIELDS <= lookup.keys()
    result: dict[str, Any] = {"format": "csv", "columns": columns, "aggregate_wealth_schema": is_aggregate}
    if not is_aggregate:
        return result
    groups: set[str] = set()
    units: set[str] = set()
    keys: set[tuple[int, int, str, str]] = set()
    periods: set[tuple[int, int]] = set()
    rows = duplicates = invalid_periods = 0
    for row in reader:
        rows += 1
        try:
            year = int(row[lookup["year"]])
            month = int(row[lookup["month"]])
            if not (1900 <= year <= 2100 and 1 <= month <= 12):
                raise ValueError("Invalid period")
        except (ValueError, TypeError):
            invalid_periods += 1
            continue
        group = row[lookup["group"]] or ""
        unit = row[lookup["unit"]] or ""
        groups.add(group)
        units.add(unit)
        key = (year, month, unit, group)
        duplicates += int(key in keys)
        keys.add(key)
        periods.add((year, month))
    result.update({
        "rows": rows,
        "distinct_months": len(periods),
        "first_month": "%04d-%02d" % min(periods) if periods else None,
        "last_month": "%04d-%02d" % max(periods) if periods else None,
        "group_count": len(groups),
        "unit_count": len(units),
        "groups": sorted(groups) if len(groups) <= 100 and all(len(g) <= 80 for g in groups) else None,
        "units": sorted(units) if len(units) <= 30 and all(len(u) <= 80 for u in units) else None,
        "duplicate_period_unit_group_keys": duplicates,
        "invalid_periods": invalid_periods,
        "has_top_001_percent": any(g.strip().lower() == "top 0.01%" for g in groups),
        "has_total": any(g.strip().lower() == "total" for g in groups),
    })
    return result


def inspect_body(raw: bytes) -> dict[str, Any]:
    """Hash decoded HTTP bytes; inspect gzip/JSON/CSV without extracting files."""
    if not raw or len(raw) > MAX_BYTES:
        raise ValueError("Empty file or capture byte limit exceeded")
    data = raw
    compressed = raw.startswith(b"\x1f\x8b")
    if compressed:
        with gzip.GzipFile(fileobj=io.BytesIO(raw)) as stream:
            data = stream.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError("Decompressed file exceeds capture byte limit")
    if data.lstrip().startswith((b"{", b"[")):
        value = json.loads(data)
        details: dict[str, Any] = {"format": "json", "aggregate_wealth_schema": False}
        if isinstance(value, dict):
            details["top_level_keys"] = sorted(value)[:100]
        elif isinstance(value, list):
            details["rows"] = len(value)
            if value and isinstance(value[0], dict):
                details["record_keys"] = sorted(value[0])[:100]
    else:
        details = inspect_csv(data)
    return {
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "gzip_file": compressed,
        **details,
    }


def capture() -> dict[str, Any]:
    """Load the official page and inspect the actual aggregate network resources."""
    from playwright.sync_api import TimeoutError as BrowserTimeout
    from playwright.sync_api import sync_playwright

    report: dict[str, Any] = {
        "schema_version": 1,
        "source_url": SITE,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "purpose": "source-evidence-only",
        "canonical_approval": False,
        "redistribution": "unresolved",
        "candidates": [],
        "errors": [],
    }
    responses: list[Any] = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page(accept_downloads=False)

            def remember(response: Any) -> None:
                # The browser already requests these public resources to render the chart.
                if len(responses) < MAX_RESPONSES and response.ok and candidate_path(
                    response.url,
                    response.request.resource_type,
                    response.headers.get("content-type", ""),
                ):
                    responses.append(response)

            page.on("response", remember)
            page.goto(SITE, wait_until="domcontentloaded", timeout=90_000)
            try:
                page.get_by_role("heading", name="Wealth Inequality", exact=True).wait_for(timeout=90_000)
                page.get_by_text("Download data", exact=True).first.wait_for(timeout=60_000)
            except BrowserTimeout:
                report["errors"].append("Chart or download controls did not finish loading")
            body_text = page.locator("body").inner_text(timeout=15_000)
            report["release_labels"] = sorted(set(RELEASE_PATTERN.findall(body_text)))
            report["download_controls"] = page.get_by_text("Download data", exact=True).count()
            report["historical_option_visible"] = bool(page.get_by_text("Historical data", exact=False).count())
            # Store identities only; a query-dependent URL requires a separate route review.
            seen: set[tuple[str, str]] = set()
            for response in responses:
                url = public_url(response.url)
                if url is None:
                    continue
                try:
                    length = response.headers.get("content-length")
                    if length is not None and int(length) > MAX_BYTES:
                        continue
                    raw = response.body()
                    details = inspect_body(raw)
                except (ValueError, OSError, UnicodeError, csv.Error, RuntimeError) as exc:
                    report["errors"].append(f"{url}: {type(exc).__name__}")
                    continue
                key = (url, details["sha256"])
                if key in seen:
                    continue
                seen.add(key)
                report["candidates"].append({
                    "url_without_query": url,
                    "query_present": bool(urlsplit(response.url).query),
                    "content_type": response.headers.get("content-type"),
                    "last_modified": response.headers.get("last-modified"),
                    **details,
                })
        finally:
            browser.close()
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    try:
        report = capture()
    except Exception as exc:
        # Keep diagnostics without persisting URLs containing query credentials.
        report = {"schema_version": 1, "source_url": SITE, "canonical_approval": False,
                  "errors": [type(exc).__name__], "candidates": []}
    (args.output / "receipt.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    candidates = report["candidates"]
    print(f"Captured {len(candidates)} candidate identities; no source observations retained.")
    return 0 if candidates else 1


if __name__ == "__main__":
    raise SystemExit(main())
