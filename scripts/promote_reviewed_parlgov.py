#!/usr/bin/env python3
"""Stage the exact reviewed ParlGov 2024 V1 artifact for canonical registration.

No network, implicit latest release, automatic publication, or consumer claim.
The registration workflow runs the repository generators and tests before pushing
a separate review branch. Original publisher files are copied byte for byte.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sqlite3
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import capture_pinned_parlgov as capture

SLUG = "parlgov-2024-v1"
TITLE = "ParlGov 2024 V1: complete SQLite database and codebook"
DOI = "https://doi.org/10.7910/DVN/2VZ5ZC"
RUN_URL = "https://github.com/DiogoRibeiro7/data/actions/runs/47222718194"
AUDIT_SHA256 = "7f7ff29bea335e45573d441c4ffa44ced862135c6b58e98081b84756278ca21f"
EXPECTED_COUNTS = {
    "national_elections": 845,
    "target_period_elections": 610,
    "countries": 37,
    "cabinets": 1621,
    "parties": 1707,
    "duplicate_cabinet_party_groups": 7,
    "cabinet_without_pm_flag": 37,
}
DESCRIPTION = (
    "Unmodified public CC0 release 2024 V1 experimental SQLite database and "
    "release codebook. Observed: 845 national parliamentary elections, "
    "183 European Parliament elections, 1,621 cabinets and 1,707 parties "
    "across 37 countries, with electoral records through June 2023. "
    "Experimental historical coverage and analytical eligibility require review."
)


@dataclass(frozen=True)
class ReviewedFile:
    """One exact original file from the reviewed capture."""

    filename: str
    format: str
    sha256: str
    url: str
    captured_at: str
    content: bytes


def digest(raw: bytes) -> str:
    """Hash the exact supplied bytes."""
    return hashlib.sha256(raw).hexdigest()


def read_regular(path: Path) -> bytes:
    """Read an expected regular file, never a symlink."""
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected regular file: {path.name}")
    return path.read_bytes()


def observed_counts(database: Path) -> dict[str, int]:
    """Independently reproduce the reviewed source-grain counts, read-only."""
    sql = {
        "national_elections": "SELECT COUNT(DISTINCT election_id) FROM view_election WHERE election_type='parliament'",
        "target_period_elections": "SELECT COUNT(DISTINCT election_id) FROM view_election WHERE election_type='parliament' AND election_date BETWEEN '1952-01-01' AND '2025-12-31'",
        "countries": "SELECT COUNT(DISTINCT country_id) FROM view_election WHERE election_type='parliament'",
        "cabinets": "SELECT COUNT(DISTINCT cabinet_id) FROM view_cabinet",
        "parties": "SELECT COUNT(DISTINCT party_id) FROM view_party",
        "duplicate_cabinet_party_groups": "SELECT COUNT(*) FROM (SELECT cabinet_id, party_id FROM view_cabinet GROUP BY cabinet_id, party_id HAVING COUNT(*) > 1)",
        "cabinet_without_pm_flag": "SELECT COUNT(*) FROM (SELECT cabinet_id FROM view_cabinet GROUP BY cabinet_id HAVING SUM(prime_minister)=0)",
    }
    uri = database.resolve().as_uri() + "?mode=ro&immutable=1"
    connection = sqlite3.connect(uri, uri=True)
    try:
        connection.execute("PRAGMA query_only=ON")
        connection.execute("PRAGMA trusted_schema=OFF")
        if connection.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
            raise ValueError("Database integrity check failed")
        result = {}
        for label, query in sql.items():
            row = connection.execute(query).fetchone()
            if row is None or type(row[0]) is not int:
                raise ValueError(f"Unexpected count: {label}")
            result[label] = row[0]
        return result
    finally:
        connection.close()


def verify_candidate(candidate: Path) -> tuple[ReviewedFile, ...]:
    """Authenticate candidate evidence, original bytes and observed database grain."""
    plan, receipt = capture.read_evidence()
    if digest(read_regular(candidate / "plan.json")) != capture.PLAN_SHA256:
        raise ValueError("Candidate plan differs from reviewed plan")
    if digest(read_regular(candidate / "original-receipt.json")) != capture.RECEIPT_SHA256:
        raise ValueError("Candidate original receipt differs from reviewed receipt")
    audit_bytes = read_regular(candidate / "schema-audit.json")
    if digest(audit_bytes) != AUDIT_SHA256:
        raise ValueError("Candidate audit differs from independently reviewed audit")
    audit = json.loads(audit_bytes)
    if audit["original_bytes_reverified"] is not True or audit["sqlite_integrity_check"] != "ok":
        raise ValueError("Candidate audit does not attest successful recovery")
    raw_dir = candidate / "raw"
    if raw_dir.is_symlink() or {p.name for p in raw_dir.iterdir()} != {
        entry["filename"] for entry in receipt["files"]
    }:
        raise ValueError("Unexpected raw source inventory")

    records = []
    formats = {entry["filename"]: entry["format"] for entry in plan["files"]}
    for entry in receipt["files"]:
        name = capture.acquisition.safe_filename(entry["filename"])
        raw = read_regular(raw_dir / name)
        if len(raw) != entry["bytes"] or digest(raw) != entry["sha256"]:
            raise ValueError(f"Original SHA-256 or size mismatch: {name}")
        # The publisher used MD5. SHA-256 above is the independent stronger pin.
        if (entry["publisher_checksum_type"] != "MD5"
                or hashlib.md5(raw, usedforsecurity=False).hexdigest() != entry["publisher_checksum"]):
            raise ValueError(f"Publisher checksum mismatch: {name}")
        records.append(ReviewedFile(name, formats[name], entry["sha256"],
                                    entry["url"], entry["captured_at"], raw))

    database = raw_dir / "parlgov-experimental.db"
    if audit["database_sha256"] != digest(read_regular(database)):
        raise ValueError("Audit and database identity disagree")
    if observed_counts(database) != EXPECTED_COUNTS:
        raise ValueError("Reviewed database counts changed")
    if digest(read_regular(database)) != audit["database_sha256"]:
        raise ValueError("Database changed during inspection")
    return tuple(sorted(records, key=lambda item: item.filename))


def metadata(files: tuple[ReviewedFile, ...]) -> dict[str, Any]:
    """Create canonical registry metadata without claiming analytical readiness."""
    return {
        "schema_version": 1, "id": SLUG, "title": TITLE,
        "description": DESCRIPTION,
        "domain": ["political-science", "elections", "governments", "democracy"],
        "source": {
            "publisher": "Holger Döring and Philip Manow (Harvard Dataverse)",
            "url": DOI, "retrieved_at": "2026-12-03",
            "snapshot": (
                "ParlGov release 2024, Dataverse V1 (1.0); original capture "
                f"receipt SHA-256 {capture.RECEIPT_SHA256}; "
                f"recovered artifact audit SHA-256 {AUDIT_SHA256}"
            ),
        },
        "license": {
            "name": "CC0 1.0 (exact unrestricted Dataverse release files)",
            "url": "https://creativecommons.org/publicdomain/zero/1.0/",
            "redistribution": "allowed",
        },
        "citation": {
            "text": "Döring, Holger and Philip Manow (2024). Parliaments and Governments Database (ParlGov): Release 2024. Harvard Dataverse, V1. doi:10.7910/DVN/2VZ5ZC.",
            "url": DOI,
        },
        "files": [
            {
                "path": f"raw/{record.filename}", "role": "raw",
                "format": record.format, "sha256": record.sha256,
                "notes": f"Unmodified original file; {len(record.content)} bytes; captured {record.captured_at}; {record.url}",
            }
            for record in files
        ],
        "lineage": [],
    }


def adoption_policy(policy: dict[str, Any]) -> dict[str, Any]:
    """Document temporary source-before-consumer adoption, not a fake consumer."""
    exemptions = policy["exemptions"]
    if not isinstance(exemptions, list):
        raise ValueError("Invalid adoption policy exemptions")
    if any(item["dataset_id"] == SLUG for item in exemptions):
        raise ValueError("ParlGov adoption exemption already exists")
    return {
        **policy,
        "exemptions": [
            *exemptions,
            {
                "dataset_id": SLUG,
                "rationale": (
                    "Reviewed source registration precedes the source-specific "
                    "Medium-Blog/electoral-fatigue-analysis adapter (merged "
                    "panel contract PR #856). Remove this exemption when the "
                    "implemented consumer registers exact canonical paths, "
                    "SHA-256 values and the merged registry/consumer commits."
                ),
            },
        ],
    }


def promote(candidate: Path, root: Path) -> Path:
    """Prepare a fresh canonical dataset in a checkout, without pushing Git."""
    root = root.resolve()
    target = root / "datasets" / SLUG
    if target.exists() or target.is_symlink():
        raise FileExistsError(f"Refusing to overwrite {target}")
    policy_file = root / "reports" / "canonical-adoption-policy.json"
    original_policy = read_regular(policy_file)
    updated_policy = adoption_policy(json.loads(original_policy))
    files = verify_candidate(candidate)
    # Write only authenticated source bytes into a temporary directory.
    stage = Path(tempfile.mkdtemp(prefix=".parlgov-", dir=target.parent))
    installed = False
    try:
        raw = stage / "raw"
        raw.mkdir()
        for file in files:
            (raw / file.filename).write_bytes(file.content)
            if digest(read_regular(raw / file.filename)) != file.sha256:
                raise ValueError("Staged source checksum mismatch")
        # JSON is a valid YAML 1.2 document; deterministic, no serializer dependency.
        (stage / "metadata.yaml").write_text(
            json.dumps(metadata(files), indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        (stage / "README.md").write_text(
            f"# {TITLE}\n\n{DESCRIPTION}\n\n"
            f"## Source and licence\n\n[Release DOI]({DOI}); CC0 1.0 for the exact "
            "unrestricted files; cite Döring and Manow (2024) and underlying providers "
            "as identified by ParlGov. See the [source review](../../external/parlgov-2024/README.md), "
            "[original plan](../../external/parlgov-2024/capture-2026-12-03/plan.json), "
            "[original receipt](../../external/parlgov-2024/capture-2026-12-03/receipt.json) "
            f"and [successful recovery run]({RUN_URL}).\n\n"
            "## Interpretation limits\n\n"
            "The database has 610 national parliamentary elections in 1952–2025 "
            "before any study-specific eligibility checks; observations end in June 2023. "
            "The cabinet view has seven duplicate cabinet-party key groups and 37 cabinet IDs "
            "without a PM flag. These are source diagnostics, not imputations or an analysis "
            "sample. The experimental database contains heterogeneous historical records and "
            "alliance/caretaker conventions. Do not equate parliamentary membership with cabinet "
            "membership or absent party results with zero votes. The companion must validate "
            "party identity, source coverage, formation timing and exclusions before estimation. "
            "ParlGov overlaps REPDEM source lineage; use national sources for independent checks.\n",
            encoding="utf-8",
        )
        if target.exists() or target.is_symlink():
            raise FileExistsError(f"Refusing to overwrite {target}")
        if read_regular(policy_file) != original_policy:
            raise ValueError("Adoption policy changed during staging")
        stage.rename(target)
        installed = True
        policy_file.write_text(json.dumps(updated_policy, indent=2, ensure_ascii=False) + "\n",
                               encoding="utf-8")
    except Exception:
        if installed:
            shutil.rmtree(target)
            policy_file.write_bytes(original_policy)
        raise
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    return target


def main(argv: list[str] | None = None) -> int:
    """Stage reviewed candidate bytes; registry validation is a separate step."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--root", type=Path, default=capture.acquisition.ROOT)
    args = parser.parse_args(argv)
    try:
        target = promote(args.candidate, args.root)
        print(f"Staged {target}; regenerate and validate registry before review.")
    except (OSError, ValueError, sqlite3.Error) as exc:
        parser.exit(1, f"ERROR: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
