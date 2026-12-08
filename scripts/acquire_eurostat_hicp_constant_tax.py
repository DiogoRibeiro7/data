"""Download the Eurostat tables behind a study of VAT pass-through in the EU: the monthly HICP and the monthly HICP at
constant tax rates for the 95 four-digit ECOICOP (version 1) classes in the 27 member states, 2002 to 2025, and the
HICP item weights of the same classes. The version 1 series were archived in 2026 and are final. Writes the exact
responses and a manifest. Never promotes anything automatically."""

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
# The 95 four-digit ECOICOP version 1 classes published in both the HICP and the HICP at constant tax rates.
CLASSES = [
    "CP0111", "CP0112", "CP0113", "CP0114", "CP0115", "CP0116", "CP0117", "CP0118", "CP0119", "CP0121",
    "CP0122", "CP0211", "CP0212", "CP0213", "CP0311", "CP0312", "CP0313", "CP0314", "CP0321", "CP0322",
    "CP0411", "CP0412", "CP0431", "CP0432", "CP0441", "CP0442", "CP0443", "CP0444", "CP0451", "CP0452",
    "CP0453", "CP0454", "CP0455", "CP0511", "CP0512", "CP0513", "CP0531", "CP0532", "CP0533", "CP0551",
    "CP0552", "CP0561", "CP0562", "CP0611", "CP0612", "CP0613", "CP0621", "CP0622", "CP0623", "CP0711",
    "CP0712", "CP0713", "CP0714", "CP0721", "CP0722", "CP0723", "CP0724", "CP0731", "CP0732", "CP0733",
    "CP0734", "CP0735", "CP0736", "CP0820", "CP0830", "CP0911", "CP0912", "CP0913", "CP0914", "CP0915",
    "CP0921", "CP0922", "CP0923", "CP0931", "CP0932", "CP0933", "CP0934", "CP0935", "CP0941", "CP0942",
    "CP0951", "CP0952", "CP0953", "CP0954", "CP1111", "CP1112", "CP1211", "CP1212", "CP1213", "CP1231",
    "CP1232", "CP1252", "CP1253", "CP1254", "CP1255",
]  # fmt: skip

Query = list[tuple[str, str]]


def _many(key: str, values: list[str]) -> Query:
    return [(key, v) for v in values]


# Eurostat refuses a single request for all member states and classes (HTTP 413), so each dataset is split into
# three groups of nine member states, in the order of MEMBERS.
GROUPS = [MEMBERS[0:9], MEMBERS[9:18], MEMBERS[18:27]]

# file name -> (dataset, query parameters other than format and lang)
QUERIES: dict[str, tuple[str, Query]] = {}
for _number, _group in enumerate(GROUPS, start=1):
    QUERIES[f"prc_hicp_midx_{_number}.json"] = (
        "prc_hicp_midx",
        [("unit", "I15"), *_many("coicop", CLASSES), *_many("geo", _group), ("sinceTimePeriod", "2002-01")],
    )
    QUERIES[f"prc_hicp_cind_{_number}.json"] = (
        "prc_hicp_cind",
        [("unit", "I15"), *_many("coicop", CLASSES), *_many("geo", _group), ("sinceTimePeriod", "2002-01")],
    )
QUERIES["prc_hicp_inw.json"] = (
    "prc_hicp_inw",
    [*_many("coicop", CLASSES), *_many("geo", MEMBERS), ("sinceTimePeriod", "2002")],
)


def request_url(dataset: str, params: Query) -> str:
    return BASE + dataset + "?" + urlencode([("format", "JSON"), ("lang", "EN"), *params])


def validate_payload(payload: dict[str, Any], params: Query) -> None:
    """Reject error messages, empty responses and responses that lost a requested member state or class."""
    if payload.get("class") != "dataset" or not payload.get("value"):
        raise ValueError("Eurostat returned an empty or non-dataset response")
    geo = payload["dimension"]["geo"]["category"]["index"]
    lost = [value for key, value in params if key == "geo" and value not in geo]
    if lost:
        raise ValueError(f"Member states missing from the response: {lost}")
    coicop = payload["dimension"]["coicop"]["category"]["index"]
    missing = [code for code in CLASSES if code not in coicop]
    if missing:
        raise ValueError(f"Classes missing from the response: {missing}")


def acquire(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=False)
    files: list[dict[str, Any]] = []
    for filename, (dataset, params) in QUERIES.items():
        url = request_url(dataset, params)
        with urlopen(Request(url, headers={"User-Agent": "research-data-registry/1.0"}), timeout=600) as response:
            raw = response.read()
        payload = json.loads(raw)
        validate_payload(payload, params)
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
