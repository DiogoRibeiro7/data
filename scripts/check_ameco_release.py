#!/usr/bin/env python3
"""Compare the live AMECO bulk file with the newest stored snapshot.

The Commission serves AMECO from a single URL and replaces the file at every forecast (and
sometimes re-issues it within a release). Consumers read the stored snapshots in
``datasets/ec-ameco-*``, so a new file on the live URL never breaks them; this script only
reports that one exists, member by member, so that moving to it is a reviewed decision.

    python scripts/check_ameco_release.py --report ameco-watch/report.md --github-output "$GITHUB_OUTPUT"

Exit status is 0 whether or not the live file changed; the workflow reads ``changed`` from the
GitHub output and opens an issue.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import urllib.request
import zipfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
USER_AGENT = "DiogoRibeiro7-data-registry-ameco-watch/1.0"


@dataclass(frozen=True)
class Snapshot:
    dataset_id: str
    url: str
    path: Path
    sha256: str


def latest_snapshot(root: Path = ROOT) -> Snapshot:
    """The stored AMECO snapshot with the latest retrieval date (ties broken by dataset id)."""
    candidates = []
    for meta_path in sorted((root / "datasets").glob("ec-ameco-*/metadata.yaml")):
        meta = yaml.safe_load(meta_path.read_text(encoding="utf-8"))
        files = [f for f in meta["files"] if f["path"].endswith("ameco0.zip")]
        if len(files) != 1:
            continue
        retrieved = str(meta["source"]["retrieved_at"])
        candidates.append(
            (retrieved, meta["id"], Snapshot(meta["id"], meta["source"]["url"], meta_path.parent / files[0]["path"], files[0]["sha256"]))
        )
    if not candidates:
        raise SystemExit("no stored AMECO snapshot under datasets/ec-ameco-*")
    return max(candidates, key=lambda c: (c[0], c[1]))[2]


def download(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=300) as response:
        return response.read()


def members(data: bytes) -> dict[str, tuple[str, int, int]]:
    """name -> (date, size, CRC-32) for every member of a zip archive."""
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        return {i.filename: ("%04d-%02d-%02d" % i.date_time[:3], i.file_size, i.CRC) for i in z.infolist()}


def compare(stored: bytes, live: bytes) -> dict:
    old, new = members(stored), members(live)
    return {
        "changed": hashlib.sha256(stored).hexdigest() != hashlib.sha256(live).hexdigest(),
        "live_sha256": hashlib.sha256(live).hexdigest(),
        "live_bytes": len(live),
        "added": sorted(set(new) - set(old)),
        "removed": sorted(set(old) - set(new)),
        "modified": sorted(k for k in set(old) & set(new) if old[k][2] != new[k][2]),
        "live_members": new,
    }


def report(snapshot: Snapshot, stored_bytes: int, result: dict) -> str:
    lines = ["# AMECO release watch", ""]
    lines.append(f"Stored snapshot: `{snapshot.dataset_id}`, {stored_bytes:,} bytes, SHA-256 `{snapshot.sha256}`.")
    lines.append(f"Live file: {snapshot.url}, {result['live_bytes']:,} bytes, SHA-256 `{result['live_sha256']}`.")
    lines.append("")
    if not result["changed"]:
        lines.append("The live file is the stored snapshot. Nothing to do.")
        return "\n".join(lines) + "\n"
    lines.append("**The live file differs from the stored snapshot.** Consumers are not affected: they read the snapshot.")
    lines.append("")
    for key, label in (("modified", "Members with different contents"), ("added", "New members"), ("removed", "Members no longer present")):
        if result[key]:
            lines.append(f"{label}: " + ", ".join(f"`{m}`" for m in result[key]) + ".")
    lines.append("")
    lines.append("Live members (date, bytes):")
    lines.append("")
    for name, (date, size, _) in sorted(result["live_members"].items(), key=lambda kv: int("".join(c for c in kv[0] if c.isdigit()) or 0)):
        lines.append(f"- `{name}` {date}, {size:,}")
    lines.append("")
    lines.append("To move a consumer: store the new bytes as `datasets/ec-ameco-<season>-<year>-<date>/` with its own record,")
    lines.append("rerun the consumer on it, compare its reference output, and move its contract in a reviewed change.")
    return "\n".join(lines) + "\n"


def run(fetch: Callable[[str], bytes] = download, root: Path = ROOT) -> tuple[Snapshot, dict, str]:
    snapshot = latest_snapshot(root)
    stored = snapshot.path.read_bytes()
    if hashlib.sha256(stored).hexdigest() != snapshot.sha256:
        raise SystemExit(f"{snapshot.path}: stored bytes do not match the SHA-256 in the record")
    result = compare(stored, fetch(snapshot.url))
    return snapshot, result, report(snapshot, len(stored), result)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--report", type=Path, help="write a Markdown report here")
    parser.add_argument("--github-output", type=Path, help="append changed=, live_sha256= and snapshot= here")
    args = parser.parse_args()
    snapshot, result, text = run()
    print(text)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(text, encoding="utf-8")
    if args.github_output:
        with args.github_output.open("a", encoding="utf-8") as out:
            out.write(f"changed={'true' if result['changed'] else 'false'}\n")
            out.write(f"live_sha256={result['live_sha256']}\n")
            out.write(f"snapshot={snapshot.dataset_id}\n")


if __name__ == "__main__":
    main()
