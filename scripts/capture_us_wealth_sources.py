"""Capture identity evidence for public aggregate US wealth workbooks.

The workbook bytes are held in memory only. Output contains metadata,
not observations, and does not authorize redistribution or promotion.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile

MAX_BYTES = 25 * 1024 * 1024
MAX_WORKBOOK_XML = 1024 * 1024
HOST = "gabriel-zucman.eu"
WORKBOOKS: dict[str, str] = {
    "saez-zucman-2016-main": (
        "https://gabriel-zucman.eu/files/SaezZucman2015MainData.xlsx"
    ),
    "dina-2022-distribution-tables": (
        "https://gabriel-zucman.eu/files/PSZ2022AppendixTablesII%28Distrib%29.xlsx"
    ),
}
NS = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def validate_url(url: str) -> None:
    """Restrict the capture and redirects to the authors' HTTPS host."""
    parsed = urlsplit(url)
    if (
        parsed.scheme != "https"
        or parsed.hostname not in {HOST, f"www.{HOST}"}
        or parsed.username is not None
        or parsed.password is not None
        or parsed.port not in {None, 443}
    ):
        raise ValueError(f"Unapproved source URL: {url}")


class SourceRedirectHandler(HTTPRedirectHandler):
    """Reject redirects to other hosts before following them."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        validate_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def workbook_sheets(data: bytes) -> list[str]:
    """Return worksheet names from an XLSX without extracting ZIP members."""
    try:
        with ZipFile(io.BytesIO(data)) as archive:
            members = archive.infolist()
            if len(members) > 2048:
                raise ValueError("Too many workbook ZIP members")
            if len({member.filename for member in members}) != len(members):
                raise ValueError("Duplicate workbook ZIP member")
            if "[Content_Types].xml" not in archive.namelist():
                raise ValueError("Not an Open XML workbook")
            info = archive.getinfo("xl/workbook.xml")
            if info.file_size > MAX_WORKBOOK_XML:
                raise ValueError("Workbook XML exceeds the inspection budget")
            with archive.open(info) as xml_file:
                payload = xml_file.read(MAX_WORKBOOK_XML + 1)
            if len(payload) > MAX_WORKBOOK_XML:
                raise ValueError("Workbook XML exceeds the inspection budget")
            if b"<!DOCTYPE" in payload.upper() or b"<!ENTITY" in payload.upper():
                raise ValueError("Unsupported workbook XML declaration")
            root = ElementTree.fromstring(payload)
            names = [
                sheet.attrib["name"]
                for sheet in root.findall("s:sheets/s:sheet", NS)
            ]
    except (BadZipFile, KeyError, ElementTree.ParseError) as exc:
        raise ValueError("Invalid XLSX workbook") from exc
    if not names or len(set(names)) != len(names):
        raise ValueError("Missing or repeated worksheet names")
    return names


def capture(url: str) -> dict[str, object]:
    """Download a bounded workbook and report its observed identity."""
    validate_url(url)
    request = Request(url, headers={"User-Agent": "data-registry-source-review/1.0"})
    opener = build_opener(SourceRedirectHandler())
    with opener.open(request, timeout=60) as response:
        final_url = response.geturl()
        validate_url(final_url)
        declared_length = response.headers.get("Content-Length")
        if declared_length is not None and int(declared_length) > MAX_BYTES:
            raise ValueError("Workbook exceeds the capture budget")
        data = response.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError("Workbook exceeds the capture budget")
        if declared_length is not None and int(declared_length) != len(data):
            raise ValueError("Incomplete HTTP response")
        return {
            "requested_url": url,
            "resolved_url": final_url,
            "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "content_type": response.headers.get("Content-Type"),
            "etag": response.headers.get("ETag"),
            "last_modified": response.headers.get("Last-Modified"),
            "worksheets": workbook_sheets(data),
            "redistribution": "unresolved",
        }


def main() -> int:
    """Capture each source independently and retain failure diagnostics."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    results: dict[str, object] = {}
    failed = False
    for name, url in WORKBOOKS.items():
        try:
            results[name] = capture(url)
        except (OSError, ValueError) as exc:
            failed = True
            results[name] = {"requested_url": url, "error": str(exc)}
    receipt = {
        "schema_version": 1,
        "purpose": "source-evidence-only",
        "canonical_approval": False,
        "sources": results,
    }
    (args.output / "receipt.json").write_text(
        json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
