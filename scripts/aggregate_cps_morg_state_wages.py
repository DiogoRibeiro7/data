#!/usr/bin/env python3
"""Aggregate the NBER CPS outgoing-rotation extracts into state-year wage percentiles and union rates.

The NBER Merged Outgoing Rotation Group (MORG) extracts hold, for every month since 1979, the
quarter of the CPS sample asked about usual weekly earnings and hours. The annual Stata files are
downloaded on a GitHub runner (``.github/workflows/build-cps-morg-state-wages.yml``), checked against
the sizes and SHA-256 pinned in ``external/nber-cps-morg/capture-2026-12-30/inventory.json`` and
reduced to aggregate tables. No row per person is written.

Hourly wage. Workers paid by the hour (``paidhre == 1``) with a positive hourly rate keep that rate
(``earnhre``; NBER stores it in cents in some years, which is detected per year from its median and
recorded in the profile). Everybody else with positive usual weekly earnings and positive usual
weekly hours gets ``earnwke / uhourse``. Weekly earnings at the year's top code are counted, and
their share is reported, so that upper percentiles can be judged. All amounts are nominal dollars.

Weights. The earnings weight ``earnwt``. Percentiles are weighted with the inverted empirical
distribution: the smallest wage whose cumulative weight share reaches the percentile.

State. FIPS codes. Files with ``stfips`` use it. Files with only the Census Bureau's two-digit
``state`` code are mapped with ``CENSUS_TO_FIPS`` (the CPS state codes in the Census Bureau's
technical documentation).

Union. From 1983, when the questions start: ``unionmme == 1`` is a member, and a member or
``unioncov == 1`` is covered by a contract. Rates are weighted shares of wage and salary workers in
the outgoing rotation with a valid wage.

    python scripts/aggregate_cps_morg_state_wages.py --print-urls
    python scripts/aggregate_cps_morg_state_wages.py --check-files DIR --inventory INV --observed OUT
    python scripts/aggregate_cps_morg_state_wages.py --input-dir DIR --output-dir OUT [--compare STORED]
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

VERSION = "1.0 (2026-12-30)"
BASE = "https://data.nber.org/morg/annual/{name}"
FIRST, LAST = 1979, 2025
UNION_FROM = 1983
PERCENTILES = tuple(range(5, 100, 5))
CHUNK = 1 << 20

# CPS state codes (Census Bureau divisions) to FIPS.
CENSUS_TO_FIPS: dict[int, int] = {
    11: 23, 12: 33, 13: 50, 14: 25, 15: 44, 16: 9,
    21: 36, 22: 34, 23: 42,
    31: 39, 32: 18, 33: 17, 34: 26, 35: 55,
    41: 27, 42: 19, 43: 29, 44: 38, 45: 46, 46: 31, 47: 20,
    51: 10, 52: 24, 53: 11, 54: 51, 55: 54, 56: 37, 57: 45, 58: 13, 59: 12,
    61: 21, 62: 47, 63: 1, 64: 28,
    71: 5, 72: 22, 73: 40, 74: 48,
    81: 30, 82: 16, 83: 56, 84: 8, 85: 35, 86: 4, 87: 49, 88: 32,
    91: 53, 92: 41, 93: 6, 94: 2, 95: 15,
}  # fmt: skip
FIPS_TO_USPS: dict[int, str] = {
    1: "AL", 2: "AK", 4: "AZ", 5: "AR", 6: "CA", 8: "CO", 9: "CT", 10: "DE", 11: "DC", 12: "FL",
    13: "GA", 15: "HI", 16: "ID", 17: "IL", 18: "IN", 19: "IA", 20: "KS", 21: "KY", 22: "LA",
    23: "ME", 24: "MD", 25: "MA", 26: "MI", 27: "MN", 28: "MS", 29: "MO", 30: "MT", 31: "NE",
    32: "NV", 33: "NH", 34: "NJ", 35: "NM", 36: "NY", 37: "NC", 38: "ND", 39: "OH", 40: "OK",
    41: "OR", 42: "PA", 44: "RI", 45: "SC", 46: "SD", 47: "TN", 48: "TX", 49: "UT", 50: "VT",
    51: "VA", 53: "WA", 54: "WV", 55: "WI", 56: "WY",
}  # fmt: skip

# Accepted spellings, first match wins.
NAMES: dict[str, tuple[str, ...]] = {
    "weight": ("earnwt",),
    "paidhre": ("paidhre",),
    "earnhre": ("earnhre",),
    "earnwke": ("earnwke",),
    "uhourse": ("uhourse",),
    "stfips": ("stfips",),
    "state": ("state",),
    "unionmme": ("unionmme",),
    "unioncov": ("unioncov",),
}
REQUIRED = ("weight", "paidhre", "earnhre", "earnwke", "uhourse")

WAGE_HEADER = ("year", "statefips", "state", "records", "weight_sum", "mean", *(f"p{p:02d}" for p in PERCENTILES), "share_weekly_topcoded")
UNION_HEADER = ("year", "statefips", "state", "records", "member_rate", "coverage_rate")
OUTPUTS = ("state_year_wages.csv", "us_year_wages.csv", "state_year_union.csv", "cps_morg_profile.json")


class BuildError(RuntimeError):
    """A file does not have what the aggregation needs."""


def file_name(year: int) -> str:
    return f"morg{year % 100:02d}.dta"


def urls() -> list[tuple[str, str]]:
    return [(file_name(y), BASE.format(name=file_name(y))) for y in range(FIRST, LAST + 1)]


def digests(path: Path) -> dict[str, Any]:
    h = hashlib.sha256()
    size = 0
    with path.open("rb") as f:
        while chunk := f.read(CHUNK):
            h.update(chunk)
            size += len(chunk)
    return {"name": path.name, "bytes": size, "sha256": h.hexdigest()}


def check_files(directory: Path, inventory: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Digest every inventory file; pinned sizes and hashes must match, null pins are recorded."""
    observed, problems = [], []
    for entry in inventory["files"]:
        path = directory / entry["name"]
        if not path.exists():
            problems.append(f"{entry['name']}: missing")
            continue
        seen = digests(path)
        for key in ("bytes", "sha256"):
            if entry.get(key) is not None and entry[key] != seen[key]:
                problems.append(f"{entry['name']}: {key} {seen[key]} != pinned {entry[key]}")
        observed.append(seen)
    if problems:
        raise BuildError("; ".join(problems))
    return observed


