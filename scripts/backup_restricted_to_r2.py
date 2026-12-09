#!/usr/bin/env python3
"""Keep a private R2 copy of sources whose licence does not allow storing them in this repository.

Some consumer contracts read files that cannot be redistributed (no licence, or terms that cover only
live publication). Their bytes never enter git. This script downloads the files a contract lists, keeps
only those that match the pinned SHA-256, and stores them in the private R2 bucket under
``restricted/sha256/<hash>``, apart from the public-registry mirror (``sha256/``). It also writes
``restricted/manifests/<external record>.json`` with the paths, original URLs, hashes and licence status.
The copy is for the owner's own reproductions if an upstream file disappears. It is not published.

Uploads stop at the storage cap of ``scripts/mirror_to_r2.Budget`` (8 GB by default, R2_BUDGET_GB to
change it), so the bucket stays inside Cloudflare's free tier. A file past the cap is reported and
not downloaded.

Some hosts refuse automated downloads from servers (cepr.org answers GitHub's runners with HTTP 403).
Such a file is reported as unreachable and the run fails, while the other sources carry on. Upload it
once from your own machine to ``restricted/sha256/<its pinned SHA-256>``, for example with
``npx wrangler r2 object put <bucket>/restricted/sha256/<hash> --file <file> --remote``. The next run
finds it, hashes it back and lists it in the manifest.

A request file in ``private-backups/`` names the external record and the contract at a fixed commit:

    {
      "external_record": "roses-wolf-regional-gdp-v7",
      "contract_url": "https://raw.githubusercontent.com/<owner>/<repo>/<commit>/data_sources/<name>.json",
      "reason": "No licence stated, so the bytes cannot be stored in the public registry."
    }

An optional ``"paths": ["<prefix>/", ...]`` keeps only the contract files whose path starts with one of
the prefixes, for a contract that also lists sources stored elsewhere.

    python scripts/backup_restricted_to_r2.py                  # back up what is missing
    python scripts/backup_restricted_to_r2.py --verify-all     # also hash every stored object back
    python scripts/backup_restricted_to_r2.py --restore <external record> --to <folder>

Runs in GitHub Actions (``.github/workflows/r2-restricted-backup.yml``) with the R2 secrets; a restore
on your own machine needs the same four variables in the environment. Nothing prints file contents.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import yaml

try:  # imported as scripts.backup_restricted_to_r2 in tests, run as a script in Actions
    from scripts.acquire_contract_snapshot import download, select
    from scripts.mirror_to_r2 import Budget, _remote_sha256, _remote_size, client_from_env
except ImportError:  # pragma: no cover - script execution path
    from acquire_contract_snapshot import download, select
    from mirror_to_r2 import Budget, _remote_sha256, _remote_size, client_from_env

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "restricted"


def key_for(sha256: str) -> str:
    return f"{PREFIX}/sha256/{sha256}"


def manifest_key(record: str) -> str:
    return f"{PREFIX}/manifests/{record}.json"


def load_requests(root: Path = ROOT) -> list[dict[str, Any]]:
    requests = []
    for path in sorted((root / "private-backups").glob("*.json")):
        request = json.loads(path.read_text(encoding="utf-8"))
        for field in ("external_record", "contract_url", "reason"):
            if not request.get(field):
                raise SystemExit(f"{path}: missing {field}")
        requests.append(request)
    return requests


def back_up(
    client: Any,
    bucket: str,
    request: dict[str, Any],
    root: Path = ROOT,
    fetch: Callable[[str], bytes] = download,
    verify_all: bool = False,
    today: str | None = None,
    budget: Budget | None = None,
) -> dict[str, Any]:
    """Store every file of one contract that matches its pin; report the rest without storing them."""
    record_id = request["external_record"]
    record = yaml.safe_load((root / "external" / record_id / "metadata.yaml").read_text(encoding="utf-8"))
    contract = json.loads(fetch(request["contract_url"]).decode("utf-8"))
    stored, present, differs, unreachable, failed, over_budget, files = [], [], [], [], [], [], []
    for item in select(contract["files"], request.get("paths")):
        sha, key = item["sha256"], key_for(item["sha256"])
        size = _remote_size(client, bucket, key)
        if size == item["bytes"]:
            present.append(item["path"])
            if verify_all and _remote_sha256(client, bucket, key) != sha:
                failed.append(f"{item['path']}: object in R2 does not hash to {sha}")
        else:
            if budget is not None and not budget.allow(item["bytes"]):
                over_budget.append(f"{item['path']}: {budget.refusal(item['bytes'])}. Not downloaded.")
                continue
            try:
                body = fetch(item["url"])
            except Exception as exc:  # a host that refuses the runner must not stop the other sources
                unreachable.append(f"{item['path']}: {exc}")
                continue
            digest = hashlib.sha256(body).hexdigest()
            if digest != sha or len(body) != item["bytes"]:
                differs.append(f"{item['path']}: upstream now {len(body)} bytes, SHA-256 {digest}, pinned {sha}. Not stored.")
                continue
            client.put_object(Bucket=bucket, Key=key, Body=body, ContentType="application/octet-stream",
                              Metadata={"sha256": sha, "external-record": record_id})
            if _remote_sha256(client, bucket, key) != sha:
                failed.append(f"{item['path']}: uploaded object does not hash to {sha}")
            stored.append(item["path"])
        files.append({"path": item["path"], "source_url": item["url"], "bytes": item["bytes"], "sha256": sha, "key": key})
    manifest = {
        "external_record": record_id,
        "contract_url": request["contract_url"],
        "reason": request["reason"],
        "licence": {"name": record.get("license", {}).get("name"), "url": record.get("license", {}).get("url"),
                    "redistribution": record.get("redistribution")},
        "use": "Private backup for the owner's reproductions. Not redistributed.",
        "updated": today or dt.date.today().isoformat(),
        "files": files,
    }
    if files:
        client.put_object(Bucket=bucket, Key=manifest_key(record_id), Body=(json.dumps(manifest, indent=1) + "\n").encode(),
                          ContentType="application/json")
    return {"record": record_id, "stored": stored, "present": present, "differs": differs,
            "unreachable": unreachable, "failed": failed, "over_budget": over_budget}


def restore(client: Any, bucket: str, record: str, target: Path) -> list[Path]:
    """Download one record's files from R2 into target, at their contract paths, checking each hash."""
    manifest = json.loads(client.get_object(Bucket=bucket, Key=manifest_key(record))["Body"].read())
    written = []
    for item in manifest["files"]:
        body = client.get_object(Bucket=bucket, Key=item["key"])["Body"].read()
        if hashlib.sha256(body).hexdigest() != item["sha256"]:
            raise SystemExit(f"{item['key']}: does not hash to {item['sha256']}")
        out = target / item["path"]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(body)
        written.append(out)
    return written


