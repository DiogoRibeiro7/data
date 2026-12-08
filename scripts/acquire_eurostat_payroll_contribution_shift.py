"""Download the Eurostat tables behind a study of who bore the 2018 Romanian and 2019 Lithuanian shifts of social
contributions from employers to employees: the quarterly labour cost index by component (total, wages and salaries,
other labour costs) for the business economy and NACE sections B to N, the annual labour cost levels with the share of
non-wage costs, and the half-yearly statutory minimum wages. Writes the exact responses and a manifest. Never promotes
anything automatically."""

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
# Business economy and its NACE Rev. 2 sections.
NACE = ["B-N", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N"]
LCI_COMPONENTS = ["D1_D4_MD5", "D11", "D12_D4_MD5"]

Query = list[tuple[str, str]]


def _many(key: str, values: list[str]) -> Query:
    return [(key, v) for v in values]


# file name -> (dataset, query parameters other than format and lang)
QUERIES: dict[str, tuple[str, Query]] = {
    "lc_lci_r2_q.json": (
        "lc_lci_r2_q",
        [
            ("unit", "I20"),
            ("s_adj", "SCA"),
            *_many("lcstruct", LCI_COMPONENTS),
            *_many("nace_r2", NACE),
            *_many("geo", MEMBERS),
            ("sinceTimePeriod", "2010-Q1"),
        ],
    ),
    "lc_lci_lev.json": (
        "lc_lci_lev",
        [
            *_many("unit", ["EUR", "NAC"]),
            *_many("lcstruct", [*LCI_COMPONENTS, "D2-D4_MD5_RAT"]),
            *_many("nace_r2", NACE),
            *_many("geo", MEMBERS),
        ],
    ),
    "earn_mw_cur.json": (
        "earn_mw_cur",
        [*_many("currency", ["NAC", "EUR"]), *_many("geo", MEMBERS), ("sinceTimePeriod", "2010-S1")],
    ),
}


def request_url(dataset: str, params: Query) -> str:
    return BASE + dataset + "?" + urlencode([("format", "JSON"), ("lang", "EN"), *params])


def validate_payload(payload: dict[str, Any]) -> None:
    """Reject error messages, empty responses and responses that lost either treated country."""
    if payload.get("class") != "dataset" or not payload.get("value"):
        raise ValueError("Eurostat returned an empty or non-dataset response")
    geo = payload["dimension"]["geo"]["category"]["index"]
    for code in ("RO", "LT"):
        if code not in geo:
            raise ValueError(f"{code} missing from the response")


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
