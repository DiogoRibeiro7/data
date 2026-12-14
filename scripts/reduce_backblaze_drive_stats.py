"""Reduce the Backblaze Drive Stats daily files to one row per drive.

    python scripts/reduce_backblaze_drive_stats.py --print-matrix
    python scripts/reduce_backblaze_drive_stats.py --print-url data_Q1_2024.zip
    python scripts/reduce_backblaze_drive_stats.py --reduce-zip <zip> \
        --inventory external/backblaze-drive-stats/capture-2026-12-14/inventory.json \
        --output-dir <partials>
    python scripts/reduce_backblaze_drive_stats.py --combine <partials> \
        --inventory external/backblaze-drive-stats/capture-2026-12-14/inventory.json \
        --output-dir <built> --compare datasets/backblaze-drive-stats-lifetimes-2026-12-14/derived

Backblaze publishes one CSV per day with one row per drive in its data centres,
from April 2013, in zips of a year (2013 to 2015) or a quarter (from 2016). The
45 zips up to the second quarter of 2026 add up to about 35 GB, more than this
registry or its private mirror can hold, so the registry pins them (external
reference backblaze-drive-stats) without storing them. A GitHub Actions matrix
reduces each zip separately and a last job combines the partial results.

``--reduce-zip`` checks the zip against the pinned inventory when it lists the
zip, otherwise records its size and SHA-256 for review, then reads the daily
files in date order. For each serial number it keeps the first and last day
seen, the number of days, the model (and every model string seen, when it
changed), the last positive capacity, the first day with ``failure`` = 1 and
the number of such rows, and the first and last power-on hours (SMART 9 raw)
with their days. It also counts drives and failures per day.

``--combine`` merges the partial results in date order and writes the drives
split by the year they were first seen, the daily counts and a profile of every
zip. With ``--compare`` it fails unless the written files are byte-identical
to the stored ones, and it then requires every zip to be pinned. Output rows
are sorted and written with LF line endings, so the same zips give the same
bytes. The script uses only the standard library.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import sys
import zipfile
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path
from typing import Any

VERSION = "1.0 (2026-12-14)"
BASE_URL = "https://f001.backblazeb2.com/file/Backblaze-Hard-Drive-Data/"
ZIPS: tuple[str, ...] = (
    "data_2013.zip",
    "data_2014.zip",
    "data_2015.zip",
    *(f"data_Q{q}_{year}.zip" for year in range(2016, 2026) for q in (1, 2, 3, 4)),
    "data_Q1_2026.zip",
    "data_Q2_2026.zip",
)
DAILY_FILE = re.compile(r"^(\d{4}-\d{2}-\d{2})\.csv$")
REQUIRED = ("serial_number", "model", "capacity_bytes", "failure")
POWER_ON = "smart_9_raw"
PARTIAL_FIELDS = (
    "serial_number",
    "model_first",
    "model_last",
    "models_seen",
    "capacity_bytes",
    "first_date",
    "last_date",
    "days_observed",
    "failure_date",
    "failure_rows",
    "poh_first",
    "poh_first_date",
    "poh_last",
    "poh_last_date",
)
OUTPUT_FIELDS = (
    "serial_number",
    "model",
    "models_seen",
    "capacity_bytes",
    "first_date",
    "last_date",
    "days_observed",
    "failure_date",
    "failure_rows",
    "poh_first",
    "poh_first_date",
    "poh_last",
    "poh_last_date",
)
DAILY_FIELDS = ("date", "drives", "failures")
LIFETIMES = "drive_lifetimes_{year}.csv"
DAILY = "daily_counts.csv"
PROFILE = "drive_stats_profile.json"
CHUNK = 1 << 20
MAX_COLUMNS = 2000
MAX_PROFILE_BYTES = 5_000_000

# Positions in the per-drive state list used while reading a zip.
M_FIRST, M_LAST, CAP, FIRST, LAST, DAYS, F_DATE, F_ROWS, P_FIRST, P_FIRST_D, P_LAST, P_LAST_D = range(12)


class PinError(RuntimeError):
    """A zip does not match the pinned inventory."""


def url_for(name: str) -> str:
    if name not in ZIPS:
        raise KeyError(f"{name} is not one of the Backblaze zips this script reduces")
    return BASE_URL + name


def file_digest(path: Path) -> tuple[int, str]:
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as handle:
        while block := handle.read(CHUNK):
            digest.update(block)
            size += len(block)
    return size, digest.hexdigest()


def read_inventory(path: Path | None) -> dict[str, dict[str, Any]]:
    if path is None or not path.exists():
        return {}
    document = json.loads(path.read_text(encoding="utf-8"))
    return {item["name"]: item for item in document["zips"]}


def check_pin(name: str, size: int, sha256: str, inventory: Mapping[str, Mapping[str, Any]]) -> bool:
    """Return True when the zip is pinned and matches, False when it is not pinned."""
    pin = inventory.get(name)
    if pin is None:
        return False
    if pin["bytes"] != size or pin["sha256"] != sha256:
        raise PinError(
            f"{name}: {size} bytes, SHA-256 {sha256}; pinned {pin['bytes']} bytes, {pin['sha256']}"
        )
    return True


def daily_members(archive: zipfile.ZipFile) -> list[tuple[str, zipfile.ZipInfo]]:
    """Daily CSV members in date order, ignoring macOS resource forks and anything else."""
    members = []
    for info in archive.infolist():
        if info.is_dir() or "__MACOSX" in info.filename:
            continue
        base = info.filename.rsplit("/", 1)[-1]
        match = DAILY_FILE.match(base)
        if match:
            members.append((match.group(1), info))
    members.sort(key=lambda item: (item[0], item[1].filename))
    return members


def as_int(raw: bytes | str) -> int | None:
    text = raw.decode("ascii", "replace") if isinstance(raw, bytes) else raw
    text = text.strip()
    if not text:
        return None
    try:
        value = float(text)
    except ValueError:
        return None
    if not math.isfinite(value):
        return None
    return int(value)


@dataclass
class ZipReduction:
    """Per-drive state and counts for one zip."""

    name: str
    drives: dict[bytes, list[Any]] = field(default_factory=dict)
    models: dict[bytes, set[bytes]] = field(default_factory=dict)
    daily: list[tuple[str, int, int]] = field(default_factory=list)
    headers: dict[str, list[str]] = field(default_factory=dict)
    header_days: dict[str, int] = field(default_factory=dict)
    rows: int = 0
    duplicate_rows: int = 0
    skipped: dict[str, int] = field(default_factory=dict)
    duplicate_dates: list[str] = field(default_factory=list)

    def skip(self, reason: str, count: int = 1) -> None:
        self.skipped[reason] = self.skipped.get(reason, 0) + count

    def read_day(self, day: str, lines: list[bytes]) -> None:
        if not lines:
            raise ValueError(f"{self.name} {day}: empty file")
        header_line = lines[0].decode("utf-8-sig").strip()
        columns = [name.strip().lower() for name in header_line.split(",")]
        if len(columns) > MAX_COLUMNS:
            raise ValueError(f"{self.name} {day}: header has {len(columns)} columns")
        key = hashlib.sha256(",".join(columns).encode()).hexdigest()
        self.headers.setdefault(key, columns)
        self.header_days[key] = self.header_days.get(key, 0) + 1
        position = {name: index for index, name in enumerate(columns)}
        missing = [name for name in REQUIRED if name not in position]
        if missing:
            raise ValueError(f"{self.name} {day}: columns missing: {', '.join(missing)}")
        i_serial, i_model, i_cap, i_fail = (position[name] for name in REQUIRED)
        i_poh = position.get(POWER_ON)
        last = max(i_serial, i_model, i_cap, i_fail, -1 if i_poh is None else i_poh)
        today = day.encode()
        drives, models = self.drives, self.models
        seen = failures = 0
        for line in lines[1:]:
            parts = line.split(b",", last + 1)
            if len(parts) <= last:
                if line.strip():
                    self.skip("short_row")
                continue
            serial = parts[i_serial].strip()
            if not serial:
                self.skip("no_serial")
                continue
            self.rows += 1
            model = parts[i_model].strip()
            cap = parts[i_cap].strip()
            if not cap or cap[0] == 45:  # empty or negative ("-1")
                cap = b""
            fail = parts[i_fail].strip() in (b"1", b"1.0")
            poh = b"" if i_poh is None else parts[i_poh].strip()
            state = drives.get(serial)
            if state is None:
                drives[serial] = [
                    model, model, cap, today, today, 1,
                    today if fail else b"", 1 if fail else 0,
                    poh, today if poh else b"", poh, today if poh else b"",
                ]
                seen += 1
            else:
                if state[LAST] == today:
                    self.duplicate_rows += 1
                else:
                    state[LAST] = today
                    state[DAYS] += 1
                    seen += 1
                if model != state[M_LAST]:
                    models.setdefault(serial, {state[M_LAST]}).add(model)
                    state[M_LAST] = model
                if cap:
                    state[CAP] = cap
                if fail:
                    if not state[F_DATE]:
                        state[F_DATE] = today
                    state[F_ROWS] += 1
                if poh:
                    if not state[P_FIRST]:
                        state[P_FIRST], state[P_FIRST_D] = poh, today
                    state[P_LAST], state[P_LAST_D] = poh, today
            if fail:
                failures += 1
        self.daily.append((day, seen, failures))

    def read(self, archive: zipfile.ZipFile) -> None:
        previous = None
        for day, info in daily_members(archive):
            if day == previous:
                self.duplicate_dates.append(day)
            previous = day
            # splitlines() accepts LF, CRLF and CR endings alike.
            self.read_day(day, archive.read(info).splitlines())

    def partial_rows(self) -> Iterator[dict[str, str]]:
        for serial in sorted(self.drives):
            state = self.drives[serial]
            seen = self.models.get(serial)
            cap = as_int(state[CAP]) if state[CAP] else None
            yield {
                "serial_number": serial.decode("utf-8", "replace"),
                "model_first": state[M_FIRST].decode("utf-8", "replace"),
                "model_last": state[M_LAST].decode("utf-8", "replace"),
                "models_seen": "|".join(sorted(m.decode("utf-8", "replace") for m in seen)) if seen else "",
                "capacity_bytes": "" if cap is None or cap <= 0 else str(cap),
                "first_date": state[FIRST].decode(),
                "last_date": state[LAST].decode(),
                "days_observed": str(state[DAYS]),
                "failure_date": state[F_DATE].decode(),
                "failure_rows": str(state[F_ROWS]),
                **power_on(state),
            }


def power_on(state: Sequence[Any]) -> dict[str, str]:
    first = as_int(state[P_FIRST]) if state[P_FIRST] else None
    last = as_int(state[P_LAST]) if state[P_LAST] else None
    return {
        "poh_first": "" if first is None or first < 0 else str(first),
        "poh_first_date": state[P_FIRST_D].decode() if first is not None and first >= 0 else "",
        "poh_last": "" if last is None or last < 0 else str(last),
        "poh_last_date": state[P_LAST_D].decode() if last is not None and last >= 0 else "",
    }


def write_csv(path: Path, fields: Sequence[str], rows: Iterable[Mapping[str, Any]]) -> int:
    count = 0
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(fields), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
            count += 1
    return count


def write_json(path: Path, document: Any) -> None:
    path.write_text(json.dumps(document, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


def reduce_zip(path: Path, output_dir: Path, inventory: Mapping[str, Mapping[str, Any]], name: str | None = None) -> dict[str, Any]:
    name = name or path.name
    url_for(name)
    size, sha256 = file_digest(path)
    pinned = check_pin(name, size, sha256, inventory)
    reduction = ZipReduction(name)
    with zipfile.ZipFile(path) as archive:
        reduction.read(archive)
    if not reduction.daily:
        raise ValueError(f"{name}: no daily CSV files")
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = name.removesuffix(".zip")
    drives = write_csv(output_dir / f"{stem}.csv", PARTIAL_FIELDS, reduction.partial_rows())
    profile = {
        "name": name,
        "url": url_for(name),
        "bytes": size,
        "sha256": sha256,
        "pinned": pinned,
        "daily_files": len(reduction.daily),
        "first_date": reduction.daily[0][0],
        "last_date": reduction.daily[-1][0],
        "rows": reduction.rows,
        "duplicate_rows": reduction.duplicate_rows,
        "duplicate_dates": reduction.duplicate_dates,
        "skipped_rows": dict(sorted(reduction.skipped.items())),
        "drives": drives,
        "failure_rows": sum(day[2] for day in reduction.daily),
        "days_without_drives": [day[0] for day in reduction.daily if day[1] == 0],
        "drives_with_model_change": len(reduction.models),
        "headers": {key: {"days": reduction.header_days[key], "columns": columns} for key, columns in reduction.headers.items()},
        "daily": [list(day) for day in reduction.daily],
    }
    write_json(output_dir / f"{stem}.json", profile)
    return profile


def merge(into: dict[str, Any], row: Mapping[str, str]) -> None:
    """Merge a later partial row into the combined state of the same serial."""
    into["model_last"] = row["model_last"]
    for model in (row["model_first"], *filter(None, row["models_seen"].split("|")), row["model_last"]):
        if model not in into["models"]:
            into["models"].append(model)
    if row["capacity_bytes"]:
        into["capacity_bytes"] = row["capacity_bytes"]
    into["first_date"] = min(into["first_date"], row["first_date"])
    into["last_date"] = max(into["last_date"], row["last_date"])
    into["days_observed"] += int(row["days_observed"])
    if row["failure_date"] and (not into["failure_date"] or row["failure_date"] < into["failure_date"]):
        into["failure_date"] = row["failure_date"]
    into["failure_rows"] += int(row["failure_rows"])
    if row["poh_first"] and not into["poh_first"]:
        into["poh_first"], into["poh_first_date"] = row["poh_first"], row["poh_first_date"]
    if row["poh_last"]:
        into["poh_last"], into["poh_last_date"] = row["poh_last"], row["poh_last_date"]


def start(row: Mapping[str, str]) -> dict[str, Any]:
    models = [row["model_first"]]
    for model in [*filter(None, row["models_seen"].split("|")), row["model_last"]]:
        if model not in models:
            models.append(model)
    return {
        "model_last": row["model_last"],
        "models": models,
        "capacity_bytes": row["capacity_bytes"],
        "first_date": row["first_date"],
        "last_date": row["last_date"],
        "days_observed": int(row["days_observed"]),
        "failure_date": row["failure_date"],
        "failure_rows": int(row["failure_rows"]),
        "poh_first": row["poh_first"],
        "poh_first_date": row["poh_first_date"],
        "poh_last": row["poh_last"],
        "poh_last_date": row["poh_last_date"],
    }


def combine(partials: Path, output_dir: Path, inventory: Mapping[str, Mapping[str, Any]], require_pins: bool) -> dict[str, Any]:
    profiles = []
    for name in ZIPS:
        stem = name.removesuffix(".zip")
        profile_path = partials / f"{stem}.json"
        if not profile_path.exists():
            raise FileNotFoundError(f"partial result for {name} is missing")
        profiles.append(json.loads(profile_path.read_text(encoding="utf-8")))
    profiles.sort(key=lambda item: (item["first_date"], item["name"]))
    if require_pins:
        unpinned = [item["name"] for item in profiles if not item["pinned"]]
        if unpinned:
            raise PinError(f"comparison needs every zip pinned; unpinned: {', '.join(unpinned)}")
    for item in profiles:
        check_pin(item["name"], item["bytes"], item["sha256"], inventory)

    drives: dict[str, dict[str, Any]] = {}
    for item in profiles:
        stem = item["name"].removesuffix(".zip")
        with (partials / f"{stem}.csv").open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                state = drives.get(row["serial_number"])
                if state is None:
                    drives[row["serial_number"]] = start(row)
                else:
                    merge(state, row)

    daily: dict[str, tuple[int, int]] = {}
    overlapping_dates = []
    for item in profiles:
        for day, seen, failures in item["daily"]:
            if day in daily:
                overlapping_dates.append(day)
                daily[day] = (daily[day][0] + seen, daily[day][1] + failures)
            else:
                daily[day] = (seen, failures)

    output_dir.mkdir(parents=True, exist_ok=True)
    by_year: dict[str, list[dict[str, Any]]] = {}
    for serial in sorted(drives):
        state = drives[serial]
        models = state["models"]
        by_year.setdefault(state["first_date"][:4], []).append(
            {
                "serial_number": serial,
                "model": state["model_last"],
                "models_seen": "|".join(models) if len(models) > 1 else "",
                "capacity_bytes": state["capacity_bytes"],
                "first_date": state["first_date"],
                "last_date": state["last_date"],
                "days_observed": state["days_observed"],
                "failure_date": state["failure_date"],
                "failure_rows": state["failure_rows"],
                "poh_first": state["poh_first"],
                "poh_first_date": state["poh_first_date"],
                "poh_last": state["poh_last"],
                "poh_last_date": state["poh_last_date"],
            }
        )
    files = {}
    for year in sorted(by_year):
        name = LIFETIMES.format(year=year)
        files[name] = write_csv(output_dir / name, OUTPUT_FIELDS, by_year[year])
    files[DAILY] = write_csv(
        output_dir / DAILY,
        DAILY_FIELDS,
        ({"date": day, "drives": seen, "failures": failures} for day, (seen, failures) in sorted(daily.items())),
    )

    all_days = sorted(daily)
    failed = [state for state in drives.values() if state["failure_date"]]
    headers: dict[str, dict[str, Any]] = {}
    for item in profiles:
        for key, header in item["headers"].items():
            entry = headers.setdefault(key, {"days": 0, "columns": header["columns"], "zips": []})
            entry["days"] += header["days"]
            entry["zips"].append(item["name"])
    profile = {
        "script": "scripts/reduce_backblaze_drive_stats.py",
        "version": VERSION,
        "zips": [{key: value for key, value in item.items() if key not in ("daily", "headers", "pinned")} for item in profiles],
        "headers": headers,
        "totals": {
            "zips": len(profiles),
            "days": len(all_days),
            "first_date": all_days[0],
            "last_date": all_days[-1],
            "missing_days": missing_days(all_days),
            "overlapping_dates": sorted(set(overlapping_dates)),
            "rows": sum(item["rows"] for item in profiles),
            "duplicate_rows": sum(item["duplicate_rows"] for item in profiles),
            "drives": len(drives),
            "drives_failed": len(failed),
            "drives_with_more_than_one_failure_row": sum(1 for state in failed if state["failure_rows"] > 1),
            "drives_seen_after_failure": sum(1 for state in failed if state["last_date"] > state["failure_date"]),
            "drives_with_model_change": sum(1 for state in drives.values() if len(state["models"]) > 1),
            "drives_without_capacity": sum(1 for state in drives.values() if not state["capacity_bytes"]),
            "drives_without_power_on_hours": sum(1 for state in drives.values() if not state["poh_first"]),
        },
        "files": files,
    }
    write_json(output_dir / PROFILE, profile)
    size = (output_dir / PROFILE).stat().st_size
    if size > MAX_PROFILE_BYTES:
        raise ValueError(f"{PROFILE} is {size} bytes; something unexpected went into it")
    inventory_out = {
        "source": "https://www.backblaze.com/cloud-storage/resources/hard-drive-test-data",
        "zips": [{"name": item["name"], "url": item["url"], "bytes": item["bytes"], "sha256": item["sha256"]} for item in sorted(profiles, key=lambda p: ZIPS.index(p["name"]))],
    }
    write_json(output_dir / "inventory-observed.json", inventory_out)
    return profile


def missing_days(days: Sequence[str]) -> list[str]:
    present = set(days)
    current, end = date.fromisoformat(days[0]), date.fromisoformat(days[-1])
    missing = []
    while current <= end:
        if current.isoformat() not in present:
            missing.append(current.isoformat())
        current += timedelta(days=1)
    return missing


def compare(built: Path, stored: Path) -> list[str]:
    """Names of files that differ between the built and the stored directories."""
    names = sorted({p.name for p in built.iterdir() if p.name != "inventory-observed.json"} | {p.name for p in stored.iterdir()})
    differ = []
    for name in names:
        a, b = built / name, stored / name
        if not a.exists() or not b.exists() or a.read_bytes() != b.read_bytes():
            differ.append(name)
    return differ


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--print-matrix", action="store_true", help="print the zip names as a JSON list")
    action.add_argument("--print-url", metavar="ZIP", help="print the download address of one zip")
    action.add_argument("--reduce-zip", type=Path, metavar="ZIP", help="reduce one downloaded zip")
    action.add_argument("--combine", type=Path, metavar="PARTIALS", help="combine the partial results")
    parser.add_argument("--name", help="zip name when the downloaded file has another name")
    parser.add_argument("--inventory", type=Path, help="pinned inventory JSON (ignored when the file does not exist)")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--compare", type=Path, metavar="STORED", help="fail unless the outputs equal these files")
    args = parser.parse_args(argv)

    if args.print_matrix:
        print(json.dumps(list(ZIPS)))
        return 0
    if args.print_url:
        print(url_for(args.print_url))
        return 0
    if args.output_dir is None:
        parser.error("--output-dir is required")
    inventory = read_inventory(args.inventory)
    if args.reduce_zip:
        profile = reduce_zip(args.reduce_zip, args.output_dir, inventory, args.name)
        state = "matches its pin" if profile["pinned"] else "is NOT pinned yet"
        print(f"{profile['name']}: {profile['bytes']} bytes, SHA-256 {profile['sha256']} {state}; "
              f"{profile['daily_files']} days {profile['first_date']} to {profile['last_date']}, "
              f"{profile['rows']} rows, {profile['drives']} drives, {profile['failure_rows']} failure rows, "
              f"{len(profile['headers'])} header variants, days without drives: {profile['days_without_drives']}")
        return 0
    stored = args.compare if args.compare is not None and args.compare.exists() else None
    profile = combine(args.combine, args.output_dir, inventory, require_pins=stored is not None)
    totals = profile["totals"]
    print(f"{totals['zips']} zips, {totals['days']} days {totals['first_date']} to {totals['last_date']}, "
          f"{totals['rows']} rows, {totals['drives']} drives, {totals['drives_failed']} failed")
    for name, count in profile["files"].items():
        print(f"  {name}: {count} rows")
    if args.compare is not None and stored is None:
        print(f"no stored files at {args.compare}; nothing compared")
        return 0
    if stored is not None:
        differ = compare(args.output_dir, stored)
        if differ:
            print("differ from the stored files: " + ", ".join(differ), file=sys.stderr)
            return 1
        print(f"identical to {stored}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
