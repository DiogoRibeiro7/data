"""Download Eurostat's general government expenditure by spending line for the 27 member states, as an auditable
candidate: quarterly expenditure by ESA transaction (gov_10q_ggnfa, not seasonally adjusted, million euro), quarterly
GDP, consumption, investment and trade in volumes and current prices (namq_10_gdp, seasonally and calendar adjusted),
and annual social protection expenditure by function and transaction (gov_10a_exp, COFOG 10), which splits social
benefits in cash into old age, survivors, unemployment and the rest. Never promote it automatically."""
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
COUNTRIES = "AT BE BG HR CY CZ DK EE FI FR DE EL HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE".split()
# Every expenditure transaction that makes up total expenditure (TE), plus total revenue and market output.
GOV_ITEMS = ("TE TR D1PAY D62PAY D632PAY P2 D3PAY P51G D41PAY D4PAY D5PAY D7PAY D8 D9PAY D29PAY NP P52_P53 "
             "P11_P12_P131").split()
GOV_REQUIRED = {"TE", "TR", "D1PAY", "D62PAY", "D632PAY", "P2", "D3PAY", "P51G"}
GDP_ITEMS = "B1GQ P31_S14_S15 P31_S14 P3_S13 P51G P6 P7".split()
GDP_REQUIRED = {"B1GQ", "P31_S14_S15"}
GDP_UNITS = ["CLV20_MEUR", "CP_MEUR"]
# Social protection (COFOG 10) and its seven functions: sickness and disability, old age, survivors, family and
# children, unemployment, housing, social exclusion n.e.c.
COFOG = ["GF10", "GF1001", "GF1002", "GF1003", "GF1004", "GF1005", "GF1006", "GF1007"]
COFOG_ITEMS = ["D62", "D632", "D1", "P2", "TE"]
COFOG_REQUIRED = {"D62"}
QUERIES: dict[str, tuple[str, dict[str, str | list[str]], set[str]]] = {
    "gov_10q_ggnfa.json": ("gov_10q_ggnfa", {"freq": "Q", "unit": "MIO_EUR", "s_adj": "NSA", "sector": "S13", "na_item": GOV_ITEMS},
                           GOV_REQUIRED),
    "namq_10_gdp.json": ("namq_10_gdp", {"freq": "Q", "unit": GDP_UNITS, "s_adj": "SCA", "na_item": GDP_ITEMS}, GDP_REQUIRED),
    "gov_10a_exp.json": ("gov_10a_exp", {"freq": "A", "unit": "MIO_EUR", "sector": "S13", "cofog99": COFOG, "na_item": COFOG_ITEMS},
                         COFOG_REQUIRED),
}  # fmt: skip
PERIODS = {"Q": ("1995-Q1", "2026-Q4"), "A": ("1995", "2025")}


def request_url(dataset: str, filters: dict[str, str | list[str]]) -> str:
    since, until = PERIODS[str(filters["freq"])]
    params = {"lang": "EN", "geo": COUNTRIES, "sinceTimePeriod": since, "untilTimePeriod": until, **filters}
    return BASE + dataset + "?" + urlencode(params, doseq=True)


def validate_payload(payload: dict[str, Any], required: set[str]) -> None:
    """Reject error messages, empty responses, a missing member state and a missing required transaction."""
    if payload.get("class") != "dataset" or not payload.get("value"):
        raise ValueError("Eurostat returned an empty or non-dataset response")
    dims = payload["dimension"]
    if set(dims["geo"]["category"]["index"]) != set(COUNTRIES):
        raise ValueError("unexpected geo dimension")
    missing = required - set(dims["na_item"]["category"]["index"])
    if missing:
        raise ValueError(f"transactions missing: {sorted(missing)}")
    times = dims["time"]["category"]["index"]
    if "2009-Q1" not in times and "2009" not in times:
        raise ValueError("2009 missing")
    if "cofog99" in dims and "GF1002" not in dims["cofog99"]["category"]["index"]:
        raise ValueError("old-age function missing")


def acquire(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=False)
    files: list[dict[str, Any]] = []
    for filename, (dataset, filters, required) in QUERIES.items():
        url = request_url(dataset, filters)
        with urlopen(Request(url, headers={"User-Agent": "research-data-registry/1.0"}), timeout=300) as response:
            raw = response.read()
        payload = json.loads(raw)
        validate_payload(payload, required)
        (output / filename).write_bytes(raw)
        wanted = filters["na_item"] if isinstance(filters["na_item"], list) else [filters["na_item"]]
        present = set(payload["dimension"]["na_item"]["category"]["index"])
        values = payload["value"].values() if isinstance(payload["value"], dict) else payload["value"]
        files.append({"path": filename, "dataset": dataset, "doi": f"10.2908/{dataset.upper()}", "url": url, "bytes": len(raw),
                      "sha256": hashlib.sha256(raw).hexdigest(), "source_updated": payload.get("updated"),
                      "retrieved_utc": datetime.now(timezone.utc).isoformat(), "items_missing": sorted(set(wanted) - present),
                      "non_null_observations": sum(v is not None for v in values)})  # fmt: skip
    manifest = {"status": "candidate-not-canonical", "source": "Eurostat", "reuse_policy": LICENSE_URL, "files": files}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", required=True, type=Path)
    acquire(p.parse_args().output)


if __name__ == "__main__":
    main()
