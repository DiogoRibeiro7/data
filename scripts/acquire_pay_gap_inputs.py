"""Acquire the OECD and World Bank inputs of the productivity-pay gap decomposition.

Two canonical snapshots, each kept byte for byte with an acquisition manifest:

* ``oecd-minimum-to-mean-median-wages-2026-12-07``: the OECD earnings dataflow
  ``DSD_EARNINGS@MIN2AVE`` (statutory minimum wage as a percentage of the mean and of the median
  earnings of full-time employees), every country and year from 1960, as one labelled SDMX-CSV
  response. The ratio of the two percentages is the median-to-mean earnings ratio of full-time
  employees in the countries that have a statutory minimum wage.
* ``world-bank-wdi-deflators-cpi-productivity-2026-12-07``: five WDI (source 2) indicators for every
  economy, 1990 to 2025, one complete API page each: the GDP deflator, household final consumption
  in current and constant local currency (their ratio is the consumption deflator), the consumer
  price index and GDP per person employed.

No cloud writes and no upstream refresh of existing datasets. Run from the repository root:

    python scripts/acquire_pay_gap_inputs.py
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
OECD_ID = "oecd-minimum-to-mean-median-wages-2026-12-07"
WDI_ID = "world-bank-wdi-deflators-cpi-productivity-2026-12-07"
OECD_URL = (
    "https://sdmx.oecd.org/public/rest/data/OECD.ELS.SAE,DSD_EARNINGS@MIN2AVE,1.0/all"
    "?startPeriod=1960&format=csvfilewithlabels&dimensionAtObservation=AllDimensions"
)
WDI_BASE = "https://api.worldbank.org/v2/country/all/indicator/{code}?format=json&source=2&date=1990:2025&per_page=20000"
WDI_CODES = ("NY.GDP.DEFL.ZS", "NE.CON.PRVT.CN", "NE.CON.PRVT.KN", "FP.CPI.TOTL", "SL.GDP.PCAP.EM.KD")
MAX_BYTES = 32 * 1024 * 1024
AGENT = "research-data-registry/1.0 (dfr@esmad.ipp.pt)"


def fetch(url: str) -> tuple[bytes, dict[str, Any]]:
    """Read one official response with bounded retries and keep its HTTP provenance."""
    for attempt in range(3):
        try:
            request = Request(url, headers={"User-Agent": AGENT, "Accept-Encoding": "identity"})
            with urlopen(request, timeout=300) as response:
                raw = response.read(MAX_BYTES + 1)
                if not raw or len(raw) > MAX_BYTES:
                    raise ValueError(f"Unexpected response size: {url}")
                if response.headers.get("Content-Encoding", "identity") != "identity":
                    raise ValueError("Unexpected content encoding")
                return raw, {
                    "url": url,
                    "retrieved_utc": datetime.now(UTC).isoformat(),
                    "http_last_modified": response.headers.get("Last-Modified"),
                    "content_type": response.headers.get("Content-Type"),
                }
        except HTTPError as exc:
            if exc.code != 429 and not 500 <= exc.code < 600 or attempt == 2:
                raise
        except (URLError, TimeoutError, ConnectionError):
            if attempt == 2:
                raise
        time.sleep(2**attempt)
    raise RuntimeError("Unreachable retry state")


def check_oecd(raw: bytes) -> dict[str, Any]:
    """Validate the MIN2AVE response: one dataflow, one measure, mean and median, unique keys."""
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    keys: set[tuple[str, str, int]] = set()
    countries: set[str] = set()
    years: list[int] = []
    zeros: list[str] = []
    for row in reader:
        if "DSD_EARNINGS@MIN2AVE(1.0)" not in row["STRUCTURE_ID"]:
            raise ValueError(f"Unexpected dataflow: {row['STRUCTURE_ID']}")
        if row["MEASURE"] != "MR_WG_FT" or row["UNIT_MEASURE"] != "PT_WG_A_SAL_FT":
            raise ValueError(f"Unexpected measure: {row['MEASURE']}/{row['UNIT_MEASURE']}")
        if row["AGGREGATION_OPERATION"] not in ("MEAN", "MEDIAN"):
            raise ValueError(f"Unexpected aggregation: {row['AGGREGATION_OPERATION']}")
        key = (row["REF_AREA"], row["AGGREGATION_OPERATION"], int(row["TIME_PERIOD"]))
        if key in keys:
            raise ValueError(f"Duplicate key: {key}")
        keys.add(key)
        value = float(row["OBS_VALUE"])
        if not 0 <= value < 150:
            raise ValueError(f"Implausible ratio: {key} {value}")
        if value == 0:
            # Kept as published; a zero percentage is not a ratio, so consumers must read it as missing.
            zeros.append(f"{key[0]}/{key[1]}/{key[2]}")
        countries.add(row["REF_AREA"])
        years.append(key[2])
    if "USA" not in countries or len(keys) < 2000:
        raise ValueError("Coverage smaller than expected")
    return {
        "observations": len(keys),
        "countries": len(countries),
        "first_year": min(years),
        "last_year": max(years),
        "zero_values": zeros,
    }


def check_wdi(raw: bytes, code: str) -> dict[str, Any]:
    """Validate one complete WDI page for one indicator."""
    payload = json.loads(raw)
    if not isinstance(payload, list) or len(payload) != 2:
        raise ValueError(f"Unexpected WDI response: {code}")
    header, rows = payload
    if int(header["page"]) != 1 or int(header["pages"]) != 1 or int(header["total"]) != len(rows):
        raise ValueError(f"WDI pagination mismatch: {code}")
    if str(header.get("sourceid")) != "2":
        raise ValueError(f"WDI source mismatch: {code}")
    stamp = header["lastupdated"]
    datetime.strptime(stamp, "%Y-%m-%d")
    seen: set[tuple[str, str]] = set()
    observed = 0
    for row in rows:
        if row["indicator"]["id"] != code:
            raise ValueError(f"Mixed indicator: {code}")
        key = (row["country"]["id"], row["date"])
        if key in seen:
            raise ValueError(f"Duplicate WDI key: {code}/{key}")
        seen.add(key)
        observed += row["value"] is not None
    if ("CN", "2019") not in seen or ("US", "2019") not in seen:
        raise ValueError(f"No China or US rows: {code}")
    return {"lastupdated": stamp, "records": len(rows), "observed": observed}


def write(dataset: str, name: str, raw: bytes, provenance: dict[str, Any], checks: dict[str, Any]) -> dict[str, Any]:
    folder = ROOT / "datasets" / dataset / "raw"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_bytes(raw)
    return {"path": f"raw/{name}", "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), **provenance, "checks": checks}


def manifest(dataset: str, entries: list[dict[str, Any]]) -> None:
    path = ROOT / "datasets" / dataset / "raw" / "manifest.json"
    body = {"dataset": dataset, "script": "scripts/acquire_pay_gap_inputs.py", "files": entries}
    path.write_text(json.dumps(body, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{dataset}: manifest sha256 {hashlib.sha256(path.read_bytes()).hexdigest()}")


def main() -> int:
    argparse.ArgumentParser(description=__doc__).parse_args()
    raw, prov = fetch(OECD_URL)
    checks = check_oecd(raw)
    manifest(OECD_ID, [write(OECD_ID, "min2ave.csv", raw, prov, checks)])
    print(f"  min2ave.csv: {checks}")
    entries = []
    for code in WDI_CODES:
        raw, prov = fetch(WDI_BASE.format(code=code))
        checks = check_wdi(raw, code)
        entries.append(write(WDI_ID, f"{code}.json", raw, prov, checks))
        print(f"  {code}.json: {checks}")
    stamps = {e["checks"]["lastupdated"] for e in entries}
    if len(stamps) != 1:
        raise ValueError(f"WDI indicators from different releases: {stamps}")
    manifest(WDI_ID, entries)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
