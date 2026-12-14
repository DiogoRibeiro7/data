"""Validate population and wealth accounting in the pinned historical release.

Tests both total-wealth and mean-wealth interpretations against independent
accounting identities. No source observations are exported. The only numerical
wealth outputs are the two annual benchmark summaries for the chart review.
"""

from __future__ import annotations

import argparse
import json
import math
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import fmean
from typing import Any, Literal

try:
    from scripts.inspect_realtime_inequality_snapshot import (
        CONTRACT, MONTHS, NAMES, read_pinned, reject_constant, unique_object,
    )
except ModuleNotFoundError:
    from inspect_realtime_inequality_snapshot import (
        CONTRACT, MONTHS, NAMES, read_pinned, reject_constant, unique_object,
    )

Mode = Literal["aggregate", "mean"]
Period = tuple[int, int]
Row = dict[str, Any]
UNITS: dict[str, str] = {
    "adult_equal_split": "pop_adults",
    "adult_households": "pop_households",
    "working_age_equal_split": "pop_working_age",
}
FRACTIONS: dict[str, float] = {
    "Total": 1.0,
    "Bottom 50%": 0.5,
    "Middle 40%": 0.4,
    "Top 10%": 0.1,
    "Top 10%-1%": 0.09,
    "Top 1%": 0.01,
    "Top 1%-0.1%": 0.009,
    "Top 0.1%": 0.001,
    "Top 0.1%-0.01%": 0.0009,
    "Top 0.01%": 0.0001,
    "Top 0.01%-0.001%": 0.00009,
    "Top 0.001%": 0.00001,
    "Top 0.001%-0.0001%": 0.000009,
    "Top 0.0001%": 0.000001,
    "Top 0.0001%-0.00001%": 0.0000009,
    "Top 0.00001%": 0.0000001,
}
# All partitions are disjoint; never sum overlapping cumulative top shares.
PARTITIONS: dict[str, tuple[str, ...]] = {
    "Total": ("Bottom 50%", "Middle 40%", "Top 10%"),
    "Top 10%": ("Top 10%-1%", "Top 1%"),
    "Top 1%": ("Top 1%-0.1%", "Top 0.1%"),
    "Top 0.1%": ("Top 0.1%-0.01%", "Top 0.01%"),
    "Top 0.01%": ("Top 0.01%-0.001%", "Top 0.001%"),
    "Top 0.001%": ("Top 0.001%-0.0001%", "Top 0.0001%"),
    "Top 0.0001%": ("Top 0.0001%-0.00001%", "Top 0.00001%"),
}
BENCHMARKS = {1978: 2.5, 2025: 12.1}
# Predeclared tolerances: allowance for rounded persons and dollar amounts.
REL_TOL = 1e-6
POP_ABS_TOL = 1.0


def finite(value: Any) -> float:
    """Return a finite numeric value without accepting booleans or strings."""
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError("Non-finite or nonnumeric value")
    return float(value)


def records(payload: Any) -> list[Row]:
    """Require the observed JSON record-array encoding."""
    if (
        not isinstance(payload, dict)
        or set(payload) != {"data"}
        or not isinstance(payload["data"], list)
        or not all(isinstance(row, dict) for row in payload["data"])
    ):
        raise ValueError("Unexpected JSON record encoding")
    return payload["data"]


def period(row: Row) -> Period:
    year, month = row["year"], row["month"]
    if type(year) is not int or type(month) is not int or not 1 <= month <= 12:
        raise ValueError("Invalid calendar key")
    return year, month


def close(left: float, right: float, absolute: float) -> bool:
    return math.isclose(left, right, rel_tol=REL_TOL, abs_tol=absolute)


def aggregate(row: Row, mode: Mode) -> float:
    """Convert a candidate group value into total group wealth."""
    value = finite(row["wealth"])
    return value if mode == "aggregate" else value * finite(row["pop"])


def accounting_matches(rows: dict[str, Row], mode: Mode) -> int:
    """Count matching nested wealth identities, allowing source rounding."""
    passed = 0
    for parent, children in PARTITIONS.items():
        lhs = aggregate(rows[parent], mode)
        rhs = math.fsum(aggregate(rows[child], mode) for child in children)
        involved = (parent, *children)
        # Each published dollar figure may have been rounded by up to one unit.
        rounding = (
            float(len(involved)) if mode == "aggregate"
            else math.fsum(finite(rows[group]["pop"]) for group in involved)
        )
        # Scale by the largest absolute term to support negative bottom wealth.
        scale = max(abs(lhs), math.fsum(abs(aggregate(rows[g], mode)) for g in children))
        if abs(lhs - rhs) <= max(rounding, REL_TOL * scale):
            passed += 1
    return passed


