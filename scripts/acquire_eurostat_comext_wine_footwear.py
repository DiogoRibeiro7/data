"""Download annual export values and net masses of bottled wine and leather footwear from Eurostat Comext.

One exact Comext API response (JSON-stat 2.0) and a manifest: dataset DS-045409 (EU trade since 1988 by
HS2-4-6 and CN8), annual, exports (flow 2) of Portugal, Italy, Spain and France to all countries (WORLD) and to
countries outside the EU (EXT_EU27_2020), for HS 220421 (wine of fresh grapes in containers of 2 litres or
less, excluding sparkling wine) and HS 6403 (footwear with uppers of leather), value in euro and quantity in
100 kg, from 2000. Inputs of the chapter on productivity and prices in the book A Balanced Economy for Portugal.

Comext serves only its current vintage, so a stored response is the only way to rerun an analysis on the
numbers it was written on. Never promote automatically.

    python scripts/acquire_eurostat_comext_wine_footwear.py --output /tmp/comext-wine-footwear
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

COMEXT = "https://ec.europa.eu/eurostat/api/comext/dissemination/statistics/1.0/data/"
DATASET = "DS-045409"
AGENT = "research-data-registry/1.0 (dfr@esmad.ipp.pt)"
FILENAME = "ds045409_wine_footwear_exports.json"
REPORTERS = ["PT", "IT", "ES", "FR"]
PARTNERS = ["WORLD", "EXT_EU27_2020"]
PRODUCTS = ["220421", "6403"]
INDICATORS = ["VALUE_IN_EUROS", "QUANTITY_IN_100KG"]
SINCE = "2000"


def request_url() -> str:
    pairs = [("format", "JSON"), ("lang", "EN"), ("freq", "A"),
             *[("reporter", r) for r in REPORTERS], *[("partner", p) for p in PARTNERS],
             *[("product", p) for p in PRODUCTS], ("flow", "2"),
             *[("indicators", i) for i in INDICATORS], ("sinceTimePeriod", SINCE)]
    return COMEXT + DATASET + "?" + urlencode(pairs)


def validate_payload(payload: dict[str, Any]) -> None:
    """Reject error responses, missing reporters, partners, products or indicators, and responses without 2025."""
    if payload.get("class") != "dataset" or not payload.get("value"):
        raise ValueError("Comext returned an empty or non-dataset response")
    dims = payload["dimension"]
    for name, codes in (("reporter", REPORTERS), ("partner", PARTNERS), ("product", PRODUCTS),
                        ("indicators", INDICATORS)):
        present = set(dims[name]["category"]["index"])
        if not set(codes) <= present:
            raise ValueError(f"missing {sorted(set(codes) - present)} in {name}")
    if set(dims["flow"]["category"]["index"]) != {"2"}:
        raise ValueError("flow must be exports only")
    if "2025" not in dims["time"]["category"]["index"]:
        raise ValueError("no 2025 observation")


def acquire(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=False)
    url = request_url()
    with urlopen(Request(url, headers={"User-Agent": AGENT}), timeout=300) as response:
        raw = response.read()
    payload = json.loads(raw)
    validate_payload(payload)
    (output / FILENAME).write_bytes(raw)
    files = [{"path": FILENAME, "dataset": DATASET, "url": url, "bytes": len(raw),
              "sha256": hashlib.sha256(raw).hexdigest(), "source_updated": payload.get("updated"),
              "retrieved_utc": datetime.now(UTC).isoformat(),
              "non_null_observations": sum(v is not None for v in payload["value"].values())}]
    manifest = {"status": "candidate-not-canonical", "source": "Eurostat Comext",
                "reuse_policy": "https://ec.europa.eu/eurostat/help/copyright-notice", "files": files}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    acquire(parser.parse_args().output)


if __name__ == "__main__":
    main()
