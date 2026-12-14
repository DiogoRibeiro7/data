"""Verify the pinned Realtime Inequality snapshot and profile aggregate JSON.

Only structural diagnostics and file identities are written. Source observations
remain in memory (or in the caller's private restored directory).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from collections.abc import Iterable
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "acquisitions/contracts/realtime-inequality-us-wealth.json"
ORIGIN = "https://pub-718b8afebf4a450498e2111e3bbf4901.r2.dev/temp_data/"
NAMES = {
    "raw/online-database.json",
    "raw/online-database-popul-deflator.json",
    "raw/metadata.json",
}
REQUIRED = {"year", "month", "unit", "group", "wealth"}
FIRST = (1976, 1)
LAST = (2026, 9)
MAX_BYTES = 48 * 1024 * 1024
MAX_FIELDS = 100
MONTHS = {
    (year, month)
    for year in range(FIRST[0], LAST[0] + 1)
    for month in range(1, 13)
    if FIRST <= (year, month) <= LAST
}


class RejectRedirects(HTTPRedirectHandler):
    """Do not follow an unreviewed route for a pinned source."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("Unexpected redirect from pinned source")


def unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Fail on duplicate JSON keys rather than silently dropping values."""
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON object key")
        result[key] = value
    return result


def reject_constant(value: str) -> Any:
    raise ValueError("Non-standard JSON numeric constant")


def read_pinned(item: dict[str, Any], source_dir: Path | None = None) -> bytes:
    """Read only the expected bytes and reject changed source identities."""
    path = item["path"]
    if path not in NAMES or item["url"] != ORIGIN + Path(path).name:
        raise ValueError("Unexpected source path or URL")
    size = item["bytes"]
    digest = item["sha256"]
    if type(size) is not int or not 0 < size <= MAX_BYTES:
        raise ValueError("Invalid byte budget")
    if not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest):
        raise ValueError("Invalid SHA-256 pin")
    if source_dir is None:
        request = Request(item["url"], headers={"User-Agent": "data-registry-source-review/1.0"})
        with build_opener(RejectRedirects()).open(request, timeout=90) as response:
            raw = response.read(size + 1)
    else:
        with (source_dir / path).open("rb") as stream:
            raw = stream.read(size + 1)
    if len(raw) != size or hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"{path}: bytes differ from pinned contract")
    return raw


def shape(value: Any, depth: int = 0) -> dict[str, Any]:
    """Describe bounded nested structure without emitting scalar observations."""
    kind = type(value).__name__
    if isinstance(value, dict):
        keys = sorted(value)
        result: dict[str, Any] = {
            "type": "object",
            "key_count": len(keys),
            "keys": [key[:100] for key in keys[:MAX_FIELDS]],
        }
        if depth < 3 and len(keys) <= MAX_FIELDS:
            result["fields"] = {key[:100]: shape(value[key], depth + 1) for key in keys}
        return result
    if isinstance(value, list):
        result = {
            "type": "array",
            "length": len(value),
            "element_types": sorted({type(item).__name__ for item in value}),
        }
        if depth < 3 and value:
            result["first_element_shape"] = shape(value[0], depth + 1)
            if isinstance(value[0], list):
                result["array_widths"] = sorted({len(row) for row in value if isinstance(row, list)})[:MAX_FIELDS]
        return result
    return {"type": kind}


def table(payload: Any) -> tuple[str, Iterable[dict[str, Any]]] | None:
    """Recognize common explicit tabular encodings; do not infer missing headers."""
    data = payload.get("data") if isinstance(payload, dict) else payload
    if isinstance(data, list) and data and isinstance(data[0], dict):
        return "records", (row for row in data)
    if isinstance(payload, dict) and isinstance(payload.get("columns"), list) and isinstance(data, list):
        columns = payload["columns"]
        if (
            columns and all(isinstance(c, str) for c in columns)
            and len(columns) == len(set(columns))
            and all(isinstance(row, list) and len(row) == len(columns) for row in data)
        ):
            return "split", (dict(zip(columns, row, strict=True)) for row in data)
    if isinstance(data, dict) and REQUIRED <= data.keys() and all(isinstance(col, list) for col in data.values()):
        lengths = {len(col) for col in data.values()}
        if len(lengths) == 1:
            return "columns", (
                dict(zip(data.keys(), row, strict=True))
                for row in zip(*data.values(), strict=True)
            )
    return None


def integer(value: Any) -> int:
    if type(value) is int:
        return value
    if isinstance(value, str) and re.fullmatch(r"[0-9]+", value):
        return int(value)
    raise ValueError("Expected integer")


def numeric(value: Any) -> bool:
    """Net wealth may be negative; check finiteness, not positivity."""
    if type(value) in (int, float):
        return math.isfinite(value)
    return False


def month_label(period: tuple[int, int]) -> str:
    return f"{period[0]:04d}-{period[1]:02d}"


def coverage(payload: Any) -> dict[str, Any]:
    """Check candidate wealth grain, without asserting unverified economic semantics."""
    candidate = table(payload)
    if candidate is None:
        return {"status": "schema-mapping-required"}
    encoding, records = candidate
    rows = 0
    fields: Counter[str] = Counter()
    problems: Counter[str] = Counter()
    keys: set[tuple[int, int, str, str]] = set()
    periods: set[tuple[int, int]] = set()
    valid_by_group: dict[tuple[str, str], set[tuple[int, int]]] = defaultdict(set)
    units: set[str] = set()
    groups: set[str] = set()
    recognized = 0
    for row in records:
        rows += 1
        if not isinstance(row, dict):
            problems["non_object_rows"] += 1
            continue
        fields.update(row.keys())
        if not REQUIRED <= row.keys():
            problems["missing_required_fields"] += 1
            continue
        recognized += 1
        try:
            year, month = integer(row["year"]), integer(row["month"])
            if not (1900 <= year <= 2100 and 1 <= month <= 12):
                raise ValueError("Invalid date")
        except ValueError:
            problems["invalid_periods"] += 1
            continue
        unit, group = row["unit"], row["group"]
        if not all(isinstance(v, str) and 0 < len(v) <= 100 for v in (unit, group)):
            problems["invalid_group_or_unit"] += 1
            continue
        period = (year, month)
        key = (year, month, unit, group)
        if key in keys:
            problems["duplicate_candidate_keys"] += 1
        keys.add(key)
        periods.add(period)
        units.add(unit)
        groups.add(group)
        if row["wealth"] is None:
            problems["missing_wealth"] += 1
        elif not numeric(row["wealth"]):
            problems["non_numeric_wealth"] += 1
        else:
            valid_by_group[(unit, group)].add(period)
    result: dict[str, Any] = {
        "status": "schema-mapping-required",
        "encoding": encoding,
        "rows": rows,
        "fields": dict(sorted(fields.items())[:MAX_FIELDS]),
        "recognized_wealth_rows": recognized,
        "diagnostics": dict(sorted(problems.items())),
    }
    if not recognized:
        return result
    # Compare complete monthly coverage for total and top 0.01% separately by unit.
    matched = []
    for unit in sorted(units):
        total = set().union(*(p for (u, g), p in valid_by_group.items() if u == unit and g.casefold() == "total"))
        top = set().union(*(p for (u, g), p in valid_by_group.items() if u == unit and g.casefold() == "top 0.01%"))
        matched.append({
            "unit": unit,
            "total_valid_months": len(total & MONTHS),
            "top_001_valid_months": len(top & MONTHS),
            "paired_valid_months": len(total & top & MONTHS),
            "missing_paired_months": len(MONTHS - (total & top)),
        })
    result.update({
        "status": "candidate-grain-profiled",
        "first_month": month_label(min(periods)) if periods else None,
        "last_month": month_label(max(periods)) if periods else None,
        "months_outside_expected_range": len(periods - MONTHS),
        "expected_months": len(MONTHS),
        "distinct_months": len(periods),
        "group_labels": sorted(groups)[:MAX_FIELDS],
        "unit_labels": sorted(units)[:MAX_FIELDS],
        "candidate_key": ["year", "month", "unit", "group"],
        "paired_coverage": matched[:MAX_FIELDS],
        "economic_semantics_verified": False,
    })
    return result


def inspect(contract: dict[str, Any], source_dir: Path | None = None) -> dict[str, Any]:
    """Produce metadata-only evidence for all three verified files."""
    if contract.get("dataset") != "realtime-inequality-us-wealth":
        raise ValueError("Unexpected dataset contract")
    items = contract["files"]
    if len(items) != len(NAMES) or {item["path"] for item in items} != NAMES:
        raise ValueError("Unexpected file inventory")
    files: dict[str, Any] = {}
    for item in items:
        raw = read_pinned(item, source_dir)
        payload = json.loads(raw, object_pairs_hook=unique_object, parse_constant=reject_constant)
        details: dict[str, Any] = {
            "sha256": item["sha256"], "bytes": len(raw), "shape": shape(payload),
        }
        if item["path"] == "raw/online-database.json":
            details["coverage"] = coverage(payload)
        if item["path"] == "raw/metadata.json" and isinstance(payload, dict):
            # Dates are release metadata, not wealth observations.
            dates = {}
            for name in ("data_reference_date", "generated_at"):
                value = payload.get(name)
                if isinstance(value, str) and re.fullmatch(r"[0-9TtZz: .+\-]{4,40}", value):
                    dates[name] = value
            details["release_dates"] = dates
        files[item["path"]] = details
    return {
        "schema_version": 1,
        "purpose": "pinned-json-structural-review",
        "dataset": contract["dataset"],
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
        "source": "private-restore" if source_dir else "pinned-upstream",
        "identity_verified": True,
        "economic_semantics_verified": False,
        "canonical_approval": False,
        "files": files,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, help="Private restored directory containing raw/")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    try:
        report = inspect(json.loads(CONTRACT.read_text(encoding="utf-8")), args.source_dir)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        # Never output arbitrary source content or JSON parser excerpts.
        report = {"identity_verified": False, "error_type": type(exc).__name__}
    (args.output / "receipt.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("Pinned file identity and structural review:", "complete" if report["identity_verified"] else "failed")
    return 0 if report["identity_verified"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
