"""Build calendar-year 2024 CE Interview estimates for UCC 620926.

All respondent-level records are processed only in memory. Publish only
income-band and all-consumer-unit aggregates, plus an archive inventory.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Iterator

YEAR = 2024
UCC = "620926"
WEIGHTS = ["FINLWT21", *[f"WTREP{i:02d}" for i in range(1, 45)]]
URLS = {f"intrvw{year}.zip": f"https://www.bls.gov/cex/pumd/data/comma/intrvw{year}.zip" for year in (23, 24)}
BANDS = ["nonpositive", "0_to_24999", "25000_to_49999", "50000_to_99999", "100000_plus", "missing", "all"]


def number(value: str) -> Decimal:
    """Parse a finite numeric field; do not silently replace missing values by zero."""
    result = Decimal(value.strip())
    if not result.is_finite():
        raise ValueError("Nonfinite numeric field")
    return result


def months_in_scope(year: int, month: int) -> int:
    """Number of preceding three reference months in calendar 2024."""
    if not 1 <= month <= 12:
        raise ValueError("Invalid interview month")
    serial = year * 12 + month - 1
    return sum((serial - lag) // 12 == YEAR for lag in (1, 2, 3))


def band(income: Decimal | None) -> str:
    """Income before tax (mean imputed FMLI measure), nominal dollars."""
    if income is None:
        return "missing"
    if income <= 0:
        return "nonpositive"
    if income < 25000:
        return "0_to_24999"
    if income < 50000:
        return "25000_to_49999"
    if income < 100000:
        return "50000_to_99999"
    return "100000_plus"


def read_rows(archive: zipfile.ZipFile, member: str, required: set[str]) -> Iterator[dict[str, str]]:
    """Read only a named CSV member and require the precise documented columns."""
    with archive.open(member) as binary, io.TextIOWrapper(binary, encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames is None:
            raise ValueError(f"No header: {member}")
        reader.fieldnames = [name.strip().upper() for name in reader.fieldnames]
        if len(set(reader.fieldnames)) != len(reader.fieldnames) or not required <= set(reader.fieldnames):
            raise ValueError(f"Missing columns in {member}: {required - set(reader.fieldnames)}")
        yield from reader


@dataclass
class Interview:
    months: int
    income: Decimal | None
    weights: list[Decimal]
    expense: Decimal = Decimal(0)
    records: int = 0


def quarter_members(archives: dict[str, zipfile.ZipFile]) -> dict[str, tuple[str, str, str]]:
    """Prefer a complete pair from the 2024 release, else the 2023 Q1 carryover."""
    selected: dict[str, tuple[str, str, str]] = {}
    for quarter in ("241", "242", "243", "244", "251"):
        for release in ("intrvw24.zip", "intrvw23.zip"):
            archive = archives[release]
            candidates: dict[tuple[str, str], str] = {}
            for name in archive.namelist():
                match = re.fullmatch(r"(fmli|mtbi)" + quarter + r"(x?)\.csv", Path(name).name.lower())
                if match:
                    key = match[1], match[2]
                    if key in candidates:
                        raise ValueError(f"Duplicate quarter member: {release}, {key}")
                    candidates[key] = name
            for suffix in ("x", ""):
                if ("fmli", suffix) in candidates and ("mtbi", suffix) in candidates:
                    selected[quarter] = (release, candidates["fmli", suffix], candidates["mtbi", suffix])
                    break
            if quarter in selected:
                break
        if quarter not in selected:
            raise ValueError(f"Missing matched FMLI/MTBI quarter {quarter}")
    return selected


def load_quarter(archive: zipfile.ZipFile, f_member: str, m_member: str,
                 quarter: str) -> tuple[list[Interview], dict[str, int]]:
    """Left join calendar-year expenses onto all in-scope interviewed CUs."""
    families: dict[str, Interview] = {}
    all_ids: set[str] = set()
    counts: Counter[str] = Counter()
    for row in read_rows(archive, f_member, {"NEWID", "QINTRVYR", "QINTRVMO", "FINCBTXM", *WEIGHTS}):
        identifier = row["NEWID"].strip()
        if not identifier or identifier in all_ids:
            raise ValueError("Missing or repeated FMLI NEWID")
        all_ids.add(identifier)
        year, month = int(row["QINTRVYR"]), int(row["QINTRVMO"])
        if f"{year % 100:02d}{(month - 1)//3 + 1}" != quarter:
            raise ValueError(f"Interview outside selected quarter: {quarter}")
        scope = months_in_scope(year, month)
        if not scope:
            counts["out_of_scope_interviews"] += 1
            continue
        income = number(row["FINCBTXM"]) if row["FINCBTXM"].strip() else None
        weights = [number(row[name]) for name in WEIGHTS]
        if weights[0] <= 0 or any(weight < 0 for weight in weights):
            raise ValueError("Invalid final or replicate weight")
        families[identifier] = Interview(scope, income, weights)
    counts["in_scope_interviews"] = len(families)
    for row in read_rows(archive, m_member, {"NEWID", "UCC", "REF_MO", "REF_YR", "COST"}):
        if row["UCC"].strip() != UCC:
            continue
        counts["ucc_rows_all_reference_years"] += 1
        identifier = row["NEWID"].strip()
        if identifier not in all_ids:
            raise ValueError("Qualifying MTBI row has no matching FMLI interview")
        if int(row["REF_YR"]) != YEAR:
            continue
        if identifier not in families or not 1 <= int(row["REF_MO"]) <= 12:
            raise ValueError("Calendar-year expenditure outside eligible interview")
        value = number(row["COST"])
        families[identifier].expense += value
        families[identifier].records += 1
        counts["ucc_rows_2024"] += 1
        if value < 0:
            counts["negative_cost_rows"] += 1
    counts["positive_net_expense_interviews"] = sum(f.expense > 0 for f in families.values())
    counts["reporting_interviews"] = sum(f.records > 0 for f in families.values())
    return list(families.values()), dict(counts)


def aggregate(interviews: list[Interview]) -> list[dict[str, str | int]]:
    """Create sufficient statistics for main and 44 replicate estimates.

    Population = sum(weight * months/12), expenditure = sum(weight * cost),
    income = sum(weight * months/12 * annual income). The numerator uses
    actual in-scope monthly expenses, not another annualization factor.
    """
    groups: dict[str, list[Interview]] = defaultdict(list)
    for interview in interviews:
        groups[band(interview.income)].append(interview)
        groups["all"].append(interview)
    output: list[dict[str, str | int]] = []
    for group in BANDS:
        records = groups[group]
        positive = sum(f.expense > 0 for f in records)
        reporters = sum(f.records > 0 for f in records)
        # Suppress small cells entirely; do not publish their individual amounts or counts.
        if len(records) < 30 or positive < 10:
            output.append({"income_band": group, "weight": "suppressed"})
            continue
        for index, name in enumerate(WEIGHTS):
            population = sum((f.weights[index] * f.months / 12 for f in records), Decimal(0))
            expenditures = sum((f.weights[index] * f.expense for f in records), Decimal(0))
            known_income_pop = sum((f.weights[index] * f.months / 12 for f in records if f.income is not None), Decimal(0))
            income = sum((f.weights[index] * f.months / 12 * f.income for f in records if f.income is not None), Decimal(0))
            reporting_pop = sum((f.weights[index] * f.months / 12 for f in records if f.records), Decimal(0))
            output.append({
                "income_band": group, "weight": name, "interview_count": len(records),
                "positive_net_interviews": positive, "reporting_interviews": reporters,
                "cu_population": str(population.quantize(Decimal("0.000001"))),
                "weighted_2024_expenditure_usd": str(expenditures.quantize(Decimal("0.000001"))),
                "known_income_cu_population": str(known_income_pop.quantize(Decimal("0.000001"))),
                "weighted_annual_income_usd": str(income.quantize(Decimal("0.000001"))),
                "reporting_interview_population": str(reporting_pop.quantize(Decimal("0.000001"))),
            })
    return output


def build(input_dir: Path, output_dir: Path, pin: Path | None = None) -> None:
    """Verify source hashes where already pinned; record schema and coverage audit."""
    inventory = {name: {"url": url, "bytes": (input_dir / name).stat().st_size,
                        "sha256": hashlib.sha256((input_dir / name).read_bytes()).hexdigest()}
                 for name, url in URLS.items()}
    if pin and pin.exists() and json.loads(pin.read_text())["archives"] != inventory:
        raise ValueError("BLS input identity changed")
    archives = {name: zipfile.ZipFile(input_dir / name) for name in URLS}
    try:
        selected = quarter_members(archives)
        all_interviews: list[Interview] = []
        audit = {}
        for quarter, (release, fmli, mtbi) in selected.items():
            interviews, counts = load_quarter(archives[release], fmli, mtbi, quarter)
            if not counts.get("ucc_rows_2024"):
                raise ValueError(f"No in-scope UCC {UCC} records in {quarter}")
            all_interviews.extend(interviews)
            audit[quarter] = {"archive": release, "fmli": fmli, "mtbi": mtbi, **counts}
    finally:
        for archive in archives.values():
            archive.close()
    output_dir.mkdir(parents=True, exist_ok=True)
    records = aggregate(all_interviews)
    fieldnames = ["income_band", "weight", "interview_count", "positive_net_interviews", "reporting_interviews",
                  "cu_population", "weighted_2024_expenditure_usd", "known_income_cu_population",
                  "weighted_annual_income_usd", "reporting_interview_population"]
    if not any(row["income_band"] == "all" and row["weight"] == "FINLWT21" for row in records):
        raise ValueError("Insufficient national coverage")
    with (output_dir / "income_band_sufficient_statistics.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
    (output_dir / "source_audit.json").write_text(json.dumps({
        "calendar_year": YEAR, "ucc": UCC, "archives": inventory, "quarters": audit,
        "method": "Interview survey only; 2024 reference months; FINCBTXM; BLS scope-adjusted CU weights; no raw records",
        "suppression_rule": "fewer than 30 interviews or fewer than 10 positive net expenditure interviews",
    }, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--pin", type=Path)
    args = parser.parse_args()
    build(args.input_dir, args.output_dir, args.pin)
