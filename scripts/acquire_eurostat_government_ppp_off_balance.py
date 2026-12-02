"""Download the Eurostat table of off-balance-sheet PPP liabilities of government (gov_cl_ppp), EU27, all
sectors and units, as an auditable candidate; never promote it automatically."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
COUNTRIES = "AT BE BG HR CY CZ DK EE FI FR DE EL HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE".split()
DATASET = "gov_cl_ppp"
LICENSE_URL = "https://ec.europa.eu/eurostat/help/copyright-notice"


def request_url() -> str:
    return BASE + DATASET + "?" + urlencode({"lang": "EN", "geo": COUNTRIES}, doseq=True)


def acquire(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=False)
    url = request_url()
    with urlopen(Request(url, headers={"User-Agent": "research-data-registry/1.0"}), timeout=180) as r:
        raw = r.read()
    payload = json.loads(raw)
    if payload.get("class") != "dataset" or not payload.get("value"):
        raise ValueError("Eurostat returned an empty or non-dataset response")
    if set(payload["dimension"]["geo"]["category"]["index"]) != set(COUNTRIES):
        raise ValueError("unexpected geo dimension")
    (output / "gov_cl_ppp.json").write_bytes(raw)
    values = payload["value"].values() if isinstance(payload["value"], dict) else payload["value"]
    manifest = {"status": "candidate-not-canonical", "source": "Eurostat", "reuse_policy": LICENSE_URL,
                "files": [{"path": "gov_cl_ppp.json", "dataset": DATASET, "doi": "10.2908/GOV_CL_PPP", "url": url,
                           "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
                           "source_updated": payload.get("updated"),
                           "retrieved_utc": datetime.now(timezone.utc).isoformat(),
                           "non_null_observations": sum(v is not None for v in values)}]}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", required=True, type=Path)
    acquire(p.parse_args().output)


if __name__ == "__main__":
    main()
