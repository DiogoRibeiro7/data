#!/usr/bin/env python3
"""Record the provider's release stamp of each stored file as ``source_updated`` in metadata.yaml.

``retrieved`` says when a file was downloaded. It does not say which statistical release the
bytes belong to, and two files downloaded on the same day can come from different releases
(a World Bank series that predates a national revision next to Eurostat's revised one).
Providers stamp their responses, and this script copies the stamp into the file's metadata
entry so consumers can refuse to mix releases in one comparison.

Readable stamps:

* JSON-stat 2.0 datasets (Eurostat API): the top-level ``updated`` field.
* World Bank API v2 JSON: ``lastupdated`` in the page header.

Files without a stamp (CSV, hand-compiled tables, archives) are left without the field.
Run ``--check`` to list missing or disagreeing stamps and ``--write`` to add them.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from data_registry.validator import MAX_DIRECT_GIT_BYTES, is_release_stamp  # noqa: E402

# Every file the registry stores directly is read, so no stamped response is skipped for its size.
_MAX_BYTES = MAX_DIRECT_GIT_BYTES


def read_stamp(path: Path) -> str | None:
    """Return the provider's release stamp for a stored JSON response, if it carries one."""

    if path.suffix.lower() != ".json" or path.stat().st_size > _MAX_BYTES:
        return None
    try:
        payload: Any = json.loads(path.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None
    stamp: object = None
    if isinstance(payload, dict) and payload.get("class") == "dataset" and "id" in payload:
        stamp = payload.get("updated")
    elif (
        isinstance(payload, list)
        and len(payload) == 2
        and isinstance(payload[0], dict)
        and isinstance(payload[1], list)
    ):
        stamp = payload[0].get("lastupdated")
    if isinstance(stamp, str) and is_release_stamp(stamp.strip()):
        return stamp.strip()
    return None


def plan(dataset_dir: Path) -> dict[str, tuple[str | None, str]]:
    """Return relative path -> (recorded stamp, stamp read from the bytes) where they differ."""

    metadata = yaml.safe_load((dataset_dir / "metadata.yaml").read_text(encoding="utf-8"))
    changes: dict[str, tuple[str | None, str]] = {}
    for entry in metadata.get("files", []):
        relative = entry.get("path")
        if not isinstance(relative, str):
            continue
        target = dataset_dir / relative
        if not target.is_file():
            continue
        stamp = read_stamp(target)
        if stamp is None:
            continue
        recorded = entry.get("source_updated")
        recorded = None if recorded is None else str(recorded)
        if recorded != stamp:
            changes[relative] = (recorded, stamp)
    return changes


def write(dataset_dir: Path, changes: dict[str, tuple[str | None, str]]) -> None:
    """Insert or replace ``source_updated`` inside each file entry, leaving the rest untouched."""

    path = dataset_dir / "metadata.yaml"
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    out: list[str] = []
    current: str | None = None
    indent = ""
    pending: str | None = None
    for line in lines:
        entry = re.match(r"^(\s*)- path:\s*(.+?)\s*$", line)
        if entry:
            if pending and current is not None:
                out.append(f"{indent}  source_updated: '{pending}'\n")
            current = entry.group(2).strip("'\"")
            indent = entry.group(1)
            pending = changes.get(current, (None, None))[1] if current in changes else None
            out.append(line)
            continue
        if (
            current is not None
            and current in changes
            and re.match(rf"^{re.escape(indent)}  source_updated:", line)
        ):
            continue  # replaced below; entries without a change keep their stamp
        if current is not None and pending and re.match(rf"^{re.escape(indent)}  sha256:", line):
            out.append(line)
            out.append(f"{indent}  source_updated: '{pending}'\n")
            pending = None
            continue
        if current is not None and not line.startswith(indent + "  ") and not entry and line.strip():
            if pending:
                out.append(f"{indent}  source_updated: '{pending}'\n")
                pending = None
            current = None
        out.append(line)
    if pending and current is not None:
        out.append(f"{indent}  source_updated: '{pending}'\n")
    text = "".join(out)
    check = yaml.safe_load(text)
    before = yaml.safe_load("".join(lines))
    for entry in [*before.get("files", []), *check.get("files", [])]:
        if isinstance(entry, dict):
            entry.pop("source_updated", None)
    if before != check:
        raise ValueError(f"{path}: inserting source_updated would change other metadata")
    def stamps(document: Any) -> dict[str, object]:
        return {
            e["path"]: e.get("source_updated")
            for e in document.get("files", [])
            if isinstance(e, dict)
        }

    after, previous = stamps(yaml.safe_load(text)), stamps(yaml.safe_load("".join(lines)))
    for relative in after:
        expected = changes[relative][1] if relative in changes else previous.get(relative)
        if after[relative] != expected:
            raise ValueError(f"{path}: source_updated for {relative} would not be {expected!r}")
    path.write_text(text, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--dataset", action="append", help="Dataset ID (repeatable). Default: all.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args(argv)
    datasets_root = args.root.resolve() / "datasets"
    ids = args.dataset or sorted(p.parent.name for p in datasets_root.glob("*/metadata.yaml"))
    pending = 0
    for dataset_id in ids:
        dataset_dir = datasets_root / dataset_id
        changes = plan(dataset_dir)
        for relative, (recorded, stamp) in sorted(changes.items()):
            print(f"{dataset_id}/{relative}: {recorded or 'missing'} -> {stamp}")
        pending += len(changes)
        if args.write and changes:
            write(dataset_dir, changes)
    print(f"{pending} file(s) {'updated' if args.write else 'without a matching source_updated'}")
    return 1 if args.check and pending else 0


if __name__ == "__main__":
    sys.exit(main())
