#!/usr/bin/env python3
"""Store the exact files of a consumer contract as a canonical snapshot dataset.

Some upstream hosts cannot be reached from every environment, so this runs in GitHub Actions
(``.github/workflows/acquire-snapshot.yml``). A request file in ``acquisitions/`` names the target
dataset, the external record it comes from and the consumer contract (a URL at a fixed commit) that
lists every file with its URL and SHA-256:

    {
      "dataset_id": "boem-gulf-of-mexico-lease-sale-bids-2026-12-02",
      "external_record": "boem-gulf-of-mexico-lease-sale-bids",
      "contract_url": "https://raw.githubusercontent.com/<owner>/<repo>/<commit>/data_sources/<name>.json",
      "domain": ["economics", "auctions"],
      "allow_revised": false
    }

An optional ``"paths"`` list keeps only the contract files whose path starts with one of its prefixes,
so a consumer contract that mixes several sources can be stored one source per dataset (each prefix
must match at least one file). Files of 25 MiB or more need ``"large_file_reviewed": true`` in the
request, which is copied to their entries in ``metadata.yaml`` (the validator requires it); without
it nothing is written.

Every file is downloaded and checked against the contract. If any file differs and
``allow_revised`` is false, nothing is written and the script stops, listing what changed. Otherwise
the files go to ``datasets/<dataset_id>/raw/`` with a schema-valid ``metadata.yaml`` and a README,
``.gitattributes`` gets a ``-text`` line so the bytes stay exact, and
``reports/canonical-adoption-policy.json`` gets a temporary adoption exemption until the consumer
that switches to the snapshot is recorded in ``consumers/``.

    python scripts/acquire_contract_snapshot.py acquisitions/<dataset_id>.json
    python scripts/acquire_contract_snapshot.py acquisitions/<dataset_id>.json --undo
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import shutil
import sys
import time
import urllib.request
from collections.abc import Callable
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) DiogoRibeiro7-data-registry/1.0 (dfr@esmad.ipp.pt)"
REVIEW_LARGE_FILE_BYTES = 25 * 1024 * 1024
ALLOWED = {
    "allowed",
    "allowed-with-attribution",
    "public-domain",
    "public-domain-federal-work",
    "permitted-with-attribution",
}


def download(url: str, attempts: int = 6) -> bytes:
    """GET with retries; gateways such as Mendeley's answer 502 now and then."""
    last: Exception | None = None
    for attempt in range(attempts):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(request, timeout=180) as response:
                return response.read()
        except Exception as exc:  # network errors are retried, then reported
            last = exc
            time.sleep(min(60, 5 * 2**attempt))
    raise RuntimeError(f"{url}: {last}")


def stored_name(contract_path: str) -> str:
    """Path under raw/: the contract path without a leading raw/ or data/ directory."""
    parts = Path(contract_path).parts
    while parts and parts[0] in ("raw", "data"):
        parts = parts[1:]
    return "/".join(parts)


def file_format(name: str) -> str:
    suffix = Path(name).suffix.lower().lstrip(".")
    return suffix or "bin"


def select(items: list[dict], prefixes: list[str] | None) -> list[dict]:
    """The contract files whose path starts with one of ``prefixes`` (all files when there are none)."""
    if not prefixes:
        return list(items)
    unmatched = [p for p in prefixes if not any(item["path"].startswith(p) for item in items)]
    if unmatched:
        raise SystemExit(f"no contract file starts with {', '.join(unmatched)}")
    return [item for item in items if item["path"].startswith(tuple(prefixes))]


