#!/usr/bin/env python3
"""Stage reviewed electoral releases locally; never publish or promote data.

A first-capture receipt records observed SHA-256, not a publisher signature.
ParlGov discovery checks a specific Dataverse version and publisher checksums.
REPDEM requires reviewed file URLs and explicit permission for local research.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
import sys
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, BinaryIO
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
DATAVERSE = "https://dataverse.harvard.edu"
DOI = "doi:10.7910/DVN/2VZ5ZC"
REGISTRY_COMMIT = "db57753126df738ab60347a8c6791aec9084c387"
MAX_BYTES = 64 * 1024 * 1024
PLAN_VERSION = 1
PROFILE_ROLES = {
    "parlgov-2024-v1": {"database", "codebook"},
    "repdem-election-2026-10": {
        "elections", "alliances", "election_codebook", "party_codebook"
    },
    "repdem-full-2026-10": {
        "government", "parties", "elections", "alliances",
        "basic_codebook", "election_codebook", "party_codebook",
        "coding_notes", "change_log",
    },
}
REPDEM_COLUMNS = {
    "elections": {"country_id", "country_elec_id", "elecdate", "party_id",
                  "election_seats", "vote_share", "parlgov_elec_id"},
    "alliances": {"country_id", "country_elec_id", "elecdate", "alliance_id",
                  "alliance_vote_share", "alliance_seats"},
}
HASH_LENGTHS = {"MD5": 32, "SHA-1": 40, "SHA-256": 64, "SHA-512": 128}


def json_bytes(value: object) -> bytes:
    """Return canonical UTF-8 JSON with a terminating newline."""
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode()


def utc_now() -> str:
    """Return a timezone-aware retrieval timestamp."""
    return datetime.now(timezone.utc).isoformat()


def require_object(value: object, name: str) -> dict[str, Any]:
    """Reject malformed JSON objects early."""
    if not isinstance(value, dict):
        raise ValueError(f"{name} must be an object")
    return value


def safe_filename(value: object) -> str:
    """Accept only flat ASCII filenames; exclude traversal and control characters."""
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_. -]{0,199}", value):
        raise ValueError("Unsafe filename")
    if value.endswith((".", " ")):
        raise ValueError("Unsafe trailing filename character")
    return value


def check_url(value: object, profile: str) -> str:
    """Restrict input URLs to the selected public publisher and HTTPS."""
    if not isinstance(value, str):
        raise ValueError("URL must be a string")
    parsed = urlsplit(value)
    hosts = {"dataverse.harvard.edu"} if profile == "parlgov-2024-v1" else {
        "repdem.org", "www.repdem.org"
    }
    if (parsed.scheme != "https" or parsed.hostname not in hosts
            or parsed.username or parsed.password or parsed.port is not None
            or parsed.fragment):
        raise ValueError("URL must identify the approved HTTPS publisher")
    if profile == "parlgov-2024-v1" and not re.fullmatch(
        r"/api/access/datafile/[1-9][0-9]*", parsed.path
    ):
        raise ValueError("ParlGov file requires a Dataverse file ID")
    if profile.startswith("repdem-") and not parsed.path.startswith("/index.php/download/"):
        raise ValueError("REPDEM file requires an explicit publisher download URL")
    if profile.startswith("repdem-") and parsed.query:
        raise ValueError("REPDEM download URL must not contain credentials or query values")
    if profile == "parlgov-2024-v1" and parsed.query != "format=original":
        raise ValueError("Dataverse original-format download required")
    return value


@dataclass(frozen=True)
class FileSpec:
    """One reviewed file in a source release."""

    role: str
    filename: str
    url: str
    format: str
    publisher_size: int | None
    publisher_checksum_type: str | None
    publisher_checksum: str | None


@dataclass(frozen=True)
class Plan:
    """Validated, version-specific source capture plan."""

    profile: str
    files: tuple[FileSpec, ...]
    review_note: str


def validate_plan(payload: object) -> Plan:
    """Validate identities, required files, formats, and checksum declarations."""
    obj = require_object(payload, "plan")
    profile = obj.get("profile")
    if not isinstance(profile, str) or profile not in PROFILE_ROLES:
        raise ValueError("Unknown source profile")
    if obj.get("schema_version") != PLAN_VERSION:
        raise ValueError("Unsupported plan schema")
    if obj.get("registry_commit") != REGISTRY_COMMIT:
        raise ValueError("Plan must pin the reviewed source-registration commit")
    expected_release = "1.0" if profile == "parlgov-2024-v1" else "2026.10"
    if obj.get("release") != expected_release:
        raise ValueError("Release does not match profile")
    note = obj.get("review_note")
    if not isinstance(note, str) or not note.strip():
        raise ValueError("Document source review before staging")
    if obj.get("storage") != "local-only":
        raise ValueError("Only local staging is supported")
    if obj.get("local_research_access_reviewed") is not True:
        raise ValueError("Local research access must be explicitly reviewed")
    records = obj.get("files")
    if not isinstance(records, list):
        raise ValueError("files must be a list")
    specs: list[FileSpec] = []
    for item in records:
        raw = require_object(item, "file")
        role = raw.get("role")
        if not isinstance(role, str) or role not in PROFILE_ROLES[profile]:
            raise ValueError("Unknown file role")
        name = safe_filename(raw.get("filename"))
        kind = raw.get("format")
        if not isinstance(kind, str) or kind not in {"sqlite", "pdf", "csv", "xlsx"}:
            raise ValueError("Unsupported format")
        if role == "database" and kind != "sqlite":
            raise ValueError("ParlGov database must be SQLite")
        if "codebook" in role and kind != "pdf":
            raise ValueError("Codebook must be PDF")
        if role in REPDEM_COLUMNS and kind != "csv":
            raise ValueError("Use the original CSV for REPDEM electoral tables")
        if role in {"government", "parties"} and kind not in {"csv", "xlsx"}:
            raise ValueError("Government/party table must be CSV or XLSX")
        suffixes = {"sqlite": {".sqlite", ".sqlite3", ".db"}, "pdf": {".pdf"},
                    "csv": {".csv"}, "xlsx": {".xlsx"}}
        if Path(name).suffix.lower() not in suffixes[kind]:
            raise ValueError("Filename extension does not match format")
        size = raw.get("publisher_size")
        if size is not None and (
            type(size) is not int or not 0 < size <= MAX_BYTES
        ):
            raise ValueError("Invalid publisher byte size")
        algorithm = raw.get("publisher_checksum_type")
        checksum = raw.get("publisher_checksum")
        if algorithm is not None or checksum is not None:
            if (not isinstance(algorithm, str) or algorithm not in HASH_LENGTHS
                    or not isinstance(checksum, str)
                    or not re.fullmatch(r"[0-9a-fA-F]+", checksum)
                    or len(checksum) != HASH_LENGTHS[algorithm]):
                raise ValueError("Invalid publisher checksum")
            checksum = checksum.lower()
        if profile == "parlgov-2024-v1" and (size is None or checksum is None):
            raise ValueError("ParlGov requires upstream size and checksum")
        specs.append(FileSpec(role, name, check_url(raw.get("url"), profile),
                              kind, size, algorithm, checksum))
    if {s.role for s in specs} != PROFILE_ROLES[profile] or len(specs) != len(PROFILE_ROLES[profile]):
        raise ValueError("File roles must match the complete selected profile")
    if len({s.filename.casefold() for s in specs}) != len(specs):
        raise ValueError("Duplicate filename")
    if len({s.url for s in specs}) != len(specs):
        raise ValueError("Duplicate source URL")
    return Plan(profile, tuple(sorted(specs, key=lambda s: s.role)), note)


class HTTPSOnlyRedirect(HTTPRedirectHandler):
    """Reject transport downgrade, credentials, and non-HTTPS redirects."""

    def redirect_request(self, req: Any, fp: Any, code: int, msg: str,
                         headers: Any, newurl: str) -> Any:
        parsed = urlsplit(newurl)
        if parsed.scheme != "https" or parsed.username or parsed.password:
            raise ValueError("Unsafe download redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def open_public(url: str) -> Any:
    """Open a public source, with a bounded timeout and no authentication."""
    return build_opener(HTTPSOnlyRedirect()).open(
        Request(url, headers={"User-Agent": "data-registry-electoral-acquisition/1",
                              "Accept-Encoding": "identity"}), timeout=60
    )


def parlgov_plan(metadata: object, review_note: str) -> dict[str, Any]:
    """Select the documented full database and release codebook from version 1.0."""
    envelope = require_object(metadata, "Dataverse response")
    if envelope.get("status") != "OK":
        raise ValueError("Dataverse returned an unsuccessful status")
    version = require_object(envelope.get("data"), "dataset version")
    if (version.get("versionNumber"), version.get("versionMinorNumber")) != (1, 0):
        raise ValueError("Expected Dataverse version 1.0")
    if version.get("versionState") != "RELEASED":
        raise ValueError("Dataverse version is not released")
    persistent_id = version.get("datasetPersistentId")
    if not isinstance(persistent_id, str) or persistent_id.lower() != DOI.lower():
        raise ValueError("Unexpected Dataverse dataset identity")
    license_data = require_object(version.get("license"), "release licence")
    uri = license_data.get("uri")
    if not isinstance(uri, str) or uri.rstrip("/") not in {
        "https://creativecommons.org/publicdomain/zero/1.0",
        "http://creativecommons.org/publicdomain/zero/1.0",
    }:
        raise ValueError("Release does not explicitly identify CC0 1.0")
    rows = version.get("files")
    if not isinstance(rows, list):
        raise ValueError("Dataverse version has no file inventory")
    # The publisher identifies the experimental database as the complete
    # public source. A release can contain both stable and experimental
    # SQLite files; selecting every file by extension is ambiguous.
    inventory: list[tuple[dict[str, Any], dict[str, Any]]] = []
    for row in rows:
        record = require_object(row, "version file")
        data = require_object(record.get("dataFile"), "dataFile")
        if not isinstance(data.get("filename"), str):
            raise ValueError("Missing Dataverse filename")
        inventory.append((record, data))

    # Log the entire public filename/ID inventory, even if selection fails.
    # JSON escaping prevents embedded newlines from becoming log commands.
    print("Dataverse release file inventory: " + json.dumps(
        [{"filename": data["filename"], "id": data.get("id"),
          "size": data.get("filesize"), "restricted": record.get("restricted")}
         for record, data in inventory],
        ensure_ascii=True, sort_keys=True,
    ))
    databases = [(record, data) for record, data in inventory
                 if data["filename"] == "parlgov-experimental.db"]
    if len(databases) != 1:
        raise ValueError(
            "Expected exactly one parlgov-experimental.db in release 1.0; "
            f"found {len(databases)}. Inspect the logged inventory."
        )
    codebooks = [(record, data) for record, data in inventory
                 if Path(data["filename"]).suffix.lower() == ".pdf"
                 and "codebook" in data["filename"].lower()]
    # The historical Dataverse filename is codebook.pdf. If the release
    # contains it, select it; otherwise accept one uniquely identified PDF.
    preferred_codebooks = [(record, data) for record, data in codebooks
                           if data["filename"] == "codebook.pdf"]
    selected_codebooks = preferred_codebooks or codebooks
    if len(selected_codebooks) != 1:
        raise ValueError(
            "Expected one identifiable release codebook PDF; "
            f"found {len(selected_codebooks)}. Inspect the logged inventory."
        )

    candidates: list[dict[str, Any]] = []
    for role, kind, (record, data) in (
        ("database", "sqlite", databases[0]),
        ("codebook", "pdf", selected_codebooks[0]),
    ):
        name = data["filename"]
        if record.get("restricted") is not False:
            raise ValueError(f"Selected Dataverse file is restricted or status unknown: {name}")
        file_id = data.get("id")
        if type(file_id) is not int or file_id <= 0:
            raise ValueError("Invalid Dataverse file ID")
        checksum = require_object(data.get("checksum"), "publisher checksum")
        candidates.append({
            "role": role, "filename": name, "format": kind,
            "url": f"{DATAVERSE}/api/access/datafile/{file_id}?format=original",
            "publisher_size": data.get("filesize"),
            "publisher_checksum_type": checksum.get("type"),
            "publisher_checksum": checksum.get("value"),
        })
    payload = {
        "schema_version": PLAN_VERSION, "profile": "parlgov-2024-v1",
        "release": "1.0", "registry_commit": REGISTRY_COMMIT,
        "storage": "local-only", "local_research_access_reviewed": True,
        "review_note": review_note, "files": sorted(candidates, key=lambda x: x["role"]),
    }
    validate_plan(payload)
    return payload


def discover_parlgov(review_note: str) -> tuple[dict[str, Any], bytes]:
    """Retrieve original version metadata without falling back to latest."""
    url = f"{DATAVERSE}/api/datasets/:persistentId/versions/1.0?" + urlencode(
        {"persistentId": DOI, "excludeFiles": "false"}
    )
    with open_public(url) as response:
        raw = response.read(8 * 1024 * 1024 + 1)
    if len(raw) > 8 * 1024 * 1024:
        raise ValueError("Dataverse metadata exceeds the configured limit")
    payload = parlgov_plan(json.loads(raw), review_note)
    payload["dataverse_metadata_sha256"] = hashlib.sha256(raw).hexdigest()
    return payload, raw


def check_format(path: Path, spec: FileSpec) -> None:
    """Reject obvious wrong-format payloads and validate known electoral headers."""
    with path.open("rb") as stream:
        head = stream.read(4096)
    if spec.format == "sqlite":
        if not head.startswith(b"SQLite format 3\x00"):
            raise ValueError("Not a SQLite database")
    elif spec.format == "pdf":
        if not head.startswith(b"%PDF-"):
            raise ValueError("Not a PDF")
    elif spec.format == "xlsx":
        import zipfile
        with zipfile.ZipFile(path) as archive:
            if not {"[Content_Types].xml", "xl/workbook.xml"}.issubset(archive.namelist()):
                raise ValueError("Not an XLSX workbook")
    elif spec.format == "csv":
        if head.lstrip().startswith(b"<") or b"\x00" in head:
            raise ValueError("Unexpected markup or binary data in CSV")
        with path.open(encoding="utf-8-sig", newline="") as stream:
            sample = stream.read(65536)
            stream.seek(0)
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
            reader = csv.reader(stream, dialect)
            columns = next(reader, [])
            if len(columns) < 2 or len(set(columns)) != len(columns):
                raise ValueError("Invalid CSV header")
            if not REPDEM_COLUMNS.get(spec.role, set()).issubset(columns):
                raise ValueError(f"Missing required {spec.role} columns")
            if next(reader, None) is None:
                raise ValueError("Empty CSV")


def copy_checked(source: BinaryIO, target: Path, spec: FileSpec) -> dict[str, Any]:
    """Stream bytes once, check publisher identity and calculate SHA-256."""
    sha = hashlib.sha256()
    other = (hashlib.new(spec.publisher_checksum_type.lower().replace("-", ""),
                         usedforsecurity=False)
             if spec.publisher_checksum_type else None)
    count = 0
    with target.open("xb") as output:
        while chunk := source.read(1024 * 1024):
            count += len(chunk)
            if count > MAX_BYTES or (
                spec.publisher_size is not None and count > spec.publisher_size
            ):
                raise ValueError("Download exceeds permitted byte count")
            sha.update(chunk)
            if other is not None:
                other.update(chunk)
            output.write(chunk)
    if count == 0 or (spec.publisher_size is not None and count != spec.publisher_size):
        raise ValueError("Unexpected file size")
    if other is not None and other.hexdigest() != spec.publisher_checksum:
        raise ValueError("Publisher checksum mismatch")
    check_format(target, spec)
    return {
        "role": spec.role, "filename": spec.filename, "url": spec.url,
        "bytes": count, "sha256": sha.hexdigest(),
        "publisher_checksum_type": spec.publisher_checksum_type,
        "publisher_checksum": spec.publisher_checksum,
        "publisher_checksum_verified": other is not None,
        "captured_at": utc_now(),
    }


def outside_repo(path: Path) -> Path:
    """Require an explicit local staging destination outside the Git checkout."""
    resolved = path.expanduser().resolve()
    if resolved.is_relative_to(ROOT):
        raise ValueError("Stage outside the registry checkout")
    return resolved


def stage(payload: object, output: Path, source_dir: Path | None = None) -> Path:
    """Capture a complete profile atomically, retaining only local files."""
    plan = validate_plan(payload)
    output = outside_repo(output)
    if output.exists():
        raise FileExistsError("Output already exists; choose a fresh destination")
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = Path(tempfile.mkdtemp(prefix=".electoral-", dir=output.parent))
    try:
        raw = temporary / "raw"
        raw.mkdir()
        entries = []
        for spec in plan.files:
            if source_dir is not None:
                path = source_dir / spec.filename
                if path.is_symlink() or not path.is_file():
                    raise ValueError(f"Missing or nonregular local input: {spec.filename}")
                with path.open("rb") as stream:
                    row = copy_checked(stream, raw / spec.filename, spec)
                row["capture_method"] = "operator-supplied-local-file"
            else:
                with open_public(spec.url) as response:
                    row = copy_checked(response, raw / spec.filename, spec)
                row["capture_method"] = "publisher-https"
            entries.append(row)
        plan_data = json_bytes(payload)
        (temporary / "plan.json").write_bytes(plan_data)
        receipt = {
            "schema_version": 1, "profile": plan.profile,
            "registry_commit": REGISTRY_COMMIT,
            "plan_sha256": hashlib.sha256(plan_data).hexdigest(),
            "files": entries,
            "status": "local-capture-only",
            "canonical_promotion_approved": False,
            "analytical_schema_verified": False,
        }
        receipt_data = json_bytes(receipt)
        (temporary / "receipt.json").write_bytes(receipt_data)
        if output.exists():
            raise FileExistsError("Output already exists")
        temporary.rename(output)
        print(f"Receipt SHA-256: {hashlib.sha256(receipt_data).hexdigest()}")
        return output / "receipt.json"
    finally:
        if temporary.exists():
            shutil.rmtree(temporary)


def verify(directory: Path, expected_receipt_sha256: str) -> None:
    """Check all staged bytes against a receipt digest obtained independently."""
    if not re.fullmatch(r"[0-9a-f]{64}", expected_receipt_sha256):
        raise ValueError("Expected receipt SHA-256 must be lowercase hex")
    receipt_data = (directory / "receipt.json").read_bytes()
    if hashlib.sha256(receipt_data).hexdigest() != expected_receipt_sha256:
        raise ValueError("Receipt SHA-256 mismatch")
    receipt = require_object(json.loads(receipt_data), "receipt")
    plan_data = (directory / "plan.json").read_bytes()
    if hashlib.sha256(plan_data).hexdigest() != receipt.get("plan_sha256"):
        raise ValueError("Plan SHA-256 mismatch")
    plan = validate_plan(json.loads(plan_data))
    if (receipt.get("profile") != plan.profile or receipt.get("registry_commit") != REGISTRY_COMMIT
            or receipt.get("status") != "local-capture-only"):
        raise ValueError("Receipt identity mismatch")
    rows = receipt.get("files")
    if not isinstance(rows, list) or len(rows) != len(plan.files):
        raise ValueError("Invalid receipt file list")
    raw = directory / "raw"
    if raw.is_symlink() or {p.name for p in raw.iterdir()} != {s.filename for s in plan.files}:
        raise ValueError("Unexpected staged file inventory")
    for spec, entry in zip(plan.files, rows, strict=True):
        row = require_object(entry, "receipt file")
        if (row.get("role"), row.get("filename"), row.get("url")) != (
            spec.role, spec.filename, spec.url
        ):
            raise ValueError("Receipt file identity mismatch")
        file = raw / spec.filename
        if file.is_symlink() or not file.is_file():
            raise ValueError("Expected regular staged file")
        with file.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if digest != row.get("sha256") or file.stat().st_size != row.get("bytes"):
            raise ValueError(f"Staged file changed: {spec.filename}")
    print(f"Verified {len(rows)} staged files against trusted receipt")


def main(argv: list[str] | None = None) -> int:
    """CLI entry point. No command commits, mirrors, or uploads data."""
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    discover = sub.add_parser("discover-parlgov")
    discover.add_argument("--output", type=Path, required=True)
    discover.add_argument("--review-note", required=True)
    capture = sub.add_parser("stage")
    capture.add_argument("--plan", type=Path, required=True)
    capture.add_argument("--output", type=Path, required=True)
    capture.add_argument("--source-dir", type=Path)
    confirm = sub.add_parser("verify")
    confirm.add_argument("--directory", type=Path, required=True)
    confirm.add_argument("--receipt-sha256", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "discover-parlgov":
            output = outside_repo(args.output)
            if output.exists():
                raise FileExistsError("Discovery directory already exists")
            payload, metadata = discover_parlgov(args.review_note)
            output.mkdir(parents=True)
            (output / "dataverse-version.json").write_bytes(metadata)
            (output / "plan.json").write_bytes(json_bytes(payload))
            print(output / "plan.json")
        elif args.command == "stage":
            receipt = stage(json.loads(args.plan.read_bytes()), args.output, args.source_dir)
            print(receipt)
        else:
            verify(args.directory, args.receipt_sha256)
    except (OSError, ValueError, RuntimeError, csv.Error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
