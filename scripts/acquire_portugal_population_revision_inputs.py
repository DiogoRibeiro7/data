"""Download the public inputs of the Portugal population-revision study as auditable candidates.

Three candidate folders, one per publisher, each with the exact API responses and a manifest:

* ``eurostat``: national-accounts population (nama_10_pe), demographic population (demo_gind), GDP and
  wages and salaries (nama_10_gdp), employment and employees (nama_10_a10_e), GDP per head in euro and
  PPS for Portugal and the EU (nama_10_pc), the headline index (tec00114) and LFS employment rates for
  Portugal, Spain, Ireland and the EU (lfsi_emp_a).
* ``oecd``: employment rate by place of birth, Portugal (DSD_MIG@DF_MIG_EMP_EDU).
* ``world-bank``: eight World Development Indicators for Portugal, full history.

Eurostat and the OECD serve only their current vintage, so a stored response is the only way to rerun
an analysis on the numbers it was written on. Never promote automatically.

    python scripts/acquire_portugal_population_revision_inputs.py --output /tmp/pt-revision
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen

EUROSTAT = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
OECD = "https://sdmx.oecd.org/public/rest/data/"
WORLD_BANK = "https://api.worldbank.org/v2/country/PRT/indicator/"
AGENT = "research-data-registry/1.0 (dfr@esmad.ipp.pt)"

# File name -> (dataset, query pairs). Repeated keys select several codes in one response.
EUROSTAT_QUERIES: dict[str, tuple[str, list[tuple[str, str]]]] = {
    "nama_10_pe_pt.json": ("nama_10_pe", [("geo", "PT"), ("unit", "THS_PER"), ("na_item", "POP_NC")]),
    "demo_gind_pt.json": ("demo_gind", [("geo", "PT"), ("indic_de", "AVG"), ("indic_de", "JAN")]),
    "nama_10_gdp_pt.json": ("nama_10_gdp", [("geo", "PT"), ("unit", "CP_MEUR"), ("na_item", "B1GQ"), ("na_item", "D11")]),
    "nama_10_a10_e_pt.json": (
        "nama_10_a10_e",
        [("geo", "PT"), ("unit", "THS_PER"), ("nace_r2", "TOTAL"), ("na_item", "EMP_DC"), ("na_item", "SAL_DC")],
    ),
    "nama_10_pc_pt_eu27.json": (
        "nama_10_pc",
        [("geo", "PT"), ("geo", "EU27_2020"), ("na_item", "B1GQ"), ("unit", "CP_EUR_HAB"), ("unit", "CP_PPS_EU27_2020_HAB")],
    ),
    "tec00114_pt.json": ("tec00114", [("geo", "PT")]),
    "prc_ppp_ind_pt.json": ("prc_ppp_ind", [("geo", "PT"), ("na_item", "PLI_EU27_2020"), ("ppp_cat", "GDP")]),
    "lfsi_emp_a_pt_es_ie_eu27.json": (
        "lfsi_emp_a",
        [
            ("geo", "PT"),
            ("geo", "ES"),
            ("geo", "IE"),
            ("geo", "EU27_2020"),
            ("sex", "T"),
            ("age", "Y15-64"),
            ("unit", "PC_POP"),
            ("indic_em", "EMP_LFS"),
        ],
    ),
}
OECD_FILE = "oecd_mig_emp_edu_prt.csv"
OECD_URL = f"{OECD}OECD.ELS.IMD,DSD_MIG@DF_MIG_EMP_EDU,/PRT.......?startPeriod=2005&format=csvfilewithlabels&dimensionAtObservation=AllDimensions"
WORLD_BANK_INDICATORS = [
    "SP.POP.TOTL",
    "NY.GDP.MKTP.CN",
    "NY.GDP.MKTP.CD",
    "NY.GDP.MKTP.KD.ZG",
    "NY.GDP.DEFL.KD.ZG",
    "SL.UEM.TOTL.ZS",
    "SL.TLF.TOTL.IN",
    "SP.POP.1564.TO.ZS",
]


def get(url: str) -> bytes:
    with urlopen(Request(url, headers={"User-Agent": AGENT}), timeout=300) as response:
        return response.read()


def record(path: str, url: str, raw: bytes, **extra: Any) -> dict[str, Any]:
    return {
        "path": path,
        "url": url,
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "retrieved_utc": datetime.now(UTC).isoformat(),
        **extra,
    }


def validate_eurostat(payload: dict[str, Any], dataset: str) -> None:
    if payload.get("class") != "dataset" or not payload.get("value"):
        raise ValueError(f"{dataset}: empty or non-dataset response")
    years = set(payload["dimension"]["time"]["category"]["index"])
    if "2025" not in years and dataset not in {"lfsi_emp_a", "prc_ppp_ind"}:
        raise ValueError(f"{dataset}: no 2025 observation")


def acquire(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=False)

    folder = output / "eurostat"
    folder.mkdir()
    files = []
    for filename, (dataset, query) in EUROSTAT_QUERIES.items():
        url = EUROSTAT + dataset + "?" + urlencode([("format", "JSON"), ("lang", "EN"), *query])
        raw = get(url)
        payload = json.loads(raw)
        validate_eurostat(payload, dataset)
        (folder / filename).write_bytes(raw)
        files.append(record(filename, url, raw, dataset=dataset, source_updated=payload.get("updated")))
    write_manifest(folder, "Eurostat", "https://ec.europa.eu/eurostat/help/copyright-notice", files)

    folder = output / "oecd"
    folder.mkdir()
    raw = get(OECD_URL)
    text = raw.decode("utf-8")
    if "Foreign-born" not in text or "Native-born" not in text:
        raise ValueError("OECD response without both place-of-birth groups")
    (folder / OECD_FILE).write_bytes(raw)
    rows = sum(1 for _ in io.StringIO(text)) - 1
    write_manifest(folder, "OECD", "https://www.oecd.org/en/about/terms-conditions.html",
                   [record(OECD_FILE, OECD_URL, raw, rows=rows)])

    folder = output / "world-bank"
    folder.mkdir()
    files = []
    for code in WORLD_BANK_INDICATORS:
        url = f"{WORLD_BANK}{code}?format=json&per_page=20000"
        raw = get(url)
        payload = json.loads(raw)
        if not isinstance(payload, list) or len(payload) < 2 or not payload[1]:
            raise ValueError(f"{code}: unexpected World Bank response")
        filename = f"{code}.json"
        (folder / filename).write_bytes(raw)
        files.append(record(filename, url, raw, indicator=code,
                            last_updated=payload[0].get("lastupdated")))
    write_manifest(folder, "World Bank", "https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets", files)


def write_manifest(folder: Path, source: str, terms: str, files: list[dict[str, Any]]) -> None:
    manifest = {"status": "candidate-not-canonical", "source": source, "reuse_policy": terms, "files": files}
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    acquire(parser.parse_args().output)


if __name__ == "__main__":
    main()