def acquire(request: dict, root: Path = ROOT, fetch: Callable[[str], bytes] = download, today: str | None = None) -> dict:
    today = today or dt.date.today().isoformat()
    dataset_id = request["dataset_id"]
    target = root / "datasets" / dataset_id
    if target.exists():
        raise SystemExit(f"{target} already exists")
    record_path = root / "external" / request["external_record"] / "metadata.yaml"
    record = yaml.safe_load(record_path.read_text(encoding="utf-8"))
    rights = str(record.get("redistribution") or record.get("usage", {}).get("redistribution", ""))
    if rights not in ALLOWED:
        raise SystemExit(f"{request['external_record']}: redistribution is '{rights}', not storable")

    contract = json.loads(fetch(request["contract_url"]).decode("utf-8"))
    items = select(contract["files"], request.get("paths"))
    results, revised = [], []
    for item in items:
        body = fetch(item["url"])
        digest = hashlib.sha256(body).hexdigest()
        row = {"item": item, "body": body, "sha256": digest, "matches": digest == item.get("sha256")}
        if not row["matches"]:
            revised.append(f"{item['path']}: {len(body)} bytes, SHA-256 {digest} (pinned {item.get('sha256')})")
        results.append(row)
    if revised and not request.get("allow_revised", False):
        raise SystemExit("files differ from the contract; nothing written:\n  " + "\n  ".join(revised))
    large = [row["item"]["path"] for row in results if len(row["body"]) >= REVIEW_LARGE_FILE_BYTES]
    if large and request.get("large_file_reviewed") is not True:
        raise SystemExit(
            "files of 25 MiB or more need \"large_file_reviewed\": true in the request; nothing written:\n  "
            + "\n  ".join(large)
        )

    (target / "raw").mkdir(parents=True)
    files = []
    for row in results:
        name = stored_name(row["item"]["path"])
        out = target / "raw" / name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(row["body"])
        note = f"Exact upstream file, {len(row['body']):,} bytes. URL: {row['item']['url']}"
        if not row["matches"]:
            note += f" Differs from the consumer's earlier pin {row['item'].get('sha256')}."
        entry = {
            "path": f"raw/{name}",
            "role": "raw",
            "format": file_format(name),
            "compression": "zip" if name.endswith(".zip") else None,
            "sha256": row["sha256"],
            "notes": note,
        }
        if len(row["body"]) >= REVIEW_LARGE_FILE_BYTES:
            entry["large_file_reviewed"] = True
        files.append(entry)
    licence = record["license"]
    metadata = {
        "schema_version": 1,
        "id": dataset_id,
        "title": f"{record['title']} (snapshot {today})",
        "description": (
            f"Exact upstream files behind the external reference {request['external_record']}, downloaded on {today} "
            f"in GitHub Actions and checked against the consumer contract, so consumers read immutable bytes "
            f"instead of the live host. {len(files)} files."
        ),
        "domain": request["domain"],
        "source": {
            "publisher": record["publisher"],
            "url": record["source_url"],
            "retrieved_at": today,
            "snapshot": f"{len(files)} files listed in {request['contract_url']}",
        },
        "license": {"name": licence["name"], "url": licence["url"], "redistribution": "allowed"},
        "files": files,
        "lineage": [],
    }
    (target / "metadata.yaml").write_text(yaml.safe_dump(metadata, sort_keys=False, allow_unicode=True, width=100), encoding="utf-8")
    consumers = ", ".join(f"`{c}`" for c in record.get("consumers", [])) or "see consumers/"
    readme = [
        f"# {record['title']} (snapshot of {today})",
        "",
        f"Source: {record['publisher']}, {record['source_url']}. Licence: [{licence['name']}]({licence['url']}).",
        "",
        "## Why the bytes are stored here",
        "",
        "Consumers used to download these files from the live host, which can change or remove them. These are the exact "
        f"files listed in the consumer contract, downloaded on {today} and checked against it"
        + (" (some differed from the earlier pins, see `metadata.yaml`)." if revised else " (every file matched its pin).")
        + f" The live-host history stays in [`external/{request['external_record']}`](../../external/{request['external_record']}/).",
        "",
        "## Files",
        "",
        f"{len(files)} files in `raw/`, in the folder layout of the contract; URL, size and SHA-256 of each are in `metadata.yaml`.",
        "",
        "## Consumers",
        "",
        f"{consumers}, through the contract named in `metadata.yaml`. See `consumers/`.",
        "",
    ]
    (target / "README.md").write_text("\n".join(readme), encoding="utf-8")
    attributes = root / ".gitattributes"
    line = f"datasets/{dataset_id}/raw/** -text"
    text = attributes.read_text(encoding="utf-8") if attributes.exists() else ""
    if line not in text.splitlines():
        attributes.write_text(text.rstrip("\n") + "\n" + line + "\n", encoding="utf-8")
    users = ", ".join(record.get("consumers", [])) or "its consumer"
    _set_exemption(
        root,
        dataset_id,
        f"Acquired on {today} from the files listed in {request['contract_url']}. {users} switches to these "
        "files in a following commit. Remove this exemption when consumers/ records that consumer commit, "
        "the merged registry commit and the SHA-256 of the files it reads.",
    )
    return {"dataset_id": dataset_id, "files": len(files), "revised": revised}


def _set_exemption(root: Path, dataset_id: str, rationale: str | None) -> None:
    """Add (or, with rationale None, remove) the temporary canonical-adoption exemption.

    A new canonical dataset needs an active consumer, but the consumer can only point at the snapshot
    once it is committed, so the acquisition records the gap in the adoption policy, as the other
    promotion scripts do.
    """
    path = root / "reports" / "canonical-adoption-policy.json"
    if not path.exists():
        return
    policy = json.loads(path.read_text(encoding="utf-8"))
    kept = [item for item in policy["exemptions"] if item["dataset_id"] != dataset_id]
    if rationale is not None:
        kept.append({"dataset_id": dataset_id, "rationale": rationale})
    policy["exemptions"] = kept
    path.write_text(json.dumps(policy, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def undo(dataset_id: str, root: Path = ROOT) -> None:
    """Remove everything a failed acquisition may have written for one dataset."""
    target = root / "datasets" / dataset_id
    if target.exists():
        shutil.rmtree(target)
    attributes = root / ".gitattributes"
    if attributes.exists():
        line = f"datasets/{dataset_id}/raw/** -text"
        kept = [x for x in attributes.read_text(encoding="utf-8").splitlines() if x != line]
        attributes.write_text("\n".join(kept) + "\n", encoding="utf-8")
    _set_exemption(root, dataset_id, None)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("request", type=Path)
    parser.add_argument("--undo", action="store_true", help="remove what a failed run wrote for this request")
    args = parser.parse_args()
    request = json.loads(args.request.read_text(encoding="utf-8"))
    if args.undo:
        undo(request["dataset_id"])
        return
    result = acquire(request)
    print(json.dumps(result, indent=1))
    sys.exit(0)


if __name__ == "__main__":
    main()
