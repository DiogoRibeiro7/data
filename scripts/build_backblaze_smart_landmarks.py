"""Extract the Backblaze Drive Stats rows of two landmark days with their SMART readings.

    python scripts/build_backblaze_smart_landmarks.py --print-zips
    python scripts/build_backblaze_smart_landmarks.py --print-url data_Q1_2024.zip
    python scripts/build_backblaze_smart_landmarks.py --snapshot <zip> \
        --inventory external/backblaze-drive-stats/capture-2026-12-14/inventory.json \
        --output-dir <built>
    python scripts/build_backblaze_smart_landmarks.py --finish <built> \
        --compare datasets/backblaze-smart-landmarks-2026-12-17/derived

A landmark is a day on which every drive in service is described by its SMART
readings, so that a model can be trained on what was known that day and judged
on what happened afterwards. Two landmarks are extracted: 1 January 2024 from
data_Q1_2024.zip and 1 January 2025 from data_Q1_2025.zip. The outcomes (first
day with ``failure`` = 1, last day seen) are already in the per-drive dataset
backblaze-drive-stats-lifetimes-2026-12-14, so only the landmark days are read.

``--snapshot`` checks the zip against the pinned inventory (external reference
backblaze-drive-stats) and fails unless it matches, reads the landmark day by its
own header and writes one row per serial number: model, capacity, the failure
flag of that day, the data centre fields, and the raw values of a fixed list of
SMART attributes, blank when the drive does not report them. Raw values are kept
as integers without going through floating point, so large counters are exact.
A second row for the same serial number on the same day is counted and skipped.

``--finish`` writes the profile of both landmarks. With ``--compare`` it fails
unless the profile is byte-identical to the stored one and every gzip file
decompresses to the same bytes as the stored one. The gzip files are written with
a zero timestamp and no file name, rows sorted by serial number, LF line endings.
The script uses only the standard library.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import json
import re
import sys
import zipfile
from collections.abc import Mapping, Sequence
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

VERSION = "1.0 (2026-12-17)"
BASE_URL = "https://f001.backblazeb2.com/file/Backblaze-Hard-Drive-Data/"
LANDMARKS: dict[str, str] = {
    "data_Q1_2024.zip": "2024-01-01",
    "data_Q1_2025.zip": "2025-01-01",
}
REQUIRED = ("serial_number", "model", "capacity_bytes", "failure")
SITE_FIELDS = ("datacenter", "cluster_id", "vault_id", "pod_id")
SMART_IDS = (
    1, 3, 4, 5, 7, 9, 10, 12, 183, 184, 187, 188, 189, 190, 191, 192, 193, 194, 195, 196, 197,
    198, 199, 200, 240, 241, 242,
)
SMART_FIELDS = tuple(f"smart_{n}_raw" for n in SMART_IDS)
OUTPUT_FIELDS = ("serial_number", "model", "capacity_bytes", "failure", *SITE_FIELDS, *SMART_FIELDS)
SNAPSHOT = "smart_landmark_{day}.csv.gz"
PART = "profile_{day}.json"
PROFILE = "smart_landmarks_profile.json"
DAILY_FILE = re.compile(r"^(\d{4}-\d{2}-\d{2})\.csv$")
INTEGER = re.compile(r"^-?\d+$")
CHUNK = 1 << 20
MAX_COLUMNS = 2000


class PinError(RuntimeError):
    """A zip is not pinned or does not match its pin."""


def url_for(name: str) -> str:
    if name not in LANDMARKS:
        raise KeyError(f"{name} is not one of the landmark zips")
    return BASE_URL + name


def file_digest(path: Path) -> tuple[int, str]:
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as handle:
        while block := handle.read(CHUNK):
            digest.update(block)
            size += len(block)
    return size, digest.hexdigest()


def read_inventory(path: Path) -> dict[str, dict[str, Any]]:
    document = json.loads(path.read_text(encoding="utf-8"))
    return {item["name"]: item for item in document["zips"]}


def check_pin(name: str, size: int, sha256: str, inventory: Mapping[str, Mapping[str, Any]]) -> None:
    pin = inventory.get(name)
    if pin is None:
        raise PinError(f"{name} is not in the pinned inventory")
    if pin["bytes"] != size or pin["sha256"] != sha256:
        raise PinError(f"{name}: {size} bytes, SHA-256 {sha256}; pinned {pin['bytes']} bytes, {pin['sha256']}")


def landmark_member(archive: zipfile.ZipFile, day: str) -> zipfile.ZipInfo:
    found = []
    for info in archive.infolist():
        if info.is_dir() or "__MACOSX" in info.filename:
            continue
        match = DAILY_FILE.match(info.filename.rsplit("/", 1)[-1])
        if match and match.group(1) == day:
            found.append(info)
    if len(found) != 1:
        raise ValueError(f"expected one daily file for {day}, found {len(found)}")
    return found[0]


def integer_text(raw: str) -> str | None:
    """The value as an integer literal, '' when empty, None when not an integer."""
    text = raw.strip()
    if not text:
        return ""
    if INTEGER.match(text):
        return str(int(text))
    try:
        value = Decimal(text)
    except InvalidOperation:
        return None
    if not value.is_finite() or value != value.to_integral_value():
        return None
    return str(int(value))


def snapshot_rows(lines: Sequence[str], day: str) -> tuple[list[dict[str, str]], dict[str, Any]]:
    if not lines:
        raise ValueError(f"{day}: empty file")
    header = [name.strip().lower() for name in lines[0].lstrip("\ufeff").split(",")]
    if len(header) > MAX_COLUMNS:
        raise ValueError(f"{day}: header has {len(header)} columns")
    position = {name: index for index, name in enumerate(header)}
    missing = [name for name in REQUIRED if name not in position]
    if missing:
        raise ValueError(f"{day}: columns missing: {', '.join(missing)}")
    if "date" in position:
        date_index = position["date"]
    else:
        date_index = None
    rows: dict[str, dict[str, str]] = {}
    counts = {
        "rows_read": 0, "duplicate_serial_rows": 0, "short_rows": 0, "no_serial_rows": 0,
        "wrong_date_rows": 0, "failure_rows": 0,
    }
    non_integer = dict.fromkeys(SMART_FIELDS, 0)
    reported = dict.fromkeys(SMART_FIELDS, 0)
    for values in csv.reader(lines[1:]):
        if not values or not any(v.strip() for v in values):
            continue
        if len(values) < len(header):
            counts["short_rows"] += 1
            continue
        counts["rows_read"] += 1
        if date_index is not None and values[date_index].strip() != day:
            counts["wrong_date_rows"] += 1
            continue
        serial = values[position["serial_number"]].strip()
        if not serial:
            counts["no_serial_rows"] += 1
            continue
        if serial in rows:
            counts["duplicate_serial_rows"] += 1
            continue
        fail = values[position["failure"]].strip() in ("1", "1.0")
        counts["failure_rows"] += int(fail)
        capacity = integer_text(values[position["capacity_bytes"]])
        row = {
            "serial_number": serial,
            "model": values[position["model"]].strip(),
            "capacity_bytes": capacity if capacity and not capacity.startswith("-") and capacity != "0" else "",
            "failure": "1" if fail else "0",
        }
        for name in SITE_FIELDS:
            row[name] = values[position[name]].strip() if name in position else ""
        for name in SMART_FIELDS:
            if name not in position:
                row[name] = ""
                continue
            text = integer_text(values[position[name]])
            if text is None:
                non_integer[name] += 1
                text = ""
            if text:
                reported[name] += 1
            row[name] = text
        rows[serial] = row
    ordered = [rows[serial] for serial in sorted(rows)]
    profile = {
        **counts,
        "drives": len(ordered),
        "header": header,
        "smart_reported": reported,
        "smart_not_integer": {k: v for k, v in non_integer.items() if v},
        "smart_absent_from_header": [name for name in SMART_FIELDS if name not in position],
    }
    return ordered, profile


def csv_bytes(rows: Sequence[Mapping[str, str]]) -> bytes:
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=OUTPUT_FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue().encode("utf-8")


def snapshot(path: Path, output_dir: Path, inventory: Mapping[str, Mapping[str, Any]],
             name: str | None = None) -> dict[str, Any]:
    name = name or path.name
    if name not in LANDMARKS:
        raise KeyError(f"{name} is not one of the landmark zips")
    day = LANDMARKS[name]
    size, sha256 = file_digest(path)
    check_pin(name, size, sha256, inventory)
    with zipfile.ZipFile(path) as archive:
        info = landmark_member(archive, day)
        text = archive.read(info).decode("utf-8")
    rows, counts = snapshot_rows(text.splitlines(), day)
    data = csv_bytes(rows)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / SNAPSHOT.format(day=day)).write_bytes(gzip.compress(data, compresslevel=9, mtime=0))
    profile = {
        "landmark": day,
        "zip": {"name": name, "bytes": size, "sha256": sha256, "url": url_for(name)},
        "member": {"name": info.filename, "bytes": info.file_size, "crc32": f"{info.CRC:08x}"},
        "file": SNAPSHOT.format(day=day),
        "csv_bytes": len(data),
        "csv_sha256": hashlib.sha256(data).hexdigest(),
        "columns": list(OUTPUT_FIELDS),
        **counts,
    }
    write_json(output_dir / PART.format(day=day), profile)
    return profile


def write_json(path: Path, document: Any) -> None:
    path.write_text(json.dumps(document, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def finish(built: Path) -> dict[str, Any]:
    landmarks = []
    for day in sorted(LANDMARKS.values()):
        part = built / PART.format(day=day)
        if not part.exists():
            raise FileNotFoundError(f"{part} is missing; run --snapshot for {day} first")
        landmarks.append(json.loads(part.read_text(encoding="utf-8")))
    profile = {
        "script": "scripts/build_backblaze_smart_landmarks.py",
        "version": VERSION,
        "smart_attributes": list(SMART_IDS),
        "landmarks": landmarks,
    }
    write_json(built / PROFILE, profile)
    for day in LANDMARKS.values():
        (built / PART.format(day=day)).unlink()
    return profile


def compare(built: Path, stored: Path) -> list[str]:
    """Files whose content differs; gzip files are compared after decompression."""
    names = sorted({p.name for p in built.iterdir()} | {p.name for p in stored.iterdir()})
    differ = []
    for name in names:
        a, b = built / name, stored / name
        if not a.exists() or not b.exists():
            differ.append(name)
        elif name.endswith(".gz"):
            if gzip.decompress(a.read_bytes()) != gzip.decompress(b.read_bytes()):
                differ.append(name)
        elif a.read_bytes() != b.read_bytes():
            differ.append(name)
    return differ


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--print-zips", action="store_true", help="print the landmark zips, one per line")
    action.add_argument("--print-url", metavar="ZIP", help="print the download address of one zip")
    action.add_argument("--snapshot", type=Path, metavar="ZIP", help="extract the landmark day of one zip")
    action.add_argument("--finish", type=Path, metavar="BUILT", help="write the profile of both landmarks")
    parser.add_argument("--name", help="zip name when the downloaded file has another name")
    parser.add_argument("--inventory", type=Path, help="pinned inventory JSON")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--compare", type=Path, metavar="STORED", help="fail unless the outputs equal these files")
    args = parser.parse_args(argv)

    if args.print_zips:
        print("\n".join(LANDMARKS))
        return 0
    if args.print_url:
        print(url_for(args.print_url))
        return 0
    if args.snapshot:
        if args.output_dir is None or args.inventory is None:
            parser.error("--snapshot needs --output-dir and --inventory")
        part = snapshot(args.snapshot, args.output_dir, read_inventory(args.inventory), args.name)
        print(f"{part['zip']['name']} matches its pin; {part['landmark']}: {part['drives']} drives, "
              f"{part['failure_rows']} with failure = 1, {part['duplicate_serial_rows']} duplicate rows, "
              f"{part['short_rows']} short rows, SMART absent: {part['smart_absent_from_header']}")
        return 0
    profile = finish(args.finish)
    for item in profile["landmarks"]:
        print(f"{item['file']}: {item['drives']} drives, CSV SHA-256 {item['csv_sha256']}")
    if args.compare is None:
        return 0
    if not args.compare.exists():
        print(f"no stored files at {args.compare}; nothing compared")
        return 0
    differ = compare(args.finish, args.compare)
    if differ:
        print("differ from the stored files: " + ", ".join(differ), file=sys.stderr)
        return 1
    print(f"identical to {args.compare}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
