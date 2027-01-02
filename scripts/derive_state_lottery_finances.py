"""Normalize the pinned Census state-lottery fiscal accounts without changing amounts."""
from __future__ import annotations

import argparse
import csv
import hashlib
import zipfile
from collections import defaultdict
from pathlib import Path

SHA256 = "1dd233bd59614241e86e663046e1f89492547dd7e1f5e5ac49f8a45e3a4ce218"
CODES = {"Z51": "ticket_sales", "Z52": "prizes", "Z53": "administration", "Z54": "published_proceeds"}
STATES = set("01 02 04 05 06 08 09 10 12 13 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 44 45 46 47 48 49 50 51 53 54 55 56".split())
FIELDS = ["fiscal_year", "state_fips", "geography", *[f"{name}_usd_thousands" for name in CODES.values()],
          "sales_less_prizes_usd_thousands", "accounting_residual_usd_thousands"]


def normalize(archive: Path, destination: Path) -> list[dict[str, str | int]]:
    """Check the source identity, pivot the four codes and reconcile national totals."""
    if hashlib.sha256(archive.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Unexpected Census archive hash")
    observations: dict[tuple[int, str], dict[str, int]] = defaultdict(dict)
    labels: dict[str, str] = {}
    with zipfile.ZipFile(archive) as source:
        reader = csv.DictReader(source.read("GS00STATEFIN02.dat").decode("utf-8").splitlines(), delimiter="|")
        for row in reader:
            year, state, code = int(row["#YEAR"]), row["ST"], row["ITEM_CODE"]
            if (year not in range(2012, 2025) or state not in STATES | {"00"}
                or row["GOVTYPE"] != "002" or row["GEOTYPE"] != ("01" if state == "00" else "02")
                or code not in CODES or row["AGG_DESC"] != f"SF049{int(code[-1]) - 1}"
                or row["AMOUNT_F"] or row["GEO_ID_F"]):
                raise ValueError("Unexpected geography, code, year, government type or flag")
            key = year, state
            if code in observations[key]:
                raise ValueError(f"Duplicate observation: {key}, {code}")
            amount = int(row["AMOUNT"])
            if amount < 0:
                raise ValueError(f"Negative fiscal amount: {key}, {code}")
            observations[key][code] = amount
            if state in labels and labels[state] != row["GEO_LABEL"]:
                raise ValueError(f"Inconsistent geographic label: {state}")
            labels[state] = row["GEO_LABEL"]
    if set(observations) != {(year, state) for year in range(2012, 2025) for state in STATES | {"00"}}:
        raise ValueError("Incomplete panel")
    for key, amounts in observations.items():
        if set(amounts) != set(CODES):
            raise ValueError(f"Incomplete codes: {key}")
    for year in range(2012, 2025):
        for code in CODES:
            if observations[year, "00"][code] != sum(observations[year, state][code] for state in STATES):
                raise ValueError(f"National reconciliation failed: {year}, {code}")
    result: list[dict[str, str | int]] = []
    for (year, state), values in sorted(observations.items()):
        sales, prizes, admin, proceeds = (values[code] for code in CODES)
        result.append(dict(zip(FIELDS, [year, state, labels[state], sales, prizes, admin, proceeds,
                                         sales - prizes, sales - prizes - admin - proceeds], strict=True)))
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(result)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    rows = normalize(args.archive, args.destination)
    latest = next(row for row in rows if row["fiscal_year"] == 2024 and row["state_fips"] == "00")
    print(f"Normalized {len(rows)} state/national-year records; FY2024 national: {latest}")
