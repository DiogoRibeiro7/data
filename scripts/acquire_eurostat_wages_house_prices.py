"""Download the Eurostat tables that set wages against the prices of basic needs in the EU: annual net earnings of a
single worker without children at 50%, 67% and 100% of the average wage (tax-benefit model, 2000 onward), statutory
monthly minimum wages (half-yearly, 1999 onward) and the annual house price index. Writes the exact responses and a
manifest. Never promotes anything automatically."""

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

MEMBERS = [
    "BE", "BG", "CZ", "DK", "DE", "EE", "IE", "EL", "ES", "FR", "HR", "IT", "CY", "LV", "LT",
    "LU", "HU", "MT", "NL", "AT", "PL", "PT", "RO", "SI", "SK", "FI", "SE",
]  # fmt: skip
GEO = ["EU27_2020", *MEMBERS]

Query = list[tuple[str, str]]


def _many(key: str, values: list[str]) -> Query:
    return [(key, v) for v in values]


# file name -> (dataset, query parameters other than format and lang)
QUERIES: dict[str, tuple[str, Query]] = {
    "earn_nt_net.json": (
        "earn_nt_net",
        [("estruct", "NET"), *_many("ecase", ["P1_NCH_AW50", "P1_NCH_AW67", "P1_NCH_AW100"]), *_many("geo", GEO)],
    ),
    "earn_mw_cur.json": ("earn_mw_cur", _many("geo", GEO)),
    "prc_hpi_a.json": ("prc_hpi_a", [("purchase", "TOTAL"), ("unit", "I15_A_AVG"), *_many("geo", GEO)]),
}


def request_url(dataset: str, params: Query) -> str:
    return BASE + dataset + "?" + urlencode([("format", "JSON"), ("lang", "EN"), *params])


def validate_payload(payload: dict[str, Any]) -> None:
    """Reject error messages, empty responses and responses that lost Portugal."""
    if payload.get("class") != "dataset" or not payload.get("value"):
        raise ValueError("Eurostat returned an empty or non-dataset response")
    if "PT" not in payload["dimension"]["geo"]["category"]["index"]:
        raise ValueError("Portugal missing from the response")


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
