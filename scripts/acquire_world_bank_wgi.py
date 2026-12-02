"""Download five series of the World Bank's Worldwide Governance Indicators (source 3) for every country and year:
government effectiveness (estimate and standard error), regulatory quality, rule of law and control of corruption.
One API response per series, kept as returned. Auditable candidate, never promoted automatically."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE = "https://api.worldbank.org/v2/country/all/indicator/"
LICENSE_URL = "https://datacatalog.worldbank.org/search/dataset/0038026/worldwide-governance-indicators"
SERIES = ("GOV_WGI_GE.EST", "GOV_WGI_GE.SE", "GOV_WGI_RQ.EST", "GOV_WGI_RL.EST", "GOV_WGI_CC.EST")
PER_PAGE = 20000
REQUIRED = {"PRT", "ITA", "ESP", "GRC", "HRV"}


def request_url(series: str) -> str:
    return BASE + series + "?" + urlencode([("source", "3"), ("format", "json"), ("per_page", str(PER_PAGE))])


def validate_payload(payload: Any, series: str) -> int:
    """Reject error envelopes, a second page (which would mean truncation), other series and missing countries."""
    if not isinstance(payload, list) or len(payload) != 2 or not isinstance(payload[1], list):
        raise ValueError("unexpected World Bank response envelope")
    header, rows = payload
    if int(header["pages"]) != 1 or int(header["total"]) != len(rows):
        raise ValueError("response is paginated or truncated")
    if any(r["indicator"]["id"] != series for r in rows):
        raise ValueError("unexpected series in response")
    present = {r["countryiso3code"] for r in rows if r["value"] is not None}
    if not REQUIRED <= present:
        raise ValueError(f"countries missing: {sorted(REQUIRED - present)}")
    return len(rows)


def acquire(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=False)
    files: list[dict[str, Any]] = []
    for series in SERIES:
        url = request_url(series)
        with urlopen(Request(url, headers={"User-Agent": "research-data-registry/1.0"}), timeout=300) as response:
            raw = response.read()
        payload = json.loads(raw)
        n = validate_payload(payload, series)
        name = series.replace("GOV_WGI_", "wgi_").replace(".", "_").lower() + ".json"
        (output / name).write_bytes(raw)
        files.append({"path": name, "series": series, "url": url, "bytes": len(raw), "rows": n, "sha256": hashlib.sha256(raw).hexdigest(),
                      "source_last_updated": payload[0].get("lastupdated"), "retrieved_utc": datetime.now(timezone.utc).isoformat()})  # fmt: skip
    manifest = {"status": "candidate-not-canonical", "source": "World Bank, Worldwide Governance Indicators", "reuse_policy": LICENSE_URL,
                "files": files}  # fmt: skip
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", required=True, type=Path)
    acquire(p.parse_args().output)


if __name__ == "__main__":
    main()
