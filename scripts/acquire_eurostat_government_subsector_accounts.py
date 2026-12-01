"""Download Eurostat government accounts by subsector (central, state, local government and social security funds),
EU27, 1995-2025 annual and 1999-2026 quarterly, with GDP and compensation of employees for the whole economy, as an
auditable candidate. Never promote it automatically."""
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
COUNTRIES = "AT BE BG HR CY CZ DK EE FI FR DE EL HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE".split()
SECTORS = "S13 S1311 S1312 S1313 S1314".split()
# Balance, totals, the social-security items and every flow between subsectors that gov_10a_main reports.
ITEMS = ("B9 TR TE D61REC D611REC D613REC D62PAY D62PAY_GF1002 D632PAY D73REC D73PAY D7REC D7PAY D7PAY_S1314 "
         "D9PAY_S1314 D4PAY_S1314 D4REC D41REC D41PAY D9REC D9PAY D2REC D5REC D1PAY P2").split()
LICENSE_URL = "https://ec.europa.eu/eurostat/help/copyright-notice"
QUERIES: dict[str, tuple[str, dict[str, str | list[str]], str, str]] = {
    "annual_mio_eur.json": ("gov_10a_main", {"freq": "A", "unit": "MIO_EUR", "sector": SECTORS, "na_item": ITEMS}, "1995", "2025"),
    "annual_pc_gdp.json": ("gov_10a_main", {"freq": "A", "unit": "PC_GDP", "sector": SECTORS, "na_item": ["B9", "TR", "TE", "D61REC", "D62PAY", "D73REC"]}, "1995", "2025"),
    "quarterly_b9_mio_eur.json": ("gov_10q_ggnfa", {"freq": "Q", "unit": "MIO_EUR", "s_adj": "NSA", "sector": SECTORS, "na_item": "B9"}, "1999-Q1", "2026-Q4"),
    "economy_d1_gdp.json": ("nama_10_gdp", {"freq": "A", "unit": "CP_MEUR", "na_item": ["B1GQ", "D1"]}, "1995", "2025"),
}


def request_url(dataset: str, filters: dict[str, str | list[str]], since: str, until: str) -> str:
    params = {"lang": "EN", "geo": COUNTRIES, "sinceTimePeriod": since, "untilTimePeriod": until, **filters}
    return BASE + dataset + "?" + urlencode(params, doseq=True)


def validate_payload(payload: dict[str, Any], filters: dict[str, str | list[str]]) -> None:
    """Reject error messages, empty responses and missing geographies or sectors; items absent everywhere are allowed
    only if Eurostat dropped them from the dimension, which is reported in the manifest."""
    if payload.get("class") != "dataset" or not payload.get("value"):
        raise ValueError("Eurostat returned an empty or non-dataset response")
    dims = payload["dimension"]
    if set(dims["geo"]["category"]["index"]) != set(COUNTRIES):
        raise ValueError("unexpected geo dimension")
    if "sector" in filters and set(dims["sector"]["category"]["index"]) != set(SECTORS):
        raise ValueError("unexpected sector dimension")


def acquire(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=False)
    files: list[dict[str, Any]] = []
    for filename, (dataset, filters, since, until) in QUERIES.items():
        url = request_url(dataset, filters, since, until)
        with urlopen(Request(url, headers={"User-Agent": "research-data-registry/1.0"}), timeout=300) as response:
            raw = response.read()
        payload = json.loads(raw)
        validate_payload(payload, filters)
        (output / filename).write_bytes(raw)
        wanted = filters["na_item"] if isinstance(filters["na_item"], list) else [filters["na_item"]]
        present = set(payload["dimension"]["na_item"]["category"]["index"])
        values = payload["value"].values() if isinstance(payload["value"], dict) else payload["value"]
        files.append({"path": filename, "dataset": dataset, "doi": f"10.2908/{dataset.upper()}", "url": url, "bytes": len(raw),
                      "sha256": hashlib.sha256(raw).hexdigest(), "source_updated": payload.get("updated"),
                      "retrieved_utc": datetime.now(timezone.utc).isoformat(),
                      "items_missing": sorted(set(wanted) - present),
                      "non_null_observations": sum(v is not None for v in values)})
    manifest = {"status": "candidate-not-canonical", "source": "Eurostat", "reuse_policy": LICENSE_URL, "files": files}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", required=True, type=Path)
    acquire(p.parse_args().output)


if __name__ == "__main__":
    main()
