#!/usr/bin/env python3
"""Copy every registry file to Cloudflare R2, keyed by its SHA-256.

Git holds the files today, R2 is a second copy outside git. Each file listed in
``datasets/*/metadata.yaml`` is stored once under ``sha256/<hash>``, so the key is the identity: a file
already in the bucket is skipped, the same bytes used by two datasets are stored once, and an object
can be checked by hashing it. Every run also writes ``manifests/<commit>.json`` and
``manifests/latest.json``, which map dataset, path and SHA-256 to the key.

Runs in GitHub Actions (``.github/workflows/r2-mirror.yml``) with the secrets R2_ACCOUNT_ID,
R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY and R2_BUCKET (optional R2_ENDPOINT, for a bucket in a
jurisdiction such as https://<account>.eu.r2.cloudflarestorage.com).

    python scripts/mirror_to_r2.py                # upload what is missing, check each new upload
    python scripts/mirror_to_r2.py --verify-all   # also download every object and hash it
    python scripts/mirror_to_r2.py --dry-run      # list what would be uploaded, no credentials needed
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
MISSING_CODES = {"404", "NoSuchKey", "NotFound"}


def key_for(sha256: str) -> str:
    return f"sha256/{sha256}"


def inventory(root: Path = ROOT) -> list[dict[str, Any]]:
    """Every file of every dataset, with its bytes checked against the recorded SHA-256."""
    items, errors = [], []
    for meta_path in sorted((root / "datasets").glob("*/metadata.yaml")):
        meta = yaml.safe_load(meta_path.read_text(encoding="utf-8"))
        for entry in meta.get("files", []):
            path = meta_path.parent / entry["path"]
            relative = path.relative_to(root).as_posix()
            if not path.exists():
                errors.append(f"{relative}: listed in metadata but missing")
                continue
            body = path.read_bytes()
            digest = hashlib.sha256(body).hexdigest()
            if digest != entry.get("sha256"):
                errors.append(f"{relative}: SHA-256 {digest}, metadata says {entry.get('sha256')}")
                continue
            items.append({"dataset_id": meta["id"], "path": relative, "sha256": digest, "bytes": len(body)})
    if errors:
        raise SystemExit("files do not match their metadata, nothing uploaded:\n  " + "\n  ".join(errors))
    return items


def _missing(exc: Exception) -> bool:
    code = str(getattr(exc, "response", {}).get("Error", {}).get("Code", ""))
    return code in MISSING_CODES


def _remote_size(client: Any, bucket: str, key: str) -> int | None:
    try:
        return int(client.head_object(Bucket=bucket, Key=key)["ContentLength"])
    except Exception as exc:
        if _missing(exc):
            return None
        raise


def _remote_sha256(client: Any, bucket: str, key: str) -> str:
    body = client.get_object(Bucket=bucket, Key=key)["Body"].read()
    return hashlib.sha256(body).hexdigest()


def mirror(client: Any, bucket: str, items: list[dict[str, Any]], root: Path = ROOT, verify_all: bool = False) -> dict[str, Any]:
    """Upload missing objects, check new ones (or all) by hashing them back."""
    unique: dict[str, dict[str, Any]] = {}
    for item in items:
        unique.setdefault(item["sha256"], item)
    uploaded, present, replaced, failed = [], [], [], []
    for sha, item in unique.items():
        key = key_for(sha)
        size = _remote_size(client, bucket, key)
        if size == item["bytes"]:
            present.append(sha)
        else:
            if size is not None:
                replaced.append(f"{key}: {size} bytes in R2, {item['bytes']} expected")
            client.put_object(
                Bucket=bucket,
                Key=key,
                Body=(root / item["path"]).read_bytes(),
                ContentType="application/octet-stream",
                Metadata={"sha256": sha, "first-path": item["path"]},
            )
            uploaded.append(sha)
        if (sha in uploaded or verify_all) and _remote_sha256(client, bucket, key) != sha:
            failed.append(f"{key} ({item['path']})")
    return {"files": len(items), "objects": len(unique), "uploaded": uploaded, "present": present,
            "replaced": replaced, "failed": failed, "verified": len(unique) if verify_all else len(uploaded)}


def manifest(items: list[dict[str, Any]], commit: str) -> dict[str, Any]:
    return {
        "commit": commit,
        "generated_at": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "key_format": "sha256/<sha256 of the file bytes>",
        "files": [dict(item, key=key_for(item["sha256"])) for item in items],
    }


def publish_manifest(client: Any, bucket: str, doc: dict[str, Any]) -> list[str]:
    body = (json.dumps(doc, indent=1) + "\n").encode("utf-8")
    keys = [f"manifests/{doc['commit']}.json", "manifests/latest.json"]
    for key in keys:
        client.put_object(Bucket=bucket, Key=key, Body=body, ContentType="application/json")
    return keys


def report(result: dict[str, Any], bucket: str) -> str:
    lines = [
        f"### R2 mirror: {bucket}",
        "",
        f"- {result['files']} registry files, {result['objects']} distinct objects",
        f"- uploaded {len(result['uploaded'])}, already present {len(result['present'])}",
        f"- hashed back from R2: {result['verified']}, mismatches {len(result['failed'])}",
    ]
    lines += [f"- replaced (wrong size in R2): {r}" for r in result["replaced"]]
    lines += [f"- MISMATCH: {f}" for f in result["failed"]]
    return "\n".join(lines) + "\n"


def client_from_env() -> tuple[Any, str]:
    import boto3
    from botocore.config import Config

    env = {name: os.environ.get(name, "") for name in ("R2_ACCOUNT_ID", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY", "R2_BUCKET")}
    absent = [name for name, value in env.items() if not value]
    if absent:
        raise SystemExit("missing secrets: " + ", ".join(absent))
    endpoint = os.environ.get("R2_ENDPOINT") or f"https://{env['R2_ACCOUNT_ID']}.r2.cloudflarestorage.com"
    client = boto3.client(
        "s3",
        endpoint_url=endpoint,
        aws_access_key_id=env["R2_ACCESS_KEY_ID"],
        aws_secret_access_key=env["R2_SECRET_ACCESS_KEY"],
        region_name="auto",
        config=Config(request_checksum_calculation="when_required", response_checksum_validation="when_required",
                      retries={"max_attempts": 8, "mode": "standard"}),
    )
    client.head_bucket(Bucket=env["R2_BUCKET"])
    return client, env["R2_BUCKET"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--verify-all", action="store_true", help="download every object and check its SHA-256")
    parser.add_argument("--dry-run", action="store_true", help="only list the files that would be mirrored")
    args = parser.parse_args()
    items = inventory()
    if args.dry_run:
        print(f"{len(items)} files, {len({i['sha256'] for i in items})} objects, {sum(i['bytes'] for i in items):,} bytes")
        return 0
    client, bucket = client_from_env()
    result = mirror(client, bucket, items, verify_all=args.verify_all)
    keys = publish_manifest(client, bucket, manifest(items, os.environ.get("GITHUB_SHA", "local")))
    text = report(result, bucket) + f"- manifest: {', '.join(keys)}\n"
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as handle:
            handle.write(text)
    return 1 if result["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
