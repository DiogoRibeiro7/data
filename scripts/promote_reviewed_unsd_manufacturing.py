"""Register the exact reviewed UNSD real manufacturing candidate offline.

Replay the acquisition's projections, verify every pinned byte, retain the
original requests, responses and footnotes, and never refresh the source.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
from collections import Counter
from pathlib import Path
from typing import Any

import yaml

from acquire_unsd_real_manufacturing import (
    COUNTRY_CODES,
    ITEM,
    SERIES_ID,
    SOURCE,
    TARGETS,
    TERMS,
    YEARS,
    audit_csv,
    json_bytes,
    manufacturing_csv,
    manufacturing_footnotes,
    verify_release,
    verify_series,
)
from promote_reviewed_innovation import verify_files

RUN = 52371190702
ARTIFACT = 18083150076
ARCHIVE_SHA = "699488e7cc6883c136f03ede91cc0741f499bdb90f666dc0341fc55e8887263c"
MANIFEST_SHA = "d1f16874900e7ffc1fe056be2da20b24be3b140b3cd0cba7b29f89ff3cff2dd9"
DATE = "2026-12-28"
RELEASE = "2026-01-28T00:00:00"
SLUG = "unsd-snaama-european-paradox-real-manufacturing-2026-12-28"
TITLE = "UNSD SNAAMA: European Paradox real manufacturing, 1995–2024"
DESCRIPTION = (
    "Manufacturing (ISIC D, item 12), constant 2020 US dollars, series 24, "
    "31 economies: 921 observed positive country-year values out of 930 requested. "
    "China (mainland) covers 2004–2024; nine earlier keys are absent, not null or zero. "
    "All other economies, including the fixed EU-27 members, cover 1995–2024. "
    "The 991 manufacturing footnotes document classification and valuation differences."
)
EXPECTED = {
    "release.json", "series.json", "data-request.json", "data-response.json",
    "manufacturing.csv", "footnotes-request.json", "footnotes-response.json",
    "manufacturing-footnotes.csv", "release-after.json",
}
DERIVED = {"manufacturing.csv", "manufacturing-footnotes.csv"}
NOTE_EXCLUSION = "Excludes recycling and publishing activities"
NOTE_TAX = "Includes Taxes less subsidies on production and imports."
NOTE_PRICES = "At producers' prices."


def check_coverage(audit: dict[str, Any]) -> None:
    """Require the reviewed positive observations and exact missing-key pattern."""
    coverage = audit["coverage"]
    if set(coverage) != set(TARGETS) or audit["source_records"] != 921:
        raise ValueError("Unexpected manufacturing geography or row count")
    for code, counts in coverage.items():
        first = 2004 if code == "CHN" else 1995
        observed = list(range(first, 2025))
        n = len(observed)
        expected = {
            "requested": 30, "records": n, "observed": n, "positive": n,
            "explicit_nulls": 0, "absent": 30 - n, "first_observed": first,
            "last_observed": 2024, "observed_years": observed,
        }
        if counts != expected:
            raise ValueError(f"Unexpected reviewed coverage: {code}")
    for key, first in (
        ("primary_common_years", 2004),
        ("complete_fixed_eu27_years", 1995),
        ("primary_and_eu27_common_years", 2004),
    ):
        if audit[key] != list(range(first, 2025)):
            raise ValueError(f"Unexpected comparison years: {key}")


def check_footnotes(notes: bytes, observations: bytes) -> None:
    """Check all reviewed note keys, including the change in China's notes."""
    data = list(csv.DictReader(io.StringIO(observations.decode("utf-8"))))
    actual_keys = {(r["M49 code"], int(r["Year"])) for r in data}
    expected: Counter[tuple[str, int, str]] = Counter()
    for code, year in actual_keys:
        if code != "156" or year >= 2015:
            expected[(code, year, NOTE_EXCLUSION)] += 1
        if code in {"156", "840"}:
            expected[(code, year, NOTE_TAX)] += 1
        if code == "392":
            expected[(code, year, NOTE_PRICES)] += 1
    observed: Counter[tuple[str, int, str]] = Counter(
        (r["M49 code"], int(r["Year"]), r["Footnote"])
        for r in csv.DictReader(io.StringIO(notes.decode("utf-8")))
    )
    if observed != expected or sum(observed.values()) != 991:
        raise ValueError("Manufacturing footnotes differ from reviewed scope")
    if any(row["Observation note"] for row in data):
        raise ValueError("Unexpected observation-level note in reviewed manufacturing")


