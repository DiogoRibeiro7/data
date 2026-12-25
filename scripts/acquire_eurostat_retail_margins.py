"""Download the Eurostat structural business statistics on trade and food margins as auditable candidates.

Two exact API responses (JSON-stat 2.0) for Portugal, Spain, France, Italy, Germany, Poland and the EU27, and a
manifest:

* ``sbs_ovw_act``: enterprise statistics by NACE activity compiled from 2021 under the European business statistics
  regulation, for retail (G47, G471, G4711), wholesale (G46, G463), food and beverage manufacturing (C10, C11) and
  the total business economy (B-S_X_O_S94): net turnover, purchases for resale, gross margin on goods for resale,
  value added, gross operating surplus and its rates, employee benefits expense, wages, employment, enterprises
  and gross investment in tangible assets.
* ``sbs_na_dt_r2``: the 2008-2020 distributive trades table for the same trade activities and the corresponding
  variables, which breaks with the table from 2021.

The registry snapshot of business statistics by size class holds only enterprises, employment and turnover, not
operating surplus or purchases, so it cannot measure margins. Eurostat serves only its current vintage, so a
stored response is the only way to rerun an analysis on the numbers it was written on. Never promote automatically.

    python scripts/acquire_eurostat_retail_margins.py --output /tmp/retail-margins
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
GEOS = ["PT", "ES", "FR", "IT", "DE", "PL", "EU27_2020"]

ACTIVITIES_2021 = ["G47", "G471", "G4711", "G46", "G463", "C10", "C11", "B-S_X_O_S94"]
INDICATORS_2021 = [
    "NETTUR_MEUR", "PUR_RS_MEUR", "GM_GD_RS_MEUR", "AV_MEUR", "GOS_MEUR", "GOR_PC", "GOS_AV_PC",
    "EXPN_SAL_BEN_MEUR", "WAGE_MEUR", "EMP_NR", "SAL_NR", "SAL_FTE_NR", "ENT_NR", "GRSINV_TNCA_MEUR",
]
ACTIVITIES_2008 = ["G47", "G471", "G4711", "G46", "G463"]
INDICATORS_2008 = [
    "V11110", "V12110", "V12130", "V12150", "V12170", "V13120", "V13310", "V13320", "V15110",
    "V16110", "V16130", "V16140", "V92110", "V92113",
]

# File name -> (dataset, query pairs, required codes, first year, last year required).
QUERIES: dict[str, tuple[str, list[tuple[str, str]], dict[str, set[str]], str, str]] = {
    "sbs_ovw_act_trade_food.json": (
        "sbs_ovw_act",
        [*[("nace_r2", a) for a in ACTIVITIES_2021], *[("indic_sbs", i) for i in INDICATORS_2021]],
        {"nace_r2": set(ACTIVITIES_2021), "indic_sbs": set(INDICATORS_2021)},
        "2021",
        "2024",
    ),
    "sbs_na_dt_r2_trade.json": (
        "sbs_na_dt_r2",
        [*[("nace_r2", a) for a in ACTIVITIES_2008], *[("indic_sb", i) for i in INDICATORS_2008]],
        {"nace_r2": set(ACTIVITIES_2008), "indic_sb": set(INDICATORS_2008)},
        "2008",
        "2020",
    ),
}


def request_url(dataset: str, query: list[tuple[str, str]], since: str) -> str:
    pairs = [("format", "JSON"), ("lang", "EN"), *[("geo", g) for g in GEOS], *query, ("sinceTimePeriod", since)]
    return EUROSTAT + dataset + "?" + urlencode(pairs)


def validate_payload(payload: dict[str, Any], dataset: str, required: dict[str, set[str]], last: str) -> None:
    """Reject error responses, missing countries or codes, and responses without the last required year."""
    if payload.get("class") != "dataset" or not payload.get("value"):
        raise ValueError(f"{dataset}: empty or non-dataset response")
    dims = payload["dimension"]
    if set(dims["geo"]["category"]["index"]) != set(GEOS):
        raise ValueError(f"{dataset}: countries differ from {GEOS}")
    for name, codes in required.items():
        present = set(dims[name]["category"]["index"])
        if not codes <= present:
            raise ValueError(f"{dataset}: missing {sorted(codes - present)} in {name}")
    if last not in dims["time"]["category"]["index"]:
        raise ValueError(f"{dataset}: no {last} observation")


def acquire(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=False)
    files: list[dict[str, Any]] = []
    for filename, (dataset, query, required, since, last) in QUERIES.items():
        url = request_url(dataset, query, since)
        with urlopen(Request(url, headers={"User-Agent": AGENT}), timeout=300) as response:
            raw = response.read()
        payload = json.loads(raw)
        validate_payload(payload, dataset, required, last)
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
