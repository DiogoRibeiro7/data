"""Download long published series on housing, household debt, wealth shares and public assets.

Two snapshots can be acquired, one per call: ``us`` (FRED CSV files of US Government series and the Federal Reserve
Distributional Financial Accounts) and ``england`` (dwelling stock by tenure, England, historical series). Every file
is a national total or a published share: no file holds records of individual people, households or properties.
Files are kept byte for byte with a manifest. Never promotes anything automatically."""

from __future__ import annotations

import argparse
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError
from urllib.request import Request, urlopen

FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id="
USER_AGENT = "Mozilla/5.0 (compatible; research-data-registry/1.0)"

# Each series is published by a US Government agency and distributed by FRED. Quarterly GDP is not repeated here:
# the registry already holds it in us-federal-fiscal-macro-baseline-2026-12-12/raw/fred/GDP.csv.
FRED_SERIES = {
    "RHORUSQ156N": "Census Bureau, Housing Vacancy Survey: homeownership rate",
    "HHMSDODNS": "Federal Reserve Board, Financial Accounts: household home mortgages",
    "GDPA": "Bureau of Economic Analysis: gross domestic product, annual",
    "DRSFRMACBS": "Federal Reserve Board: delinquency rate on single-family residential mortgages",
    "K1GTOTL1ES000": "Bureau of Economic Analysis: current-cost net stock of government fixed assets",
    "K1PTOTL1ES000": "Bureau of Economic Analysis: current-cost net stock of private fixed assets",
    "FYPUGDA188S": "Office of Management and Budget: federal debt held by the public, percent of GDP",
}
DFA = "https://www.federalreserve.gov/releases/z1/dataviz/download/zips/dfa.zip"
ENGLAND = {
    "LiveTable104.ods": "https://assets.publishing.service.gov.uk/media/6a0dcbcc40a9c699fd826eec/LiveTable104.ods",
}


def sources(target: str) -> dict[str, str]:
    """Return the file name and URL of every file in one snapshot."""
    if target == "us":
        return {**{f"{series}.csv": FRED + series for series in FRED_SERIES}, "dfa.zip": DFA}
    if target == "england":
        return dict(ENGLAND)
    raise ValueError(f"unknown target {target!r}")


def validate(name: str, raw: bytes) -> None:
    """Reject an HTML error page or an empty series served in place of the file."""
    if name.endswith(".csv"):
        lines = raw.decode("utf-8").splitlines()
        if not lines or not lines[0].startswith("observation_date,") or len(lines) < 20:
            raise ValueError(f"{name} is not a FRED series")
    elif not raw.startswith(b"PK"):
        raise ValueError(f"{name} is not a zip container")


def get(url: str, attempts: int = 4) -> bytes:
    for attempt in range(1, attempts + 1):
        try:
            with urlopen(Request(url, headers={"User-Agent": USER_AGENT}), timeout=300) as response:
                return bytes(response.read())
        except HTTPError as error:
            if error.code not in (429, 503) or attempt == attempts:
                raise
            time.sleep(20 * attempt)
    raise AssertionError("unreachable")


def acquire(target: str, output: Path) -> None:
    raw_dir = output / "raw"
    raw_dir.mkdir(parents=True, exist_ok=False)
    files: list[dict[str, Any]] = []
    for name, url in sources(target).items():
        raw = get(url)
        validate(name, raw)
        (raw_dir / name).write_bytes(raw)
        files.append(
            {
                "path": f"raw/{name}",
                "url": url,
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
                "retrieved_utc": datetime.now(timezone.utc).isoformat(),
            }
        )
        time.sleep(1)
    (raw_dir / "manifest.json").write_bytes((json.dumps({"files": files}, indent=2, sort_keys=True) + "\n").encode())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=("us", "england"))
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    acquire(args.target, args.output)


if __name__ == "__main__":
    main()