def verify_candidate(candidate: Path) -> tuple[bytes, dict[str, Any], dict[str, bytes]]:
    """Replay the dataset and footnote projections, not just their checksums."""
    manifest_bytes, manifest, raw = verify_files(candidate, MANIFEST_SHA, EXPECTED)
    if (
        manifest.get("schema_version") != 2
        or manifest.get("scope") != "european-paradox-real-manufacturing"
        or manifest.get("status") != "candidate-not-canonical"
        or manifest.get("publisher") != "United Nations Statistics Division (SNAAMA)"
        or manifest.get("source") != SOURCE
        or manifest.get("source_updated") != RELEASE
        or manifest.get("reuse_policy") != TERMS
        or manifest.get("review_required") is not True
        or manifest.get("target_countries") != list(TARGETS)
        or (manifest.get("series_id"), manifest.get("item_id")) != (24, 12)
        or (manifest.get("start"), manifest.get("end")) != (1995, 2024)
        or manifest.get("indicator") != ITEM
        or manifest.get("unit") != "constant 2020 US dollars"
    ):
        raise ValueError("Unexpected UNSD candidate scope")
    if verify_release(raw["release.json"]) != RELEASE or (
        raw["release-after.json"] != raw["release.json"]
    ):
        raise ValueError("Unexpected release evidence")
    verify_series(raw["series.json"])
    if (
        raw["data-request.json"] != json_bytes({
            "paramCodes": COUNTRY_CODES, "years": sorted(YEARS),
        })
        or raw["footnotes-request.json"] != json_bytes([
            COUNTRY_CODES, [SERIES_ID], sorted(YEARS),
        ])
    ):
        raise ValueError("Reviewed request scope differs")
    data, api_rows = manufacturing_csv(raw["data-response.json"])
    notes, note_count = manufacturing_footnotes(raw["footnotes-response.json"])
    if (
        data != raw["manufacturing.csv"] or notes != raw["manufacturing-footnotes.csv"]
        or api_rows != 7431 or api_rows != manifest["api_response_rows"]
        or note_count != 991 or note_count != manifest["manufacturing_footnote_rows"]
    ):
        raise ValueError("Replayed projection differs from reviewed bytes or counts")
    audit = audit_csv(data)
    if audit != manifest["audit"]:
        raise ValueError("Replayed manufacturing audit differs")
    check_coverage(audit)
    check_footnotes(notes, data)
    return manifest_bytes, manifest, raw


