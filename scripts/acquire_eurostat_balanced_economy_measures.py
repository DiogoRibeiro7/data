"""Download the Eurostat inputs of the study balanced-economy/production-income-consumption as auditable candidates.

Five exact API responses (JSON-stat 2.0) for Portugal, Ireland and the EU27, and a manifest:

* ``nama_10_gdp``: GDP (B1GQ) and actual individual consumption (P41), current prices, million euro.
* ``nama_10_pe``: total population, national concept (POP_NC), thousands.
* ``prc_ppp_ind_1``: purchasing power parities and volume indices per head (EU27_2020 = 100) for GDP and actual
  individual consumption (A01), COICOP 2018 basis, the release that first carries 2025.
* ``nasa_10_nf_tr``: annual sector accounts for the total economy (S1) and households (S14_S15): balance of primary
  incomes (B5G), disposable income (B6G), compensation of employees (D1), property income (D4) and distributed
  income of corporations (D42), paid and received.
* ``ilc_di03``: mean and median equivalised net income, EU-SILC, in PPS and euro.

Eurostat serves only its current vintage, so a stored response is the only way to rerun an analysis on the
numbers it was written on. Never promote automatically.

    python scripts/acquire_eurostat_balanced_economy_measures.py --output /tmp/balanced-economy
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen

EUROSTAT = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
AGENT = "research-data-registry/1.0 (dfr@esmad.ipp.pt)"
GEOS = ["PT", "IE", "EU27_2020"]
SINCE = "1995"

# File name -> (dataset, query pairs, required codes). Repeated keys select several codes in one response.
QUERIES: dict[str, tuple[str, list[tuple[str, str]], dict[str, set[str]]]] = {
    "nama_10_gdp_pt_ie_eu27.json": (
        "nama_10_gdp",
        [("unit", "CP_MEUR"), ("na_item", "B1GQ"), ("na_item", "P41")],
        {"na_item": {"B1GQ", "P41"}},
    ),
    "nama_10_pe_pt_ie_eu27.json": (
        "nama_10_pe",
        [("unit", "THS_PER"), ("na_item", "POP_NC")],
        {"na_item": {"POP_NC"}},
    ),
    "prc_ppp_ind_1_pt_ie_eu27.json": (
        "prc_ppp_ind_1",
        [("indic_ppp", "PPP_EU27_2020"), ("indic_ppp", "VI_PPS_EU27_2020_HAB"), ("ppp_cat18", "GDP"), ("ppp_cat18", "A01")],
        {"indic_ppp": {"PPP_EU27_2020", "VI_PPS_EU27_2020_HAB"}, "ppp_cat18": {"GDP", "A01"}},
    ),
    "nasa_10_nf_tr_pt_ie_eu27.json": (
        "nasa_10_nf_tr",
        [("unit", "CP_MEUR"), ("sector", "S1"), ("sector", "S14_S15"),
         ("na_item", "B5G"), ("na_item", "B6G"), ("na_item", "D1"), ("na_item", "D4"), ("na_item", "D42")],
        {"sector": {"S1", "S14_S15"}, "na_item": {"B5G", "B6G", "D1", "D4", "D42"}},
    ),
    "ilc_di03_pt_ie_eu27.json": (
        "ilc_di03",
        [("age", "TOTAL"), ("sex", "T"), ("statinfo", "MED_EI"), ("statinfo", "MEAN_EI"), ("unit", "PPS"), ("unit", "EUR")],
        {"statinfo": {"MED_EI", "MEAN_EI"}, "unit": {"PPS", "EUR"}},
    ),
}


def request_url(dataset: str, query: list[tuple[str, str]]) -> str:
    pairs = [("format", "JSON"), ("lang", "EN"), *[("geo", g) for g in GEOS], *query, ("sinceTimePeriod", SINCE)]
    return EUROSTAT + dataset + "?" + urlencode(pairs)


def validate_payload(payload: dict[str, Any], dataset: str, required: dict[str, set[str]]) -> None:
    """Reject error responses, missing countries or codes, and responses without 2025."""
    if payload.get("class") != "dataset" or not payload.get("value"):
        raise ValueError(f"{dataset}: empty or non-dataset response")
    dims = payload["dimension"]
    if set(dims["geo"]["category"]["index"]) != set(GEOS):
        raise ValueError(f"{dataset}: countries differ from {GEOS}")
    for name, codes in required.items():
        present = set(dims[name]["category"]["index"])
        if not codes <= present:
            raise ValueError(f"{dataset}: missing {sorted(codes - present)} in {name}")
    if "2025" not in dims["time"]["category"]["index"]:
        raise ValueError(f"{dataset}: no 2025 observation")


def acquire(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=False)
    files: list[dict[str, Any]] = []
    for filename, (dataset, query, required) in QUERIES.items():
        url = request_url(dataset, query)
        with urlopen(Request(url, headers={"User-Agent": AGENT}), timeout=300) as response:
            raw = response.read()
        payload = json.loads(raw)
        validate_payload(payload, dataset, required)
        (output / filename).write_bytes(raw)
        values = payload["value"].values() if isinstance(payload["value"], dict) else payload["value"]
        files.append({"path": filename, "dataset": dataset, "url": url, "bytes": len(raw),
                      "sha256": hashlib.sha256(raw).hexdigest(), "source_updated": payload.get("updated"),
                      "retrieved_utc": datetime.now(UTC).isoformat(),
                      "non_null_observations": sum(v is not None for v in values)})
    manifest = {"status": "candidate-not-canonical", "source": "Eurostat",
                "reuse_policy": "https://ec.europa.eu/eurostat/help/copyright-notice", "files": files}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    acquire(parser.parse_args().output)


if __name__ == "__main__":
    main()
