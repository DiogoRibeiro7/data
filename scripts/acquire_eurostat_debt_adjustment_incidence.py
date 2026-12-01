"""Download the Eurostat tables that show who bore the adjustment after 2008: income by decile, mean income, the
Gini coefficient, poverty anchored at 2008, severe material deprivation (EU-SILC), unemployment by age and education and
by duration (EU-LFS), emigration by citizenship, and the HICP annual index, every reporting country, as an auditable
candidate. Never promote it automatically."""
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
# file name -> (dataset, filters). Every country the table reports is kept; only dimensions are narrowed.
QUERIES: dict[str, tuple[str, list[tuple[str, str]]]] = {
    "ilc_di01.json": ("ilc_di01", [("sinceTimePeriod", "2003")]),
    "ilc_di03.json": ("ilc_di03", [("age", "TOTAL"), ("sex", "T"), ("sinceTimePeriod", "2003")]),
    "ilc_di12.json": ("ilc_di12", [("age", "TOTAL"), ("sinceTimePeriod", "2003")]),
    "ilc_li22b.json": ("ilc_li22b", [("sex", "T")]),
    "ilc_mddd11.json": ("ilc_mddd11", [("unit", "PC"), ("age", "TOTAL"), ("age", "Y_LT18"), ("age", "Y18-64"), ("age", "Y_GE65"),
                                       ("sex", "T"), ("sinceTimePeriod", "2003")]),
    "lfsa_urgaed.json": ("lfsa_urgaed", [("sex", "T"), ("age", "Y15-24"), ("age", "Y25-64"), ("age", "Y15-74"), ("age", "Y20-64"),
                                         ("sinceTimePeriod", "2000")]),
    "lfsa_ugad.json": ("lfsa_ugad", [("sex", "T"), ("age", "Y15-74"), ("sinceTimePeriod", "2000")]),
    "migr_emi1ctz.json": ("migr_emi1ctz", [("citizen", "NAT"), ("citizen", "TOTAL"), ("age", "TOTAL"), ("age", "Y20-24"),
                                           ("age", "Y25-29"), ("age", "Y30-34"), ("agedef", "COMPLET"), ("sex", "T"), ("unit", "NR"),
                                           ("sinceTimePeriod", "2000")]),
    "prc_hicp_aind.json": ("prc_hicp_aind", [("coicop", "CP00"), ("unit", "INX_A_AVG"), ("unit", "RCH_A_AVG"), ("sinceTimePeriod", "1996")]),
}  # fmt: skip
# The eight countries of the comparison: five euro programme countries and three with their own currency.
REQUIRED_GEO = {"EL", "PT", "IE", "ES", "CY", "IS", "UK", "SE"}
REQUIRED_YEARS = {"2008", "2013"}


def request_url(dataset: str, filters: list[tuple[str, str]]) -> str:
    return BASE + dataset + "?" + urlencode([("lang", "EN"), *filters])


def validate_payload(payload: dict[str, Any]) -> None:
    """Reject error messages and responses that miss one of the eight countries or the years 2008 and 2013."""
    if payload.get("class") != "dataset" or not payload.get("value"):
        raise ValueError("Eurostat returned an empty or non-dataset response")
    dims = payload["dimension"]
    missing = REQUIRED_GEO - set(dims["geo"]["category"]["index"])
    if missing:
        raise ValueError(f"countries missing: {sorted(missing)}")
    if not REQUIRED_YEARS <= set(dims["time"]["category"]["index"]):
        raise ValueError("years 2008 and 2013 missing")


def acquire(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=False)
    files: list[dict[str, Any]] = []
    for filename, (dataset, filters) in QUERIES.items():
        url = request_url(dataset, filters)
        with urlopen(Request(url, headers={"User-Agent": "research-data-registry/1.0"}), timeout=300) as response:
            raw = response.read()
        payload = json.loads(raw)
        validate_payload(payload)
        (output / filename).write_bytes(raw)
        values = payload["value"].values() if isinstance(payload["value"], dict) else payload["value"]
        files.append({"path": filename, "dataset": dataset, "url": url, "bytes": len(raw),
                      "sha256": hashlib.sha256(raw).hexdigest(), "source_updated": payload.get("updated"),
                      "retrieved_utc": datetime.now(timezone.utc).isoformat(),
                      "non_null_observations": sum(v is not None for v in values)})
    manifest = {"status": "candidate-not-canonical", "source": "Eurostat", "reuse_policy": LICENSE_URL, "files": files}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", required=True, type=Path)
    acquire(p.parse_args().output)


if __name__ == "__main__":
    main()
