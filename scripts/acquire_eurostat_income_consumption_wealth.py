"""Download Eurostat's experimental statistics on the joint distribution of income, consumption and wealth: the
aggregate propensity to consume by income quintile (icw_sr_10) and the shares of households, income, consumption and
net wealth by income, consumption and wealth quantiles (icw_res_01), all countries, 2010, 2015 and 2020, as an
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
DATASETS = {"icw_sr_10.json": "icw_sr_10", "icw_res_01.json": "icw_res_01"}
LICENSE_URL = "https://ec.europa.eu/eurostat/help/copyright-notice"


def request_url(dataset: str) -> str:
    return BASE + dataset + "?" + urlencode({"lang": "EN"})


def validate_payload(payload: dict[str, Any]) -> None:
    """Reject error messages and responses without the euro area aggregate or the three reference years."""
    if payload.get("class") != "dataset" or not payload.get("value"):
        raise ValueError("Eurostat returned an empty or non-dataset response")
    dims = payload["dimension"]
    if "EA" not in dims["geo"]["category"]["index"]:
        raise ValueError("no euro area aggregate")
    if not {"2010", "2015", "2020"} <= set(dims["time"]["category"]["index"]):
        raise ValueError("reference years missing")


def acquire(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=False)
    files: list[dict[str, Any]] = []
    for filename, dataset in DATASETS.items():
        url = request_url(dataset)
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
