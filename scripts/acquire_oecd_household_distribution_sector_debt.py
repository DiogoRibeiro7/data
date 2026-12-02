"""Download OECD household distributional accounts, the financial dashboard (debt and net lending by sector) and the
wealth distribution database for the OECD euro area members and the United States, as an auditable candidate. Each
file is the exact SDMX-CSV response of one query. Never promote it automatically."""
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

BASE = "https://sdmx.oecd.org/public/rest/data/"
# OECD members in the euro area, and the United States as the reference.
AREAS = "AUT BEL DEU ESP EST FIN FRA GRC IRL ITA LTU LUX LVA NLD PRT SVK SVN USA".split()
DASH_MEASURES = "LES1M_FD4 LES11_FD4 LES13_FD4 FS1M_B9F FS11_B9F FS12_B9F FS13_B9F FS1_B9F LES1M_B90 LES1M_BF90".split()
EGDNA_TRANSACTIONS = "B6G B8G B2A3G D1 D4 D41 D42 D44 D45 D5 D61 D62 P41".split()
LICENSE_URL = "https://www.oecd.org/en/about/terms-conditions.html"
QUERIES: dict[str, tuple[str, str]] = {
    "financial_dashboard.csv": (
        "OECD.SDD.NAD,DSD_FIN_DASH@DF_FIN_DASH,",
        "A." + "+".join(AREAS) + "." + "+".join(DASH_MEASURES) + ".PT_B1GQ+PT_B6G_S1M",
    ),
    "income_by_quintile.csv": (
        "OECD.SDD.NAD,DSD_EGDNA_INC_INC@DF_INC_INC,",
        "A." + "+".join(AREAS) + ".." + "+".join(EGDNA_TRANSACTIONS) + "...XDC.QG1+QG2+QG3+QG4+QG5+_T._Z._Z._Z._Z._Z._Z",
    ),
    "wealth_distribution.csv": ("OECD.WISE.INE,DSD_WEALTH@DF_WEALTH,", "all"),
}


def request_url(flow: str, key: str) -> str:
    return f"{BASE}{flow}/{key}?format=csvfilewithlabels"


def validate_rows(rows: list[dict[str, str]], name: str) -> None:
    """Reject empty responses and responses without the United States or without the expected codes."""
    if not rows:
        raise ValueError(f"{name}: empty response")
    areas = {r["REF_AREA"] for r in rows}
    if "USA" not in areas:
        raise ValueError(f"{name}: no United States rows")
    if name == "financial_dashboard.csv" and not set(DASH_MEASURES) <= {r["MEASURE"] for r in rows}:
        raise ValueError(f"{name}: measures missing")
    if name == "income_by_quintile.csv" and not {"B6G", "B8G", "D41"} <= {r["TRANSACTION"] for r in rows}:
        raise ValueError(f"{name}: transactions missing")


def acquire(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=False)
    files: list[dict[str, Any]] = []
    for filename, (flow, key) in QUERIES.items():
        url = request_url(flow, key)
        with urlopen(Request(url, headers={"User-Agent": "research-data-registry/1.0"}), timeout=600) as response:
            raw = response.read()
        rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
        validate_rows(rows, filename)
        (output / filename).write_bytes(raw)
        files.append({"path": filename, "dataflow": flow.rstrip(","), "url": url, "bytes": len(raw),
                      "sha256": hashlib.sha256(raw).hexdigest(), "rows": len(rows),
                      "areas": sorted({r["REF_AREA"] for r in rows}),
                      "retrieved_utc": datetime.now(timezone.utc).isoformat()})
    manifest = {"status": "candidate-not-canonical", "source": "OECD", "reuse_policy": LICENSE_URL, "files": files}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", required=True, type=Path)
    acquire(p.parse_args().output)


if __name__ == "__main__":
    main()
