#!/usr/bin/env python3
"""Capture review evidence for two lottery sources, without retaining raw files.

The Zenodo version, expected publisher checksum and source URLs are fixed.
The Census release has no upstream hash in its directory listing, so this
capture discovers a candidate SHA-256, not a pre-verified canonical snapshot.
Only archive-level provenance and ZIP member metadata are written.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import stat
import urllib.request
import zipfile
from collections.abc import Callable
from pathlib import Path, PurePosixPath
from typing import Any

ZENODO_ID = 10850867
ZENODO_DOI = "10.5281/zenodo.10850867"
ZENODO_METADATA = f"https://zenodo.org/api/records/{ZENODO_ID}"
ZENODO_NAME = "Lotteries_Replication.zip"
ZENODO_URL = f"https://zenodo.org/records/{ZENODO_ID}/files/{ZENODO_NAME}?download=1"
ZENODO_MD5 = "437ba3fa4c393d1805cfe3f3f0b120e1"
CENSUS_URL = "https://www2.census.gov/programs-surveys/state/data/GS00STATEFIN02.zip"
MIB = 1024 * 1024
MAX_MEMBERS = 10_000
MAX_EXPANDED = 512 * MIB
Fetcher = Callable[[str, int], bytes]


def download(url: str, max_bytes: int) -> bytes:
    """Download only a bounded HTTPS response; refuse an oversized payload."""
    request = urllib.request.Request(
        url, headers={"User-Agent": "DiogoRibeiro7-data-registry/1.0"}
    )
    with urllib.request.urlopen(request, timeout=90) as response:
        if not response.geturl().startswith("https://"):
            raise ValueError("Non-HTTPS redirect refused")
        body = response.read(max_bytes + 1)
    if not body or len(body) > max_bytes:
        raise ValueError(f"Empty or oversized response: {url}")
    return body


def archive_inventory(body: bytes) -> list[dict[str, Any]]:
    """Check ZIP safety and CRCs; return member metadata without extracting."""
    with zipfile.ZipFile(io.BytesIO(body)) as archive:
        members = archive.infolist()
        if not members or len(members) > MAX_MEMBERS:
            raise ValueError("Unexpected ZIP member count")
        if sum(item.file_size for item in members) > MAX_EXPANDED:
            raise ValueError("Expanded ZIP exceeds the review limit")
        seen: set[str] = set()
        inventory: list[dict[str, Any]] = []
        for item in members:
            name = item.filename
            relative = PurePosixPath(name)
            if (
                relative.is_absolute()
                or ".." in relative.parts
                or "\\" in name
                or not relative.parts
                or ":" in relative.parts[0]
                or any(ord(char) < 32 or ord(char) == 127 for char in name)
                or item.flag_bits & 1
                or stat.S_ISLNK(item.external_attr >> 16)
                or relative.as_posix() in seen
            ):
                raise ValueError(f"Unsafe or duplicate ZIP member: {name!r}")
            seen.add(relative.as_posix())
            if not item.is_dir():
                inventory.append(
                    {
                        "path": name,
                        "bytes": item.file_size,
                        "compressed_bytes": item.compress_size,
                        "crc32": f"{item.CRC:08x}",
                    }
                )
        if not inventory:
            raise ValueError("ZIP contains no files")
        if archive.testzip() is not None:
            raise ValueError("ZIP member CRC check failed")
    return sorted(inventory, key=lambda member: member["path"])


def digest_receipt(body: bytes) -> dict[str, Any]:
    """Describe exact archive bytes and check the container."""
    return {
        "bytes": len(body),
        "sha256": hashlib.sha256(body).hexdigest(),
        "members": archive_inventory(body),
    }


def capture_zenodo(fetch: Fetcher = download) -> dict[str, Any]:
    """Verify version, deposit-level licence and publisher MD5 before review."""
    record = json.loads(fetch(ZENODO_METADATA, 2 * MIB))
    metadata = record["metadata"]
    if str(record["id"]) != str(ZENODO_ID) or metadata["doi"] != ZENODO_DOI:
        raise ValueError("Unexpected Zenodo version or DOI")
    licence = metadata["license"]["id"]
    if licence.casefold() != "cc-by-4.0":
        raise ValueError(f"Unexpected deposit licence: {licence!r}")
    matching = [file for file in record["files"] if file["key"] == ZENODO_NAME]
    if len(matching) != 1:
        raise ValueError("Expected exactly one named replication archive")
    selected = matching[0]
    if selected["checksum"].casefold() != f"md5:{ZENODO_MD5}":
        raise ValueError("Publisher checksum differs from the identified version")
    size = selected["size"]
    if type(size) is not int or not 0 < size <= 64 * MIB:
        raise ValueError("Invalid declared Zenodo archive size")
    body = fetch(ZENODO_URL, size)
    if len(body) != size:
        raise ValueError("Zenodo archive length differs from deposit metadata")
    if hashlib.md5(body, usedforsecurity=False).hexdigest() != ZENODO_MD5:
        raise ValueError("Zenodo archive bytes differ from the publisher MD5")
    return {
        "source": "lockwood-allcott-taubinsky-sial-lotteries",
        "record_url": ZENODO_METADATA,
        "record_id": ZENODO_ID,
        "doi": ZENODO_DOI,
        "deposit_license": licence,
        "archive_url": ZENODO_URL,
        "publisher_md5": ZENODO_MD5,
        **digest_receipt(body),
    }


def capture_census(fetch: Fetcher = download) -> dict[str, Any]:
    """Capture current public Census table candidate; no prior checksum exists."""
    body = fetch(CENSUS_URL, 2 * MIB)
    return {
        "source": "census-state-lottery-finances",
        "table": "GS00STATEFIN02",
        "archive_url": CENSUS_URL,
        "upstream_checksum": None,
        **digest_receipt(body),
    }


def main() -> int:
    """Write successful source receipts independently; return 1 on any failure."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source", choices=("both", "zenodo", "census"), default="both")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    captures = {
        "zenodo": capture_zenodo,
        "census": capture_census,
    }
    failed = False
    for name, capture in captures.items():
        if args.source not in ("both", name):
            continue
        try:
            receipt = capture()
            path = args.output / f"{name}-receipt.json"
            with path.open("x", encoding="utf-8") as output:
                json.dump(receipt, output, indent=2, ensure_ascii=False)
                output.write("\n")
            paths = [member["path"] for member in receipt["members"]]
            relevant = [
                member_path
                for member_path in paths
                if any(term in member_path.casefold() for term in ("survey", "readme", "codebook"))
            ]
            # Print only bounded paths, hashes and counts; never respondent data.
            summary = {
                "source": receipt["source"],
                "bytes": receipt["bytes"],
                "sha256": receipt["sha256"],
                "member_count": len(paths),
                "review_paths": (relevant or paths)[:40],
            }
            print(json.dumps(summary, indent=2, ensure_ascii=False))
        except (OSError, ValueError, RuntimeError, TypeError, KeyError, zipfile.BadZipFile) as exc:
            print(f"{name} capture failed: {exc}")
            failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