def report(results: list[dict[str, Any]], bucket: str) -> str:
    lines = [f"### Restricted R2 backups: {bucket}", ""]
    for r in results:
        lines.append(f"- {r['record']}: stored {len(r['stored'])}, already present {len(r['present'])}, "
                     f"upstream differs {len(r['differs'])}, unreachable {len(r['unreachable'])}, failed {len(r['failed'])}, "
                     f"over the storage cap {len(r.get('over_budget', []))}")
        lines += [f"  - {line}" for line in r["differs"] + r["unreachable"] + r["failed"] + r.get("over_budget", [])]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--verify-all", action="store_true", help="hash every stored object back from R2")
    parser.add_argument("--restore", metavar="RECORD", help="download one record's files from R2")
    parser.add_argument("--to", type=Path, default=Path("restored"), help="folder for --restore")
    args = parser.parse_args()
    client, bucket = client_from_env()
    if args.restore:
        for path in restore(client, bucket, args.restore, args.to):
            print(f"restored {path}")
        return 0
    budget = Budget.from_bucket(client, bucket)
    results = [back_up(client, bucket, request, verify_all=args.verify_all, budget=budget) for request in load_requests()]
    text = report(results, bucket) + budget.line() + "\n"
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as handle:
            handle.write(text)
    return 1 if any(r["differs"] or r["unreachable"] or r["failed"] or r["over_budget"] for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
