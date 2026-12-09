"""Download the ECB structural financial indicators that measure banking concentration (share of the five
largest credit institutions in total assets and the Herfindahl index of total assets) for the 27 member states,
for a study of market concentration and the owners of their own work. Writes the exact response and a manifest.
Never promotes anything automatically."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE = "https://data-api.ecb.europa.eu/service/data/SSI/"
TERMS_URL = "https://www.ecb.europa.eu/stats/ecb_statistics/governance_and_quality_framework/html/usage_policy.en.html"

# The 27 member states in ECB area codes (Greece is GR at the ECB).
MEMBERS = [
    "BE", "BG", "CZ", "DK", "DE", "EE", "IE", "GR", "ES", "FR", "HR", "IT", "CY", "LV", "LT",
    "LU", "HU", "MT", "NL", "AT", "PL", "PT", "RO", "SI", "SK", "FI", "SE",
]  # fmt: skip

# Annual, credit institutions (122C), CR5 (S10) and Herfindahl index of total assets (H10), both counting
# areas the ECB publishes for them (U6 to 2020, A1 from 2021 onward in the current release).
KEY = "A." + "+".join(MEMBERS) + ".122C.S10+H10.X.A1+U6.Z0Z.Z"


def request_url() -> str:
    return BASE + KEY + "?" + urlencode([("format", "csvdata"), ("startPeriod", "2008")])


def validate_payload(raw: bytes) -> int:
    """Reject empty responses and responses that lost a member state; return the number of rows."""
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))
    if not rows:
        raise ValueError("the ECB returned no rows")
    areas = {row["REF_AREA"] for row in rows}
    missing = [code for code in MEMBERS if code not in areas]
    if missing:
        raise ValueError(f"member states missing from the response: {missing}")
    return len(rows)


def acquire(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=False)
    url = request_url()
    with urlopen(Request(url, headers={"User-Agent": "research-data-registry/1.0"}), timeout=300) as response:
        raw = response.read()
    n = validate_payload(raw)
    (output / "ssi_concentration.csv").write_bytes(raw)
    files: list[dict[str, Any]] = [
        {
            "path": "ssi_concentration.csv",
            "dataset": "SSI",
            "url": url,
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "retrieved_utc": datetime.now(timezone.utc).isoformat(),
            "rows": n,
        }
    ]
    manifest = {"source": "European Central Bank", "reuse_policy": TERMS_URL, "files": files}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", required=True, type=Path)
    acquire(p.parse_args().output)


if __name__ == "__main__":
    main()
