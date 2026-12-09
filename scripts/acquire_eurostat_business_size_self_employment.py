"""Download Eurostat structural business statistics by employment size class (2008-2020 tables and the table
from 2021), Labour Force Survey self-employment and employment by NACE section, and population aged 15 to 64,
for the 27 member states, for a study of market concentration and the owners of their own work. Writes the exact
responses and a manifest. Never promotes anything automatically."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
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

Query = list[tuple[str, str]]

# NACE sections and 2-digit divisions only (no 3-digit groups), B to N plus S95.
ACTIVITY = re.compile(r"[B-N]\d{0,2}|S95")


def _many(key: str, values: list[str]) -> Query:
    return [(key, v) for v in values]


def request_url(dataset: str, params: Query) -> str:
    return BASE + dataset + "?" + urlencode([("format", "JSON"), ("lang", "EN"), *params])


def fetch(url: str) -> bytes:
    with urlopen(Request(url, headers={"User-Agent": "research-data-registry/1.0"}), timeout=600) as response:
        return response.read()


def activities(dataset: str) -> list[str]:
    """Return the sections and divisions a size-class table carries, read from a one-country probe."""
    probe = json.loads(fetch(request_url(dataset, [("geo", "PT"), ("lastTimePeriod", "1")])))
    codes = list(probe["dimension"]["nace_r2"]["category"]["index"])
    return [code for code in codes if ACTIVITY.fullmatch(code)]


def queries() -> dict[str, tuple[str, Query]]:
    """file name -> (dataset, query parameters other than format and lang)."""
    old_sbs = ["V11110", "V16110", "V12110"]
    out: dict[str, tuple[str, Query]] = {}
    for dataset in ("sbs_sc_ind_r2", "sbs_sc_con_r2", "sbs_sc_dt_r2", "sbs_sc_1b_se_r2"):
        out[f"{dataset}.json"] = (
            dataset,
            [
                *_many("nace_r2", activities(dataset)),
                *_many("indic_sb", old_sbs),
                *_many("geo", MEMBERS),
                ("sinceTimePeriod", "2008"),
            ],
        )
    out["sbs_sc_ovw.json"] = (
        "sbs_sc_ovw",
        [
            *_many("nace_r2", activities("sbs_sc_ovw")),
            *_many("indic_sbs", ["ENT_NR", "EMP_NR", "SAL_NR", "NETTUR_MEUR"]),
            *_many("geo", MEMBERS),
            ("sinceTimePeriod", "2021"),
        ],
    )
    out["lfsa_esgan2.json"] = (
        "lfsa_esgan2",
        [
            ("unit", "THS_PER"),
            ("sex", "T"),
            ("age", "Y_GE15"),
            *_many("wstatus", ["SELF", "SELF_S", "SELF_NS"]),
            *_many("geo", MEMBERS),
            ("sinceTimePeriod", "2008"),
        ],
    )
    out["lfsa_egan2.json"] = (
        "lfsa_egan2",
        [
            ("unit", "THS_PER"),
            ("sex", "T"),
            ("age", "Y_GE15"),
            *_many("geo", MEMBERS),
            ("sinceTimePeriod", "2008"),
        ],
    )
    out["demo_pjanbroad.json"] = (
        "demo_pjanbroad",
        [
            ("unit", "NR"),
            ("sex", "T"),
            ("age", "Y15-64"),
            *_many("geo", MEMBERS),
            ("sinceTimePeriod", "2008"),
        ],
    )
    return out


def validate_payload(payload: dict[str, Any]) -> None:
    """Reject error messages, empty responses and responses that lost a member state."""
    if payload.get("class") != "dataset" or not payload.get("value"):
        raise ValueError("Eurostat returned an empty or non-dataset response")
    geo = payload["dimension"]["geo"]["category"]["index"]
    missing = [code for code in MEMBERS if code not in geo]
    if missing:
        raise ValueError(f"member states missing from the response: {missing}")


def acquire(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=False)
    files: list[dict[str, Any]] = []
    for filename, (dataset, params) in queries().items():
        url = request_url(dataset, params)
        raw = fetch(url)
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
