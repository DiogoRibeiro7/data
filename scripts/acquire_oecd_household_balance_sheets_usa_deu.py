"""Download the OECD financial dashboard for the United States and Germany, every measure, as an auditable candidate.

The file is the exact SDMX-CSV response of one query. It adds what the earlier dashboard snapshot
(``oecd-household-distribution-sector-debt-2026-12-01``) left out: the composition of household financial assets
(currency and deposits, debt securities, listed and unlisted equity, investment fund shares, pension and life
insurance entitlements) as a share of the total, and household financial assets relative to disposable income.
Never promote it automatically.

    python scripts/acquire_oecd_household_balance_sheets_usa_deu.py --output /tmp/oecd-usa-deu
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen

BASE = "https://sdmx.oecd.org/public/rest/data/"
FLOW = "OECD.SDD.NAD,DSD_FIN_DASH@DF_FIN_DASH,"
# Frequency, reference area, measure, unit: every measure and unit for the two areas.
KEY = "A.USA+DEU.."
FILENAME = "financial_dashboard_usa_deu.csv"
LICENSE_URL = "https://www.oecd.org/en/about/terms-conditions.html"
# Measures the first consumer reads; the response must contain them for both areas.
REQUIRED_MEASURES = {
    "LES1M_F2AS",
    "LES1M_F51AS",
    "LES1M_F52AS",
    "LES1M_F6MAS",
    "LES1M_F62AS",
    "LES1M_FAS",
    "LES1M_B90",
    "LES1M_FD4",
}


def request_url() -> str:
    return f"{BASE}{FLOW}/{KEY}?format=csvfilewithlabels"


def validate_rows(rows: list[dict[str, str]]) -> None:
    """Reject an empty response, a response without both areas, or one without the household measures."""
    if not rows:
        raise ValueError("empty response")
    for area in ("USA", "DEU"):
        measures = {r["MEASURE"] for r in rows if r["REF_AREA"] == area}
        missing = REQUIRED_MEASURES - measures
        if missing:
            raise ValueError(f"{area}: measures missing: {sorted(missing)}")


def acquire(output: Path) -> dict[str, Any]:
    output.mkdir(parents=True, exist_ok=False)
    url = request_url()
    with urlopen(Request(url, headers={"User-Agent": "research-data-registry/1.0 (dfr@esmad.ipp.pt)"}), timeout=600) as response:
        raw = response.read()
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    validate_rows(rows)
    (output / FILENAME).write_bytes(raw)
    years = sorted({r["TIME_PERIOD"] for r in rows})
    entry = {
        "path": FILENAME,
        "dataflow": FLOW.rstrip(","),
        "url": url,
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "rows": len(rows),
        "areas": sorted({r["REF_AREA"] for r in rows}),
        "measures": len({(r["MEASURE"], r["UNIT_MEASURE"]) for r in rows}),
        "first_period": years[0],
        "last_period": years[-1],
        "retrieved_utc": datetime.now(UTC).isoformat(),
    }
    manifest = {"status": "candidate-not-canonical", "source": "OECD", "reuse_policy": LICENSE_URL, "files": [entry]}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", required=True, type=Path)
    print(json.dumps(acquire(p.parse_args().output), indent=2))


if __name__ == "__main__":
    main()
