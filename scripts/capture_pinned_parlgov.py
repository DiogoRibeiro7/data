#!/usr/bin/env python3
"""Recover the exact captured ParlGov release and inspect its SQLite schema.

The original successful capture is independently pinned. Reacquisition is
necessary only because its workflow retained metadata rather than raw files.
This command stages a review candidate outside Git; it never promotes data.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sqlite3
import tempfile
from pathlib import Path
from typing import Any

import acquire_electoral_sources as acquisition

EVIDENCE = acquisition.ROOT / "external/parlgov-2024/capture-2026-12-03"
RECEIPT_SHA256 = "9c05c1d5cbc9d09baa6d17663d16d1d473a3f7614641f4daa3e9bef8de19e9ab"
PLAN_SHA256 = "625d02a845c17bb46c83f2d8ed7d40704de3e37e03e86c8dcb4c7202ee9174b9"
SOURCE_RUN = 47099945285
CORE_VIEWS = ("view_party", "view_election", "view_cabinet")
KEYS = {
    "view_party": ("party_id",),
    "view_election": ("election_id", "party_id"),
    "view_cabinet": ("cabinet_id", "party_id"),
}
HASH = re.compile(r"[a-f0-9]{64}")


def sha256(path: Path) -> str:
    """Hash a file in a streaming read."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_evidence(directory: Path = EVIDENCE) -> tuple[dict[str, Any], dict[str, Any]]:
    """Authenticate the archived plan and receipt against their reviewed digests."""
    plan_bytes = (directory / "plan.json").read_bytes()
    receipt_bytes = (directory / "receipt.json").read_bytes()
    if hashlib.sha256(plan_bytes).hexdigest() != PLAN_SHA256:
        raise ValueError("Original plan SHA-256 mismatch")
    if hashlib.sha256(receipt_bytes).hexdigest() != RECEIPT_SHA256:
        raise ValueError("Original receipt SHA-256 mismatch")
    plan = acquisition.require_object(json.loads(plan_bytes), "original plan")
    receipt = acquisition.require_object(json.loads(receipt_bytes), "original receipt")
    validated = acquisition.validate_plan(plan)
    if validated.profile != "parlgov-2024-v1" or (
        receipt.get("profile"), receipt.get("plan_sha256"), receipt.get("status")
    ) != (validated.profile, PLAN_SHA256, "local-capture-only"):
        raise ValueError("Original evidence identity mismatch")
    rows = receipt.get("files")
    if not isinstance(rows, list) or len(rows) != len(validated.files):
        raise ValueError("Original evidence file inventory mismatch")
    for spec, raw in zip(validated.files, rows, strict=True):
        row = acquisition.require_object(raw, "original receipt file")
        if (row.get("role"), row.get("filename"), row.get("url"),
            row.get("bytes"), row.get("publisher_checksum_type"),
            row.get("publisher_checksum")) != (
                spec.role, spec.filename, spec.url, spec.publisher_size,
                spec.publisher_checksum_type, spec.publisher_checksum):
            raise ValueError("Original receipt file identity mismatch")
        if row.get("publisher_checksum_verified") is not True:
            raise ValueError("Original publisher checksum was not verified")
        digest = row.get("sha256")
        if not isinstance(digest, str) or not HASH.fullmatch(digest):
            raise ValueError("Original receipt lacks SHA-256")
    return plan, receipt


def verify_recovered(raw_dir: Path, receipt: dict[str, Any]) -> None:
    """Compare recovered bytes with the original capture, not a fresh vintage."""
    rows = receipt["files"]
    expected = {row["filename"] for row in rows}
    if raw_dir.is_symlink() or {p.name for p in raw_dir.iterdir()} != expected:
        raise ValueError("Recovered file inventory mismatch")
    for row in rows:
        path = raw_dir / acquisition.safe_filename(row["filename"])
        if path.is_symlink() or not path.is_file():
            raise ValueError("Recovered file is not regular")
        if path.stat().st_size != row["bytes"] or sha256(path) != row["sha256"]:
            raise ValueError(f"Original capture SHA-256/size mismatch: {path.name}")


def identifier(name: str) -> str:
    """Quote an SQLite identifier discovered from the schema."""
    if not isinstance(name, str) or not name or "\x00" in name:
        raise ValueError("Invalid SQLite identifier")
    return '"' + name.replace('"', '""') + '"'


def scalar(connection: sqlite3.Connection, sql: str) -> Any:
    """Return one SQLite aggregate cell."""
    row = connection.execute(sql).fetchone()
    if row is None:
        raise ValueError("Expected SQLite aggregate result")
    return row[0]


