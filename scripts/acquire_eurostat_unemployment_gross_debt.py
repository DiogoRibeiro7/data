"""Download the annual Labour Force Survey unemployment rate (lfsa_urgan) and general government gross debt
(gov_10dd_edpt1) for the 27 member states, 1995 onward, for a study of lagged correlation matrices between fiscal policy and macroeconomic
outcomes. Writes the exact responses and a manifest. Never promotes anything automatically."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
LICENSE_URL = "https://ec.europa.eu/eurostat/help/copyright-notice"

# The 27 member states. Former members and candidate countries are left out.
MEMBERS = [
    "BE", "BG", "CZ", "DK", "DE", "EE", "IE", "EL", "ES", "FR", "HR", "IT", "CY", "LV", "LT",
    "LU", "HU", "MT", "NL", "AT", "PL", "PT", "RO", "SI", "SK", "FI", "SE",
]  # fmt: skip

Query = list[tuple[str, str]]


def _many(key: str, values: list[str]) -> Query:
    return [(key, v) for v in values]


# file name -> (dataset, query parameters other than format and lang)
QUERIES: dict[str, tuple[str, Query]] = {
    # une_rt_a starts in 2009 for most member states; the LFS table goes back to 1995.
    "lfsa_urgan.json": (
        "lfsa_urgan",
        [
            ("unit", "PC"),
            ("sex", "T"),
            ("age", "Y15-74"),
            ("citizen", "TOTAL"),
            *_many("geo", MEMBERS),
            ("sinceTimePeriod", "1995"),
        ],
    ),
    "gov_10dd_edpt1.json": (
        "gov_10dd_edpt1",
        [
            ("unit", "PC_GDP"),
            ("sector", "S13"),
            ("na_item", "GD"),
            *_many("geo", MEMBERS),
            ("sinceTimePeriod", "1995"),
        ],
    ),
}


def request_url(dataset: str, params: Query) -> str:
    return BASE + dataset + "?" + urlencode([("format", "JSON"), ("lang", "EN"), *params])


def validate_payload(payload: dict[str, Any]) -> None:
    """Reject error messages, empty responses and responses that lost a member state."""
    if payload.get("class") != "dataset" or not payload.get("value"):
        raise ValueError("Eurostat returned an empty or non-dataset response")
    geo = payload["dimension"]["geo"]["category"]["index"]
    missing = [code for code in MEMBERS if code not in geo]
    if missing:
        raise ValueError(f"member states missing from the response: {missing}")


def acquire(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=False)
    files: list[dict[str, Any]] = []
    for filename, (dataset, params) in QUERIES.items():
        url = request_url(dataset, params)
        with urlopen(Request(url, headers={"User-Agent": "research-data-registry/1.0"}), timeout=300) as response:
            raw = response.read()
        payload = json.loads(raw)
        validate_payload(payload)
        (output / filename).write_bytes(raw)
        values = payload["value"].values() if isinstance(payload["value"], dict) else payload["value"]
        files.append(
            {
                "path": filename,
                "dataset": dataset,
                "url": url,
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
                "source_updated": payload.get("updated"),
                "retrieved_utc": datetime.now(timezone.utc).isoformat(),
                "non_null_observations": sum(v is not None for v in values),
            }
        )
    manifest = {"source": "Eurostat", "reuse_policy": LICENSE_URL, "files": files}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", required=True, type=Path)
    acquire(p.parse_args().output)


if __name__ == "__main__":
    main()
