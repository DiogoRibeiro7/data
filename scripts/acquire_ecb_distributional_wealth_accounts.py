"""Download the ECB Distributional Wealth Accounts (DWA) for household net wealth, its main assets and liabilities by
wealth group (bottom 50%, deciles 6 to 10, top 10% and top 5% shares, Gini), the euro area and every reporting
country, quarterly from 2009, as an auditable candidate. The file is the exact SDMX-CSV response (observations only).
Never promote it automatically."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen

BASE = "https://data-api.ecb.europa.eu/service/data/DWA/"
ENTRIES = ["A", "L", "N", "_Z"]
INSTRUMENTS = "F2M F3 F5 F52 F62 F_NNA NUB NUN F4B F4X NWA".split()
GROUPS = "B50 D6 D7 D8 D9 D10 T10 T5 _Z".split()
UNITS = ["EUR", "PT", "GI"]
REQUIRED_AREAS = {"I9", "I10", "DE", "FR", "IT", "ES"}
LICENSE_URL = "https://www.ecb.europa.eu/stats/ecb_statistics/governance_and_quality_framework/html/usage_policy.en.html"


def request_url() -> str:
    key = ".".join(["Q", "", "S14", "+".join(ENTRIES), "LE+_Z", "+".join(INSTRUMENTS), "+".join(GROUPS), "+".join(UNITS), "S", "N"])
    return f"{BASE}{key}?format=csvdata&detail=dataonly"


def validate_rows(rows: list[dict[str, str]]) -> None:
    """Reject empty responses and responses without the euro area aggregates, the large countries or an instrument."""
    if not rows:
        raise ValueError("empty response")
    areas = {r["REF_AREA"] for r in rows}
    if not REQUIRED_AREAS <= areas:
        raise ValueError(f"areas missing: {sorted(REQUIRED_AREAS - areas)}")
    if not set(INSTRUMENTS) <= {r["INSTR_ASSET"] for r in rows}:
        raise ValueError("instruments missing")
    if min(r["TIME_PERIOD"] for r in rows) > "2009-Q1":
        raise ValueError("series start later than 2009-Q1")


def acquire(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=False)
    url = request_url()
    with urlopen(Request(url, headers={"User-Agent": "research-data-registry/1.0"}), timeout=900) as response:
        raw = response.read()
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    validate_rows(rows)
    (output / "dwa.csv").write_bytes(raw)
    files: list[dict[str, Any]] = [{
        "path": "dwa.csv", "dataflow": "ECB:DWA", "url": url, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
        "rows": len(rows), "areas": sorted({r["REF_AREA"] for r in rows}),
        "first_period": min(r["TIME_PERIOD"] for r in rows), "last_period": max(r["TIME_PERIOD"] for r in rows),
        "retrieved_utc": datetime.now(timezone.utc).isoformat()}]
    manifest = {"status": "candidate-not-canonical", "source": "European Central Bank", "reuse_policy": LICENSE_URL,
                "files": files}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", required=True, type=Path)
    acquire(p.parse_args().output)


if __name__ == "__main__":
    main()