def relation_profile(connection: sqlite3.Connection, name: str,
                     columns: list[str]) -> dict[str, Any]:
    """Describe actual view rows, missingness, key grain and date range.

    Report anomalies without guessing source semantics or deleting observations.
    """
    relation = identifier(name)
    projections = ["COUNT(*)"]
    for column in columns:
        projections.append(f"COUNT({identifier(column)})")
    dates = [column for column in columns if "date" in column.lower()]
    for column in dates:
        quoted = identifier(column)
        projections.extend((f"MIN({quoted})", f"MAX({quoted})"))
    row = connection.execute(
        f"SELECT {', '.join(projections)} FROM {relation}"
    ).fetchone()
    if row is None:
        raise ValueError(f"No aggregate row for {name}")
    total = int(row[0])
    offset = 1 + len(columns)
    result: dict[str, Any] = {
        "rows": total,
        "null_counts": {
            column: total - int(row[index + 1])
            for index, column in enumerate(columns)
        },
        "date_ranges": {
            column: {"minimum": row[offset + index * 2],
                     "maximum": row[offset + index * 2 + 1]}
            for index, column in enumerate(dates)
        },
    }
    for key in ("country_id", "country_name_short", "party_id", "election_id", "cabinet_id"):
        if key in columns:
            result.setdefault("distinct_ids", {})[key] = scalar(
                connection, f"SELECT COUNT(DISTINCT {identifier(key)}) FROM {relation}"
            )
    key_columns = KEYS[name]
    if all(key in columns for key in key_columns):
        group = ", ".join(identifier(key) for key in key_columns)
        result["candidate_grain"] = list(key_columns)
        result["duplicate_key_groups"] = scalar(
            connection,
            f"SELECT COUNT(*) FROM (SELECT {group} FROM {relation} "
            f"GROUP BY {group} HAVING COUNT(*) > 1)",
        )
    else:
        result["candidate_grain_missing_columns"] = [
            key for key in key_columns if key not in columns
        ]
    for column in ("election_type", "cabinet_type", "caretaker", "prime_minister"):
        if column in columns:
            quoted = identifier(column)
            values = connection.execute(
                f"SELECT {quoted}, COUNT(*) FROM {relation} "
                f"GROUP BY {quoted} ORDER BY {quoted}"
            ).fetchall()
            result.setdefault("categorical_counts", {})[column] = [
                {"value": value, "rows": count} for value, count in values
            ]
    return result


def audit_database(path: Path) -> dict[str, Any]:
    """Inspect an immutable SQLite snapshot without altering its contents."""
    if path.is_symlink() or not path.is_file():
        raise ValueError("Database must be a regular file")
    digest_before = sha256(path)
    connection = sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    try:
        connection.execute("PRAGMA query_only = ON")
        connection.execute("PRAGMA trusted_schema = OFF")
        integrity = [row[0] for row in connection.execute("PRAGMA integrity_check")]
        if integrity != ["ok"]:
            raise ValueError("SQLite integrity check failed: " + repr(integrity[:5]))
        relations = connection.execute(
            "SELECT name, type FROM sqlite_master "
            "WHERE type IN ('table', 'view') AND name NOT LIKE 'sqlite_%' "
            "ORDER BY name"
        ).fetchall()
        names = {name for name, _ in relations}
        missing = sorted(set(CORE_VIEWS) - names)
        if missing:
            raise ValueError("Missing ParlGov core views: " + ", ".join(missing))
        schema: dict[str, Any] = {}
        profiles: dict[str, Any] = {}
        for name, kind in relations:
            info = connection.execute(f"PRAGMA table_info({identifier(name)})").fetchall()
            fields = [
                {"name": column, "type": declared_type, "not_null": bool(not_null),
                 "primary_key_order": primary_key}
                for _, column, declared_type, not_null, _, primary_key in info
            ]
            schema[name] = {"kind": kind, "columns": fields}
            if name in CORE_VIEWS:
                profiles[name] = relation_profile(
                    connection, name, [field["name"] for field in fields]
                )
                if profiles[name]["rows"] <= 0:
                    raise ValueError(f"Empty required view: {name}")
    finally:
        connection.close()
    if sha256(path) != digest_before:
        raise ValueError("Database bytes changed during inspection")
    return {
        "database_sha256": digest_before,
        "sqlite_integrity_check": "ok",
        "relation_count": len(schema),
        "relations": schema,
        "core_view_profiles": profiles,
        "analytical_semantics_reviewed": False,
    }


def capture(output: Path, source_dir: Path | None = None) -> Path:
    """Recover, verify and audit the pinned candidate, then publish locally."""
    output = acquisition.outside_repo(output)
    if output.exists():
        raise FileExistsError("Output directory already exists")
    plan, receipt = read_evidence()
    output.parent.mkdir(parents=True, exist_ok=True)
    temp = Path(tempfile.mkdtemp(prefix=".parlgov-reviewed-", dir=output.parent))
    try:
        candidate = temp / "candidate"
        acquisition.stage(plan, candidate, source_dir)
        verify_recovered(candidate / "raw", receipt)
        report = audit_database(candidate / "raw" / "parlgov-experimental.db")
        report.update({
            "schema_version": 1,
            "source": "ParlGov 2024 V1, doi:10.7910/DVN/2VZ5ZC",
            "original_capture_run": SOURCE_RUN,
            "original_receipt_sha256": RECEIPT_SHA256,
            "original_plan_sha256": PLAN_SHA256,
            "original_bytes_reverified": True,
            "canonical_promotion_approved": False,
        })
        (candidate / "schema-audit.json").write_bytes(acquisition.json_bytes(report))
        shutil.copyfile(EVIDENCE / "receipt.json", candidate / "original-receipt.json")
        if output.exists():
            raise FileExistsError("Output directory already exists")
        candidate.rename(output)
    finally:
        shutil.rmtree(temp)
    return output / "schema-audit.json"


def main(argv: list[str] | None = None) -> int:
    """Command line for local or CI candidate recovery."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-dir", type=Path, help="Reuse exact cached raw files")
    args = parser.parse_args(argv)
    try:
        report_path = capture(args.output, args.source_dir)
        report = json.loads(report_path.read_bytes())
        print("Verified original capture SHA-256 values.")
        print(json.dumps(report["core_view_profiles"], indent=2, sort_keys=True))
        print(f"Schema audit: {report_path}")
    except (OSError, ValueError, sqlite3.Error) as exc:
        parser.exit(1, f"ERROR: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
