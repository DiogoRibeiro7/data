#!/usr/bin/env python3
"""Capture version-specific DataverseNL evidence without promoting source data.

The runner retains only metadata and checksums, never downloaded workbook or
documentation bytes. A successful capture is not a redistribution approval.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

ORIGIN = "https://dataverse.nl"
DOI = "doi:10.34894/AYMP5W"
VERSION = "1.2"
METADATA_URL = (
    f"{ORIGIN}/api/datasets/:persistentId/versions/{VERSION}?"
    + urlencode({"persistentId": DOI, "excludeFiles": "false"})
)
WORKBOOK_SHA256 = "95d5552aab4e3d3c2c54aa0acff4dd04f5eff23c7d05f1509aab20ed9d2bae8b"
EXPECTED_FILES = {
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": 60535,
    "application/msword": 32768,
}
ALGORITHMS = {"MD5": "md5", "SHA-1": "sha1", "SHA-256": "sha256", "SHA-512": "sha512"}
MAX_BYTES = 2 * 1024 * 1024


class HTTPSRedirect(HTTPRedirectHandler):
    """Refuse redirects to plaintext transport."""

    def redirect_request(self, req: Any, fp: Any, code: int, msg: str,
                         headers: Any, newurl: str) -> Request | None:
        if urlsplit(newurl).scheme != "https":
            raise ValueError("Non-HTTPS redirect refused")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url: str) -> bytes:
    """Read a bounded public HTTPS response without authentication."""
    if urlsplit(url).scheme != "https":
        raise ValueError("HTTPS required")
    request = Request(url, headers={"User-Agent": "data-registry-evidence/1.0"})
    with build_opener(HTTPSRedirect()).open(request, timeout=60) as response:
        payload = response.read(MAX_BYTES + 1)
    if len(payload) > MAX_BYTES:
        raise ValueError("Response exceeds byte budget")
    return payload


def object_value(value: object, label: str) -> dict[str, Any]:
    """Require a JSON object at the expected location."""
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be an object")
    return value


def inspect_metadata(payload: bytes) -> dict[str, Any]:
    """Bind the primary response to the reviewed DOI and exact released version."""
    envelope = object_value(json.loads(payload), "response")
    if envelope.get("status") != "OK":
        raise ValueError("Dataverse did not return OK")
    data = object_value(envelope.get("data"), "version")
    identity = data.get("datasetPersistentId")
    if not isinstance(identity, str) or identity.casefold() != DOI.casefold():
        raise ValueError("Dataset DOI mismatch")
    if (data.get("versionNumber"), data.get("versionMinorNumber"),
            data.get("versionState")) != (1, 2, "RELEASED"):
        raise ValueError("Expected released version 1.2")
    license_info = data.get("license")
    uri = license_info.get("uri") if isinstance(license_info, dict) else None
    cc0 = isinstance(uri, str) and uri.rstrip("/") in {
        "http://creativecommons.org/publicdomain/zero/1.0",
        "https://creativecommons.org/publicdomain/zero/1.0",
    }
    raw_files = data.get("files")
    if not isinstance(raw_files, list):
        raise ValueError("Version file inventory missing")
    files: list[dict[str, Any]] = []
    ids: set[int] = set()
    for raw in raw_files:
        item = object_value(raw, "file metadata")
        details = object_value(item.get("dataFile"), "dataFile")
        file_id = details.get("id")
        if type(file_id) is not int or file_id <= 0 or file_id in ids:
            raise ValueError("Invalid or duplicate file ID")
        ids.add(file_id)
        files.append({
            "id": file_id,
            "filename": details.get("filename"),
            "content_type": details.get("contentType"),
            "size_bytes": details.get("filesize"),
            "restricted": item.get("restricted"),
            "checksum": details.get("checksum"),
            "description": item.get("description"),
            "url": f"{ORIGIN}/api/access/datafile/{file_id}",
        })
    # Unexpected metadata is evidence to review, not authority to substitute files.
    inventory_matches = len(files) == len(EXPECTED_FILES) and all(
        sum(row["content_type"] == kind and row["size_bytes"] == size for row in files) == 1
        for kind, size in EXPECTED_FILES.items()
    )
    return {
        "schema_version": 1,
        "doi": DOI,
        "version": VERSION,
        "metadata_url": METADATA_URL,
        "metadata_sha256": hashlib.sha256(payload).hexdigest(),
        "license": license_info,
        "cc0_uri_confirmed": cc0,
        "terms_of_use": data.get("termsOfUse"),
        "terms_of_access": data.get("termsOfAccess"),
        "inventory_matches_harvest": inventory_matches,
        "files": files,
        "redistribution_review_required": True,
    }


def verify_file(row: dict[str, Any], payload: bytes) -> dict[str, Any]:
    """Check publisher length/checksum and the independently supplied workbook hash."""
    digest = hashlib.sha256(payload).hexdigest()
    checksum = row.get("checksum")
    algorithm = ALGORITHMS.get(checksum.get("type")) if isinstance(checksum, dict) else None
    expected = checksum.get("value") if isinstance(checksum, dict) else None
    verified = (
        algorithm is not None
        and isinstance(expected, str)
        and hashlib.new(algorithm, payload, usedforsecurity=False).hexdigest()
        == expected.lower()
    )
    return {
        "sha256": digest,
        "downloaded_bytes": len(payload),
        "size_verified": len(payload) == row["size_bytes"],
        "publisher_checksum_verified": verified,
        "owner_workbook_matches": (
            digest == WORKBOOK_SHA256
            if row["content_type"] != "application/msword" else None
        ),
    }


def capture(output: Path) -> dict[str, Any]:
    """Retain the primary metadata and a review receipt; discard source bytes."""
    output.mkdir(parents=True, exist_ok=True)
    metadata = fetch(METADATA_URL)
    report = inspect_metadata(metadata)
    (output / "version.json").write_bytes(metadata)
    report["status"] = "metadata-only"
    try:
        if report["cc0_uri_confirmed"] and report["inventory_matches_harvest"]:
            if all(row["restricted"] is False for row in report["files"]):
                for row in report["files"]:
                    row.update(verify_file(row, fetch(row["url"])))
                report["status"] = "captured-for-review"
    finally:
        (output / "receipt.json").write_text(
            json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    report = capture(args.output)
    # Do not log publisher metadata or source content.
    print(f"Dataverse {VERSION}: {report['status']}; rights review still required")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
