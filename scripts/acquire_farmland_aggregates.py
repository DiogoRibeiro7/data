"""Download published aggregates on farmland tenure, farm finance and farm insolvency for the EU, the UK and the US.

Four snapshots can be acquired, one per call: ``eu`` (Eurostat API responses), ``uk`` (Defra and Insolvency Service
tables), ``us-landlords`` (national rows of the USDA landlord survey, TOTAL, from the same bulk file) and ``us`` (USDA ERS farm income and wealth file, US Courts Table F-2, and national rows extracted from the
USDA NASS Quick Stats bulk file, which is too large to store). Only published totals are kept: no file holds records of
individual people, farms, land titles or companies. Writes the files and a manifest. Never promotes anything
automatically."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import time
import zlib
from collections.abc import Callable, Iterable, Iterator
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

EUROSTAT = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
GOVUK = "https://assets.publishing.service.gov.uk/media/"
COURTS = "https://www.uscourts.gov/sites/default/files/"
NASS_BULK = "https://www.nass.usda.gov/sites/default/files/datasets/qs.economics_20261211.txt.gz"
USER_AGENT = "Mozilla/5.0 (compatible; research-data-registry/1.0)"

# The 27 member states, their aggregate, and the United Kingdom for the years Eurostat still publishes.
GEO = [
    "EU27_2020", "BE", "BG", "CZ", "DK", "DE", "EE", "IE", "EL", "ES", "FR", "HR", "IT", "CY", "LV",
    "LT", "LU", "HU", "MT", "NL", "AT", "PL", "PT", "RO", "SI", "SK", "FI", "SE", "UK",
]  # fmt: skip
ACCOUNTS = ["AM180000", "AM320000", "AM340000", "AM350000", "AM360000", "AM370000"]

Query = list[tuple[str, str]]
QUERIES: dict[str, Query] = {
    "ef_mp_tenure": [("statinfo", "TOTAL"), ("age", "TOTAL"), ("sex", "T"), ("farmtype", "TOTAL")],
    "ef_m_farmleg": [
        ("statinfo", "TOTAL"), ("farmtype", "TOTAL"), ("so_eur", "TOTAL"), ("unit", "HA"), ("unit", "HLD"),
    ],
    "apri_lprc": [("unit", "EUR_HA")],
    "apri_lrnt": [("unit", "EUR_HA")],
    "aact_eaa01": [
        *(("am_item", item) for item in ACCOUNTS), ("indic_agr", "PRD_BP"), ("unit", "MIO_EUR"),
        ("sinceTimePeriod", "1990"),
    ],
}  # fmt: skip

UK_FILES = {
    "England_land_ownership_and_land_tenure_dataset_20260924.ods": "6ab3a480fe72ed1e2b02ef11/",
    "fbs_balancesheetanalysis_machine_readable_2024_25.zip": "69b7e808b84f01b2be53a27b/",
    "Data_Tables_in_Excel__xlsx__Format_-_Company_Insolvency_Statistics_October_2026.xlsx": "6af72f2a947e76cbe4c5c02f/",
}
US_ERS = "https://www.ers.usda.gov/media/30472/december-2-2026-release.zip"
# Calendar-year editions of Table F-2, by folder. The 2019 and 2020 files answered HTTP 503 on 2026-12-11.
US_COURTS = {
    year: f"{COURTS}{folder}/bf_f2_1231.{year}.pdf"
    for folder, years in {
        "data_tables": (2016, 2017, 2018, 2021, 2022, 2023),
        "2025-01": (2024,),
        "document": (2025,),
    }.items()
    for year in years
}
NASS_PREFIXES = ("AG LAND, OWNED", "AG LAND, RENTED", "FARM OPERATIONS - ")
NASS_SIZE_DOMAIN = "AREA OPERATED"


def eurostat_url(dataset: str) -> str:
    params = [("format", "JSON"), ("lang", "EN"), *QUERIES[dataset], *(("geo", g) for g in GEO)]
    return EUROSTAT + dataset + "?" + urlencode(params)


def validate_eurostat(payload: dict[str, Any]) -> None:
    """Reject error messages and empty responses."""
    if payload.get("class") != "dataset" or not payload.get("value"):
        raise ValueError("Eurostat returned an empty or non-dataset response")


def validate_signature(name: str, raw: bytes) -> None:
    """Reject an HTML error page served in place of a document."""
    expected = {".pdf": b"%PDF", ".zip": b"PK", ".ods": b"PK", ".xlsx": b"PK"}[Path(name).suffix]
    if not raw.startswith(expected):
        raise ValueError(f"{name} does not have the expected file signature")


def keep_nass_row(row: dict[str, str]) -> bool:
    """Keep national census totals on owned and rented land, and farm counts and land by size class."""
    if row["SOURCE_DESC"] != "CENSUS" or row["AGG_LEVEL_DESC"] != "NATIONAL":
        return False
    if not row["SHORT_DESC"].startswith(NASS_PREFIXES):
        return False
    if row["DOMAIN_DESC"] == "TOTAL":
        return True
    return row["DOMAIN_DESC"] == NASS_SIZE_DOMAIN and row["SHORT_DESC"].startswith("FARM OPERATIONS - ")


def keep_landlord_row(row: dict[str, str]) -> bool:
    """Keep national rows of the 2014 and 2024 landlord surveys that are broken down by landlord."""
    return (
        row["SOURCE_DESC"] == "CENSUS"
        and row["AGG_LEVEL_DESC"] == "NATIONAL"
        and row["YEAR"] in ("2014", "2024")
        and row["DOMAIN_DESC"].startswith("LANDLORDS")
    )


def filter_nass(
    lines: Iterable[str], keep: Callable[[dict[str, str]], bool] = keep_nass_row
) -> Iterator[list[str]]:
    """Yield the header and the kept rows, unchanged, from a tab-separated Quick Stats file."""
    reader = csv.reader(lines, delimiter="\t", quoting=csv.QUOTE_NONE)
    header = next(reader)
    yield header
    for values in reader:
        if len(values) != len(header):
            raise ValueError("Quick Stats row does not match the header")
        if keep(dict(zip(header, values, strict=True))):
            yield values


def get(url: str, attempts: int = 4) -> bytes:
    for attempt in range(1, attempts + 1):
        try:
            with urlopen(Request(url, headers={"User-Agent": USER_AGENT}), timeout=600) as response:
                return bytes(response.read())
        except HTTPError as error:
            if error.code not in (429, 503) or attempt == attempts:
                raise
            time.sleep(20 * attempt)
    raise AssertionError("unreachable")


class _HashingLines:
    """Decode a gzip response line by line while hashing the compressed bytes."""

    def __init__(self, response: Any) -> None:
        self.response, self.digest, self.size = response, hashlib.sha256(), 0

    def __iter__(self) -> Iterator[str]:
        inflate, rest = zlib.decompressobj(wbits=31), b""
        while chunk := self.response.read(1 << 20):
            self.digest.update(chunk)
            self.size += len(chunk)
            *lines, rest = (rest + inflate.decompress(chunk)).split(b"\n")
            yield from (line.decode("utf-8") for line in lines)
        if not inflate.eof:
            raise ValueError("Quick Stats download ended early")
        if rest:
            yield rest.decode("utf-8")


def record(path: str, url: str, raw: bytes, **extra: Any) -> dict[str, Any]:
    return {
        "path": path,
        "url": url,
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "retrieved_utc": datetime.now(timezone.utc).isoformat(),
        **extra,
    }


def acquire(region: str, output: Path) -> None:
    raw_dir = output / "raw"
    raw_dir.mkdir(parents=True, exist_ok=False)
    files: list[dict[str, Any]] = []
    if region == "eu":
        for dataset in QUERIES:
            url = eurostat_url(dataset)
            raw = get(url)
            payload = json.loads(raw)
            validate_eurostat(payload)
            (raw_dir / f"{dataset}.json").write_bytes(raw)
            files.append(
                record(
                    f"raw/{dataset}.json",
                    url,
                    raw,
                    source_updated=payload.get("updated"),
                    non_null_observations=len(payload["value"]),
                )
            )
    elif region != "us-landlords":
        sources = (
            {name: GOVUK + folder + name for name, folder in UK_FILES.items()}
            if region == "uk"
            else {"december-2-2026-release.zip": US_ERS, **{f"bf_f2_1231.{y}.pdf": u for y, u in US_COURTS.items()}}
        )
        for name, url in sources.items():
            raw = get(url)
            validate_signature(name, raw)
            (raw_dir / name).write_bytes(raw)
            files.append(record(f"raw/{name}", url, raw))
            time.sleep(5 if "uscourts" in url else 0)
    if region.startswith("us"):
        derived = output / "derived"
        derived.mkdir()
        with urlopen(Request(NASS_BULK, headers={"User-Agent": USER_AGENT}), timeout=600) as response:
            source = _HashingLines(response)
            buffer = io.StringIO(newline="")
            writer = csv.writer(buffer, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_NONE, quotechar=None)
            rows = list(filter_nass(source, keep_landlord_row if region == "us-landlords" else keep_nass_row))
        writer.writerows([rows[0], *sorted(rows[1:])])
        raw = buffer.getvalue().encode("utf-8")
        extract = "total_landlords" if region == "us-landlords" else "census_land_tenure"
        name = f"derived/nass_{extract}_national.tsv"
        (output / name).write_bytes(raw)
        files.append(
            record(
                name, NASS_BULK, raw, rows=len(rows) - 1, source_bytes=source.size,
                source_sha256=source.digest.hexdigest(),
            )
        )  # fmt: skip
    (raw_dir / "manifest.json").write_bytes((json.dumps({"files": files}, indent=2, sort_keys=True) + "\n").encode())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("region", choices=("eu", "uk", "us", "us-landlords"))
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    acquire(args.region, args.output)


if __name__ == "__main__":
    main()
