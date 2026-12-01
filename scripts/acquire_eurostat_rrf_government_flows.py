"""Download Eurostat's tables on the Recovery and Resilience Facility as recorded in government accounts: funds
received (gov_rrf_fa) and the expenditure they financed (gov_rrf_use), every member state, as an auditable candidate.
Never promote it automatically."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen

BASE = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
LICENSE_URL = "https://ec.europa.eu/eurostat/help/copyright-notice"
TABLES = ("gov_rrf_fa", "gov_rrf_use")
REQUIRED_GEO = {"IT", "ES", "PT", "EL", "HR", "EU27_2020"}


def request_url(table: str) -> str:
    return f"{BASE}{table}?lang=EN"


def validate_payload(payload: dict[str, Any]) -> None:
    """Reject error messages and responses without the southern recipients, the EU total or the unit of allocation."""
    if payload.get("class") != "dataset" or not payload.get("value"):
        raise ValueError("Eurostat returned an empty or non-dataset response")
    dims = payload["dimension"]
    missing = REQUIRED_GEO - set(dims["geo"]["category"]["index"])
    if missing:
        raise ValueError(f"countries missing: {sorted(missing)}")
    if "PC_ALLOC" not in dims["unit"]["category"]["index"]:
        raise ValueError("percentage of allocation missing")
    if "2021" not in dims["time"]["category"]["index"]:
        raise ValueError("year 2021 missing")


def acquire(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=False)
    files: list[dict[str, Any]] = []
    for table in TABLES:
        url = request_url(table)
        with urlopen(Request(url, headers={"User-Agent": "research-data-registry/1.0"}), timeout=300) as response:
            raw = response.read()
        payload = json.loads(raw)
        validate_payload(payload)
        (output / f"{table}.json").write_bytes(raw)
        values = payload["value"].values() if isinstance(payload["value"], dict) else payload["value"]
        files.append({"path": f"{table}.json", "dataset": table, "url": url, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
                      "source_updated": payload.get("updated"), "retrieved_utc": datetime.now(timezone.utc).isoformat(),
                      "non_null_observations": sum(v is not None for v in values)})  # fmt: skip
    manifest = {"status": "candidate-not-canonical", "source": "Eurostat", "reuse_policy": LICENSE_URL, "files": files}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", required=True, type=Path)
    acquire(p.parse_args().output)


if __name__ == "__main__":
    main()