def resolve(columns: Iterable[str]) -> dict[str, str]:
    lower = {c.lower(): c for c in columns}
    out = {}
    for key, spellings in NAMES.items():
        for s in spellings:
            if s in lower:
                out[key] = lower[s]
                break
    return out


def stata_columns(path: Path) -> list[str]:
    with pd.read_stata(path, iterator=True) as reader:
        return list(reader.variable_labels().keys())


def weighted_quantiles(values: np.ndarray, weights: np.ndarray, qs: Sequence[float]) -> list[float]:
    """Smallest value whose cumulative weight share reaches each q (inverted empirical CDF)."""
    order = np.argsort(values, kind="mergesort")
    v, w = values[order], weights[order]
    cum = np.cumsum(w)
    total = cum[-1]
    idx = np.searchsorted(cum, np.asarray(qs) * total - 1e-9 * total, side="left")
    return [float(v[min(i, len(v) - 1)]) for i in idx]


@dataclass
class YearData:
    frame: pd.DataFrame
    profile: dict[str, Any]


def state_fips(raw: pd.DataFrame, cols: Mapping[str, str], year: int) -> tuple[pd.Series, str]:
    if "stfips" in cols:
        fips = pd.to_numeric(raw[cols["stfips"]], errors="coerce")
        source = "stfips"
    elif "state" in cols:
        code = pd.to_numeric(raw[cols["state"]], errors="coerce")
        unknown = sorted(set(code.dropna().astype(int)) - set(CENSUS_TO_FIPS))
        if unknown:
            raise BuildError(f"{year}: state codes not in the Census crosswalk: {unknown[:10]}")
        fips = code.map(CENSUS_TO_FIPS)
        source = "state (Census code mapped to FIPS)"
    else:
        raise BuildError(f"{year}: neither stfips nor state")
    bad = sorted(set(fips.dropna().astype(int)) - set(FIPS_TO_USPS))
    if bad:
        raise BuildError(f"{year}: FIPS codes outside the 50 states and DC: {bad[:10]}")
    return fips, source


def read_year(path: Path, year: int) -> YearData:
    available = stata_columns(path)
    cols = resolve(available)
    missing = [k for k in REQUIRED if k not in cols]
    if missing:
        raise BuildError(f"{path.name}: missing {missing}; columns are {sorted(available)}")
    wanted = sorted({cols[k] for k in cols})
    raw = pd.read_stata(path, columns=wanted, convert_categoricals=False, preserve_dtypes=False)
    fips, state_source = state_fips(raw, cols, year)
    num = {k: pd.to_numeric(raw[c], errors="coerce") for k, c in cols.items()}

    hourly = (num["paidhre"] == 1) & (num["earnhre"] > 0)
    rate = num["earnhre"].where(hourly)
    median_rate = float(rate.median()) if hourly.any() else float("nan")
    cents = bool(median_rate > 100)
    if cents:
        rate = rate / 100.0
    weekly_ok = (~hourly) & (num["earnwke"] > 0) & (num["uhourse"] > 0)
    wage = rate.where(hourly, (num["earnwke"] / num["uhourse"]).where(weekly_ok))
    top = float(num["earnwke"].max())
    at_top = (num["earnwke"] >= top) & weekly_ok

    frame = pd.DataFrame({"statefips": fips, "wage": wage, "weight": num["weight"], "at_top": at_top})
    if year >= UNION_FROM and "unionmme" in cols:
        member = num["unionmme"] == 1
        covered = member | (num.get("unioncov", pd.Series(np.nan, index=raw.index)) == 1)
        answered = num["unionmme"].isin([1, 2])
        frame["member"] = member.where(answered)
        frame["covered"] = covered.where(answered)
    keep = frame["wage"].gt(0) & frame["weight"].gt(0) & frame["statefips"].notna()
    profile = {
        "file": path.name,
        "columns_used": {k: cols[k] for k in sorted(cols)},
        "state_source": state_source,
        "earnhre_median_raw": round(median_rate, 4) if median_rate == median_rate else None,
        "earnhre_in_cents": cents,
        "earnwke_top_value": round(top, 2),
        "records_read": int(len(raw)),
        "records_with_wage": int(keep.sum()),
        "union_available": "member" in frame,
    }
    return YearData(frame=frame.loc[keep].reset_index(drop=True), profile=profile)