def annual_benchmarks(
    panel: dict[tuple[Period, str], dict[str, Row]], modes: dict[str, Mode]
) -> dict[str, Any]:
    """Compare two complete annual summaries, retaining competing conventions."""
    result: dict[str, Any] = {}
    for unit, mode in sorted(modes.items()):
        annual: dict[str, Any] = {}
        for year, reference in BENCHMARKS.items():
            months = [(year, month) for month in range(1, 13)]
            if not all((p, unit) in panel for p in months):
                continue
            groups = [panel[(p, unit)] for p in months]
            totals = [aggregate(rows["Total"], mode) for rows in groups]
            top = [aggregate(rows["Top 0.01%"], mode) for rows in groups]
            if any(value <= 0 for value in totals):
                continue
            monthly = [100.0 * a / b for a, b in zip(top, totals, strict=True)]
            # Distinct conventions: arithmetic mean, ratio of annual sums, year-end.
            values = {
                "mean_monthly_shares": fmean(monthly),
                "ratio_of_annual_sums": 100.0 * math.fsum(top) / math.fsum(totals),
                "december_share": monthly[-1],
            }
            annual[str(year)] = {
                "months": 12,
                "chart_reference_percent": reference,
                "rounded_percent": {name: round(value, 1) for name, value in values.items()},
                "matches_at_chart_precision": {
                    name: abs(value - reference) < 0.05 for name, value in values.items()
                },
            }
        result[unit] = annual
    return result


