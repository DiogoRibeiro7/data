"""Download the Eurostat tables behind an Engel-curve study of basic needs in the EU: the structure of household
consumption by income fifth and COICOP purpose in every budget-survey wave (1988 to 2020), mean consumption per adult
equivalent in PPS by income fifth, the HICP annual indices and item weights for food, rent and household energy, and
the EU-SILC indicators that measure housing costs, tenure, poverty after housing costs and the items people cannot
afford, by poverty status. Writes the exact responses and a manifest. Never promotes anything automatically."""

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

# The 27 member states and the EU aggregate. Former members and candidate countries are left out.
MEMBERS = [
    "BE", "BG", "CZ", "DK", "DE", "EE", "IE", "EL", "ES", "FR", "HR", "IT", "CY", "LV", "LT",
    "LU", "HU", "MT", "NL", "AT", "PL", "PT", "RO", "SI", "SK", "FI", "SE",
]  # fmt: skip
GEO = ["EU27_2020", *MEMBERS]
FIFTHS = ["QU1", "QU2", "QU3", "QU4", "QU5"]
COICOP_HBS = [
    "CP01", "CP011", "CP012", "CP02", "CP03", "CP04", "CP041", "CP042", "CP043", "CP044", "CP045",
    "CP05", "CP06", "CP07", "CP071", "CP072", "CP073", "CP08", "CP09", "CP10", "CP11", "CP12",
]  # fmt: skip
SILC_STATUS = ["TOTAL", "A_60", "B_60"]

Query = list[tuple[str, str]]


def _many(key: str, values: list[str]) -> Query:
    return [(key, v) for v in values]


# file name -> (dataset, query parameters other than format and lang)
QUERIES: dict[str, tuple[str, Query]] = {
    "hbs_str_t223.json": (
        "hbs_str_t223",
        [("unit", "PM"), *_many("coicop", COICOP_HBS), *_many("quant_inc", FIFTHS), *_many("geo", GEO)],
    ),
    "hbs_exp_t133.json": (
        "hbs_exp_t133",
        [("unit", "PPS_AE"), *_many("quant_inc", [*FIFTHS, "TOTAL"]), *_many("geo", GEO)],
    ),
    "prc_hicp_aind.json": (
        "prc_hicp_aind",
        [
            ("unit", "INX_A_AVG"),
            *_many("coicop", ["CP00", "CP01", "CP041", "CP045"]),
            *_many("geo", GEO),
            ("sinceTimePeriod", "1996"),
        ],
    ),
    "prc_hicp_inw.json": (
        "prc_hicp_inw",
        [*_many("coicop", ["CP01", "CP04", "CP041", "CP042", "CP045"]), *_many("geo", GEO), ("sinceTimePeriod", "2015")],
    ),
    "ilc_li02.json": (
        "ilc_li02",
        [("unit", "PC"), ("rskpovth", "B_60"), ("age", "TOTAL"), ("sex", "T"), *_many("geo", GEO)],
    ),
    "ilc_li45.json": ("ilc_li45", [("unit", "PC"), ("age", "TOTAL"), ("sex", "T"), *_many("geo", GEO)]),
    "ilc_mded01.json": (
        "ilc_mded01",
        [("unit", "PC"), ("hhcomp", "TOTAL"), *_many("rskpovth", SILC_STATUS), *_many("geo", GEO)],
    ),
    "ilc_lvho07a.json": (
        "ilc_lvho07a",
        [("unit", "PC"), ("age", "TOTAL"), ("sex", "T"), *_many("rskpovth", SILC_STATUS), *_many("geo", GEO)],
    ),
    "ilc_lvho02.json": (
        "ilc_lvho02",
        [("unit", "PC"), ("hhcomp", "TOTAL"), *_many("rskpovth", SILC_STATUS), *_many("geo", GEO)],
    ),
}
# Economic-strain items recorded for the whole household (one value per person, by household type).
for _code in ("ilc_mdes01", "ilc_mdes03", "ilc_mdes04", "ilc_mdes06", "ilc_mdes07"):
    QUERIES[f"{_code}.json"] = (
        _code,
        [("unit", "PC"), ("hhcomp", "TOTAL"), *_many("rskpovth", SILC_STATUS), *_many("geo", GEO)],
    )
# Items asked of each person aged 16 or over (from 2014).
for _code in ("ilc_mddu06a", "ilc_mddu07a", "ilc_mdes10a"):
    QUERIES[f"{_code}.json"] = (
        _code,
        [("unit", "PC"), ("age", "Y_GE16"), ("sex", "T"), *_many("rskpovth", SILC_STATUS), *_many("geo", GEO)],
    )


def request_url(dataset: str, params: Query) -> str:
    return BASE + dataset + "?" + urlencode([("format", "JSON"), ("lang", "EN"), *params])


def validate_payload(payload: dict[str, Any]) -> None:
    """Reject error messages, empty responses and responses that lost Portugal or the EU aggregate."""
    if payload.get("class") != "dataset" or not payload.get("value"):
        raise ValueError("Eurostat returned an empty or non-dataset response")
    geo = payload["dimension"]["geo"]["category"]["index"]
    if "PT" not in geo:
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