def wage_row(year: int, fips: int, label: str, g: pd.DataFrame) -> list[str]:
    w, v = g["weight"].to_numpy(float), g["wage"].to_numpy(float)
    qs = weighted_quantiles(v, w, [p / 100 for p in PERCENTILES])
    mean = float(np.average(v, weights=w))
    top = float(np.average(g["at_top"].to_numpy(float), weights=w))
    return [str(year), str(fips), label, str(len(g)), f"{w.sum():.2f}", f"{mean:.4f}", *(f"{q:.4f}" for q in qs), f"{top:.4f}"]


def union_row(year: int, fips: int, label: str, g: pd.DataFrame) -> list[str] | None:
    g = g.dropna(subset=["member"])
    if g.empty:
        return None
    w = g["weight"].to_numpy(float)
    member = float(np.average(g["member"].to_numpy(float), weights=w))
    covered = float(np.average(g["covered"].to_numpy(float), weights=w))
    return [str(year), str(fips), label, str(len(g)), f"{member:.4f}", f"{covered:.4f}"]


def write_csv(path: Path, header: Sequence[str], rows: Iterable[Sequence[str]]) -> int:
    n = 0
    with path.open("w", newline="", encoding="utf-8") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(header)
        for row in rows:
            out.writerow(row)
            n += 1
    return n


def build(input_dir: Path, output_dir: Path, years: Sequence[int] | None = None) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    state_rows: list[list[str]] = []
    us_rows: list[list[str]] = []
    union_rows: list[list[str]] = []
    profiles = []
    for year in years or range(FIRST, LAST + 1):
        data = read_year(input_dir / file_name(year), year)
        profiles.append({"year": year, **data.profile})
        f = data.frame
        us_rows.append(wage_row(year, 0, "US", f))
        for fips, g in f.groupby(f["statefips"].astype(int), sort=True):
            state_rows.append(wage_row(year, fips, FIPS_TO_USPS[fips], g))
            if "member" in f:
                row = union_row(year, fips, FIPS_TO_USPS[fips], g)
                if row:
                    union_rows.append(row)
    counts = {
        "state_year_wages.csv": write_csv(output_dir / "state_year_wages.csv", WAGE_HEADER, state_rows),
        "us_year_wages.csv": write_csv(output_dir / "us_year_wages.csv", WAGE_HEADER, us_rows),
        "state_year_union.csv": write_csv(output_dir / "state_year_union.csv", UNION_HEADER, union_rows),
    }
    profile = {"version": VERSION, "rows": counts, "years": profiles}
    (output_dir / "cps_morg_profile.json").write_text(json.dumps(profile, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return profile


def compare(built: Path, stored: Path) -> list[str]:
    if not stored.exists():
        return []
    problems = []
    for name in OUTPUTS:
        a, b = built / name, stored / name
        if not b.exists() or a.read_bytes() != b.read_bytes():
            problems.append(name)
    return problems


def fail(message: str) -> int:
    prefix = "::error::" if os.environ.get("GITHUB_ACTIONS") else ""
    print(f"{prefix}{message}", file=sys.stderr)
    return 1


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--print-urls", action="store_true")
    parser.add_argument("--check-files", type=Path)
    parser.add_argument("--inventory", type=Path)
    parser.add_argument("--observed", type=Path)
    parser.add_argument("--input-dir", type=Path)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--compare", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.print_urls:
            for name, url in urls():
                print(name, url)
            return 0
        if args.check_files:
            inventory = json.loads(args.inventory.read_text())
            observed = check_files(args.check_files, inventory)
            args.observed.write_text(json.dumps({"files": observed}, indent=2, sort_keys=True) + "\n")
            return 0
        if args.input_dir and args.output_dir:
            profile = build(args.input_dir, args.output_dir)
            print(json.dumps(profile["rows"]))
            if args.compare:
                differ = compare(args.output_dir, args.compare)
                if differ:
                    return fail(f"built files differ from the stored ones: {differ}")
            return 0
    except BuildError as exc:
        return fail(str(exc))
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