def validate(
    main: Any, population: Any, metadata: Any, expected_months: set[Period] = MONTHS,
) -> dict[str, Any]:
    """Verify exact grid and identify wealth semantics using accounting identities."""
    issues: Counter[str] = Counter()
    pop_by_month: dict[Period, Row] = {}
    for row in records(population):
        p = period(row)
        if p in pop_by_month:
            raise ValueError("Duplicate population period")
        if finite(row["deflator"]) <= 0 or any(finite(row[col]) <= 0 for col in UNITS.values()):
            raise ValueError("Nonpositive population or deflator")
        pop_by_month[p] = row
    if set(pop_by_month) != expected_months:
        raise ValueError("Population time grid differs from expected coverage")

    panel: dict[tuple[Period, str], dict[str, Row]] = defaultdict(dict)
    for row in records(main):
        p = period(row)
        unit, group = row["unit"], row["group"]
        if p not in expected_months or unit not in UNITS or group not in FRACTIONS:
            raise ValueError("Unexpected date, unit or group")
        if group in panel[(p, unit)]:
            raise ValueError("Duplicate wealth key")
        finite(row["wealth"])
        if finite(row["pop"]) <= 0 or finite(row["deflator"]) <= 0:
            raise ValueError("Nonpositive group population or deflator")
        panel[(p, unit)][group] = row
    if set(panel) != {(p, unit) for p in expected_months for unit in UNITS}:
        raise ValueError("Incomplete month/unit grid")
    if any(set(rows) != set(FRACTIONS) for rows in panel.values()):
        raise ValueError("Incomplete group grid")

    scores: dict[str, Counter[str]] = {unit: Counter() for unit in UNITS}
    fraction_discrepancies: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    partition_discrepancies: Counter[tuple[str, str]] = Counter()
    for (p, unit), rows in panel.items():
        reference = pop_by_month[p]
        total_pop = finite(rows["Total"]["pop"])
        if not close(total_pop, finite(reference[UNITS[unit]]), POP_ABS_TOL):
            issues["total_population_mismatch"] += 1
        for group, fraction in FRACTIONS.items():
            row = rows[group]
            if not close(finite(row["pop"]), total_pop * fraction, POP_ABS_TOL):
                issues["group_population_fraction_mismatch"] += 1
                fraction_discrepancies[(unit, group)]["months"] += 1
                # Record direction counts without exporting population observations.
                direction = "above_nominal" if finite(row["pop"]) > total_pop * fraction else "below_nominal"
                fraction_discrepancies[(unit, group)][direction] += 1
            if not close(finite(row["deflator"]), finite(reference["deflator"]), 1e-8):
                issues["deflator_mismatch"] += 1
        for parent, children in PARTITIONS.items():
            if not close(
                finite(rows[parent]["pop"]),
                math.fsum(finite(rows[g]["pop"]) for g in children),
                float(1 + len(children)),
            ):
                issues["population_partition_mismatch"] += 1
                partition_discrepancies[(unit, parent)] += 1
        for mode in ("aggregate", "mean"):
            scores[unit][mode] += accounting_matches(rows, mode)
        scores[unit]["identities"] += len(PARTITIONS)
        if finite(rows["Total"]["wealth"]) <= 0:
            issues["nonpositive_total_wealth"] += 1
        if finite(rows["Top 0.01%"]["wealth"]) < 0:
            issues["negative_top_wealth"] += 1

    modes: dict[str, Mode] = {}
    for unit, score in scores.items():
        # Require all identities to hold under one and only one interpretation.
        passing: list[Mode] = [
            mode for mode in ("aggregate", "mean")
            if score[mode] == score["identities"]
        ]
        if len(passing) == 1:
            modes[unit] = passing[0]
    semantics = not issues and len(modes) == len(UNITS)
    if not isinstance(metadata, dict):
        raise ValueError("Invalid release metadata")
    last_year, last_month = max(expected_months)
    expected_reference = f"{last_year:04d}-{last_month:02d}-01"
    release_matches = metadata.get("data_reference_date") == expected_reference
    if not release_matches:
        issues["release_reference_date_mismatch"] += 1
        semantics = False
    # Aggregate wealth ratios do not use group population weights. Keep the
    # strict combined gate intact and distinguish an arithmetic-only result.
    population_only = {"group_population_fraction_mismatch", "population_partition_mismatch"}
    aggregate_share_arithmetic_verified = (
        release_matches
        and len(modes) == len(UNITS)
        and all(mode == "aggregate" for mode in modes.values())
        and set(issues) <= population_only
    )
    population_checks_passed = not any(
        issues[name] for name in (*population_only, "total_population_mismatch")
    )
    benchmark_status = (
        "accounting-checks-passed" if semantics else
        "conditional-publisher-labelled-aggregate-share" if aggregate_share_arithmetic_verified else
        "blocked"
    )
    return {
        "grid": {"months": len(expected_months), "units": len(UNITS),
                 "groups": len(FRACTIONS), "rows": len(panel) * len(FRACTIONS)},
        "tolerances": {"relative": REL_TOL, "population_absolute_persons": POP_ABS_TOL},
        "diagnostics": dict(sorted(issues.items())),
        "wealth_accounting": {unit: dict(counts) for unit, counts in scores.items()},
        "identified_wealth_encoding": modes,
        "release_reference_matches": release_matches,
        "accounting_semantics_verified": semantics,
        "population_checks_passed": population_checks_passed,
        "population_fraction_diagnostics": [
            {"unit": unit, "group": group, **dict(counts)}
            for (unit, group), counts in sorted(fraction_discrepancies.items())
        ],
        "population_partition_diagnostics": [
            {"unit": unit, "parent": parent, "months": count}
            for (unit, parent), count in sorted(partition_discrepancies.items())
        ],
        "aggregate_share_arithmetic_verified": aggregate_share_arithmetic_verified,
        "benchmark_status": benchmark_status,
        "annual_chart_benchmarks": (
            annual_benchmarks(panel, modes) if semantics or aggregate_share_arithmetic_verified else {}
        ),
        "chart_splice_verified": False,
        "canonical_approval": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, help="Private restored folder containing raw/")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    try:
        contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
        items = contract["files"]
        if contract["dataset"] != "realtime-inequality-us-wealth" or len(items) != len(NAMES) or {i["path"] for i in items} != NAMES:
            raise ValueError("Invalid snapshot contract")
        payloads = {
            item["path"]: json.loads(
                read_pinned(item, args.source_dir),
                object_pairs_hook=unique_object, parse_constant=reject_constant,
            )
            for item in items
        }
        receipt = validate(payloads["raw/online-database.json"],
                           payloads["raw/online-database-popul-deflator.json"],
                           payloads["raw/metadata.json"])
        receipt["identity_verified"] = True
        receipt["source_hashes"] = {item["path"]: item["sha256"] for item in items}
        receipt["reviewed_at"] = datetime.now(timezone.utc).isoformat()
        receipt["schema_version"] = 1
        receipt["source"] = "private-restore" if args.source_dir else "pinned-upstream"
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as exc:
        # Do not expose source records or parser excerpts.
        receipt = {"identity_verified": False, "error_type": type(exc).__name__}
    (args.output / "receipt.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("Pinned identity/grid review:", "complete" if receipt["identity_verified"] else "failed")
    print("Accounting semantics verified:", receipt.get("accounting_semantics_verified", False))
    # Accounting ambiguity is an evidence outcome, not a transport failure.
    return 0 if receipt["identity_verified"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