def promote(root: Path, candidate: Path) -> None:
    """Create one immutable registry snapshot and its temporary adoption exemption."""
    target = root / "datasets" / SLUG
    policy_path = root / "reports" / "canonical-adoption-policy.json"
    attrs = root / ".gitattributes"
    policy = json.loads(policy_path.read_text(encoding="utf-8"))
    current = attrs.read_text(encoding="utf-8")
    if target.exists() or any(item["dataset_id"] == SLUG for item in policy["exemptions"]):
        raise FileExistsError(f"Refusing to overwrite snapshot or exemption: {SLUG}")
    manifest_bytes, manifest, raw = verify_candidate(candidate)
    (target / "raw").mkdir(parents=True, exist_ok=False)
    (target / "derived").mkdir()
    files: list[dict[str, Any]] = []
    lineage: list[dict[str, Any]] = []
    for entry in manifest["files"]:
        name = entry["path"]
        if name == "release-after.json":
            # The registry prohibits duplicate bytes. The exact after-response
            # is reconstructible from release.json; both hashes/times remain
            # in the untouched acquisition manifest.
            continue
        role = "derived" if name in DERIVED else "raw"
        relative = f"{role}/{name}"
        (target / relative).write_bytes(raw[name])
        item = {
            "path": relative, "role": role, "format": "csv" if role == "derived" else "json",
            "encoding": "utf-8", "compression": None, "sha256": entry["sha256"],
            "notes": f"Reviewed exact acquisition bytes; {entry['bytes']} bytes.",
        }
        if role == "derived":
            item["notes"] = (
                f"Byte-exact reviewed projection from {entry['derived_from']}; "
                "no imputation or unit conversion."
            )
            item["row_count"] = 921 if name == "manufacturing.csv" else 991
            item["column_count"] = 6 if name == "manufacturing.csv" else 5
            lineage.append({
                "output": relative, "inputs": [f"raw/{entry['derived_from']}"],
                "transformation": (
                    "Filter series 24 manufacturing item 12, retain exact decimal values "
                    "and source country labels, M49 codes and notes, project CSV."
                    if name == "manufacturing.csv" else
                    "Filter constant-price group 202 and manufacturing item 12; "
                    "retain source footnote text and country-year keys."
                ),
                "code": "scripts/acquire_unsd_real_manufacturing.py",
                "version": "2.0 (2026-12-28)",
            })
        elif "url" in entry:
            item["notes"] += f" Retrieved {entry['retrieved_utc']}; URL: {entry['url']}"
        elif "request_url" in entry:
            item["notes"] += f" Original POST request body for {entry['request_url']}."
        if name in DERIVED or name.endswith("-response.json"):
            item["source_updated"] = RELEASE
        files.append(item)
    (target / "raw" / "manifest.json").write_bytes(manifest_bytes)
    files.append({
        "path": "raw/manifest.json", "role": "raw", "format": "json",
        "encoding": "utf-8", "compression": None, "sha256": MANIFEST_SHA,
        "notes": "Original acquisition manifest; release-after.json is byte-identical to "
                 "raw/release.json and is represented by that file, not duplicated.",
    })
    metadata = {
        "schema_version": 1, "id": SLUG, "title": TITLE, "description": DESCRIPTION,
        "domain": ["economics", "innovation", "national-accounts", "manufacturing"],
        "source": {
            "publisher": "United Nations Statistics Division, National Accounts Main Aggregates",
            "url": SOURCE, "retrieved_at": DATE,
            "snapshot": f"SNAAMA API release {RELEASE}; acquisition run {RUN}, artifact "
                        f"{ARTIFACT}; manifest SHA-256 {MANIFEST_SHA}",
        },
        "license": {
            "name": "UNdata Terms and Conditions of Use (attribution required)",
            "url": TERMS, "redistribution": "allowed",
        },
        "citation": {
            "text": f"United Nations Statistics Division, National Accounts Main Aggregates "
                    f"Database (UNdata/SNAAMA). {TITLE}. Retrieved {DATE}; release {RELEASE}.",
            "url": SOURCE,
        },
        "files": sorted(files, key=lambda x: x["path"]), "lineage": lineage,
    }
    (target / "metadata.yaml").write_text(
        yaml.safe_dump(metadata, sort_keys=False, allow_unicode=True, width=100),
        encoding="utf-8",
    )
    readme = (
        f"# {TITLE}\n\n{DESCRIPTION}\n\n"
        "## Coverage\n\n"
        "| Geography | Observed | Absent | First–last |\n"
        "| --- | ---: | ---: | --- |\n"
        "| China (mainland) | 21 | 9 | 2004–2024 |\n"
        "| Each other economy (30) | 30 | 0 | 1995–2024 |\n"
        "| Total | 921 | 9 | 1995–2024 |\n\n"
        "Fixed EU-27 completeness spans 1995–2024; the joint comparison window with "
        "China, US and Portugal is 2004–2024. The EU-27 total is not an API-published "
        "EU aggregate; compute it only from complete national observations.\n\n"
        "## Provenance and reuse\n\n"
        f"[Acquisition run {RUN}](https://github.com/DiogoRibeiro7/data/actions/runs/{RUN}), "
        f"artifact {ARTIFACT}; archive SHA-256 `{ARCHIVE_SHA}`. "
        f"Release {RELEASE}. The [manifest](raw/manifest.json) records every original "
        "file, request, response and hash. The two release responses are identical; "
        "only [one copy](raw/release.json) is stored. The response includes all 7,431 "
        "activity rows returned by API series 24, not just manufacturing. "
        "The two derived CSVs are byte-identical to the reviewed candidate projections. "
        f"Follow the [UNdata reuse terms]({TERMS}) and cite the publisher.\n\n"
        "## Source notes and interpretation\n\n"
        "The 991 manufacturing footnotes consist of 910 notes about recycling/publishing "
        "exclusions, 51 about inclusion of taxes net of subsidies (China 2004–2024, "
        "US 1995–2024), and 30 about producer-price valuation (Japan 1995–2024). "
        "China's exclusion note is recorded only for 2015–2024; this is a change in "
        "documented notes, not proof of a structural break. See the "
        "[source footnotes](derived/manufacturing-footnotes.csv). No observation-level "
        "notes are populated in this response. The database includes UNSD estimates "
        "and uses exchange-rate conversions; national valuation and classification "
        "differences limit cross-country level comparisons. Compare within-source "
        "real indices on common observed endpoints and test sensitivity to 2015 start. "
        "Do not splice WDI constant-2015-dollar and UNSD constant-2020-dollar levels. "
        "Do not treat nine absent Chinese years as zero, infer values, or assume "
        "the two statistical sources are independent measurements.\n"
    )
    (target / "README.md").write_text(readme, encoding="utf-8")
    policy["exemptions"].append({
        "dataset_id": SLUG,
        "rationale": "Reviewed source registration precedes European Paradox Part 2 "
                     "curation and consumer acceptance. Remove when the consumer records "
                     "the merged registry revision, exact paths, hashes and implementation.",
    })
    policy_path.write_text(json.dumps(policy, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = current.rstrip("\n").splitlines()
    for role in ("raw", "derived"):
        line = f"datasets/{SLUG}/{role}/** -text"
        if line not in lines:
            lines.append(line)
    attrs.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    """Stage the reviewed snapshot in the selected checkout."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    promote(args.root, args.candidate)


if __name__ == "__main__":
    main()
