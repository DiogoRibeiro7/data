"""Register the exact reviewed European Paradox market-outcome candidate offline.

Retain the acquired World Bank observation and metadata responses verbatim,
including missing values and provider revisions. Do not fetch a fresh vintage
or replace an existing canonical snapshot.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import yaml

from acquire_innovation_convergence import (
    WDI_MARKET,
    WDI_MARKET_COUNTRIES,
    WDI_SIGNED,
    validate_wdi,
    validate_wdi_metadata,
)
from promote_reviewed_innovation import verify_files

RUN = 51395848217
ARTIFACT = 17689536446
ARCHIVE_SHA = "108f1fd18765f94623e61c1061ef7e72cfccb214f6a25f1cac6c42b03c3ebb5d"
MANIFEST_SHA = "eb8928251e807c3a7bd658e67b0e75c15ad950b841379c236ff3becc4dbac752"
DATE = "2026-12-23"
RELEASE = "2026-12-16"
SLUG = "world-bank-wdi-european-paradox-market-outcomes-2026-12-23"
OBSERVED = {
    "NV.IND.MANF.KD": 922,
    "NV.IND.MANF.CD": 947,
    "BX.GSR.ROYL.CD": 894,
    "BM.GSR.ROYL.CD": 906,
    "TX.VAL.TECH.MF.ZS": 594,
}
TITLE = "World Bank WDI: European Paradox manufacturing and market outcomes, 1995–2024"
DESCRIPTION = (
    "Five indicators across 33 geographies, including published EU and world "
    "aggregates; 4,950 records, 4,263 observed and 687 explicit nulls, no absent keys. "
    "Manufacturing value added (constant 2015 and current US dollars), charges for "
    "the use of intellectual property (receipts and payments), and high-technology "
    "exports as a share of manufactured exports. China's real manufacturing series "
    "has only the 2015 observation; Bulgaria's two manufacturing series are all null. "
    "High-tech export coverage is 2007–2024. All observation files share WDI "
    "lastupdated 2026-12-16."
)
CATALOG = "https://databank.worldbank.org/source/world-development-indicators"
TERMS = "https://www.worldbank.org/ext/en/legal/terms-conditions/datasets"


def check_coverage(indicator: str, counts: dict[str, Any]) -> None:
    """Enforce the independently reviewed grid and important coverage limitations."""
    if set(counts) != set(WDI_MARKET_COUNTRIES):
        raise ValueError(f"Unexpected geography grid: {indicator}")
    if any(
        c["requested"] != 30 or c["records"] != 30 or c["absent"] != 0
        or c["observed"] + c["explicit_nulls"] != 30
        for c in counts.values()
    ):
        raise ValueError(f"Unexpected annual grid: {indicator}")
    if sum(c["observed"] for c in counts.values()) != OBSERVED[indicator]:
        raise ValueError(f"Unexpected observed count: {indicator}")
    if indicator == "NV.IND.MANF.KD" and (
        counts["CHN"]["observed"] != 1
        or counts["CHN"]["first_observed"] != 2015
        or counts["CHN"]["last_observed"] != 2015
    ):
        raise ValueError("China real manufacturing coverage differs from review")
    if indicator in {"NV.IND.MANF.KD", "NV.IND.MANF.CD"}:
        if counts["BGR"]["observed"] != 0:
            raise ValueError("Bulgaria manufacturing coverage differs from review")
    if indicator == "NV.IND.MANF.CD" and (
        counts["WLD"]["observed"] != 28
        or counts["WLD"]["first_observed"] != 1997
        or counts["WLD"]["last_observed"] != 2024
        or counts["CHN"]["observed"] != 21
        or counts["CHN"]["first_observed"] != 2004
        or counts["CHN"]["last_observed"] != 2024
    ):
        raise ValueError("Nominal manufacturing coverage differs from review")
    if indicator == "TX.VAL.TECH.MF.ZS" and any(
        c["observed"] != 18 or c["first_observed"] != 2007
        or c["last_observed"] != 2024 for c in counts.values()
    ):
        raise ValueError("High-tech export coverage differs from review")


def verify_candidate(candidate: Path) -> tuple[bytes, dict[str, Any], dict[str, bytes]]:
    """Replay validation and compare against pinned acquisition evidence."""
    expected = {
        f"{code}{suffix}" for code in WDI_MARKET for suffix in (".json", ".metadata.json")
    }
    manifest_bytes, manifest, raw = verify_files(candidate, MANIFEST_SHA, expected)
    if (
        manifest.get("schema_version") != 1
        or manifest.get("scope") != "european-paradox-market"
        or manifest.get("status") != "candidate-not-canonical"
        or manifest.get("publisher") != "World Bank"
        or manifest.get("review_required") is not True
        or manifest.get("vintage_review_required") is not True
        or manifest.get("countries") != list(WDI_MARKET_COUNTRIES)
        or (manifest.get("start"), manifest.get("end")) != (1995, 2024)
    ):
        raise ValueError("Unexpected market-outcome candidate scope")
    records = {entry["path"]: entry for entry in manifest["files"]}
    for code in WDI_MARKET:
        filename, metafile = f"{code}.json", f"{code}.metadata.json"
        required = ("CHN", "USA", "PRT", "WLD") if code == "NV.IND.MANF.CD" else (
            "CHN", "USA", "PRT"
        )
        stamp, counts = validate_wdi(
            raw[filename], code, countries=WDI_MARKET_COUNTRIES, required=required,
        )
        check_coverage(code, counts)
        if (
            stamp != RELEASE or records[filename]["source_updated"] != RELEASE
            or counts != records[filename]["coverage"]
        ):
            raise ValueError(f"Source release or coverage differs: {code}")
        source = validate_wdi_metadata(raw[metafile], code)
        if any(records[metafile].get(key) != value for key, value in source.items()):
            raise ValueError(f"Source metadata differs: {code}")
        if code in WDI_SIGNED:
            negative = sum(
                row["value"] is not None and row["value"] < 0
                for row in json.loads(raw[filename])[1]
            )
            if negative != records[filename]["negative_observations"] or negative != 0:
                raise ValueError(f"Signed correction audit differs: {code}")
    return manifest_bytes, manifest, raw


def promote(root: Path, candidate: Path) -> None:
    """Register reviewed bytes and provenance without replacing existing snapshots."""
    target = root / "datasets" / SLUG
    policy_path = root / "reports" / "canonical-adoption-policy.json"
    policy = json.loads(policy_path.read_text(encoding="utf-8"))
    if target.exists() or any(
        item["dataset_id"] == SLUG for item in policy["exemptions"]
    ):
        raise FileExistsError(f"Refusing to overwrite snapshot or exemption: {SLUG}")
    manifest_bytes, manifest, raw = verify_candidate(candidate)
    raw_dir = target / "raw"
    raw_dir.mkdir(parents=True, exist_ok=False)
    files: list[dict[str, Any]] = []
    for entry in manifest["files"]:
        name = entry["path"]
        (raw_dir / name).write_bytes(raw[name])
        item = {
            "path": f"raw/{name}", "role": "raw", "format": "json",
            "encoding": "utf-8", "compression": None, "sha256": entry["sha256"],
            "notes": f"Exact source bytes; {entry['bytes']} bytes; retrieved "
                     f"{entry['retrieved_utc']}; URL: {entry['url']}",
        }
        if not name.endswith(".metadata.json"):
            item["source_updated"] = RELEASE
        files.append(item)
    (raw_dir / "manifest.json").write_bytes(manifest_bytes)
    files.append({
        "path": "raw/manifest.json", "role": "raw", "format": "json",
        "encoding": "utf-8", "compression": None, "sha256": MANIFEST_SHA,
        "notes": "Original acquisition manifest; candidate status is historical provenance.",
    })
    metadata = {
        "schema_version": 1, "id": SLUG, "title": TITLE, "description": DESCRIPTION,
        "domain": ["economics", "innovation", "national-accounts", "international-trade"],
        "source": {
            "publisher": "World Bank (national statistical offices, central banks, IMF, UN Statistics Division)",
            "url": CATALOG, "retrieved_at": DATE,
            "snapshot": f"WDI source 2, observation lastupdated {RELEASE}; acquisition run "
                        f"{RUN}, artifact {ARTIFACT}; manifest SHA-256 {MANIFEST_SHA}",
        },
        "license": {
            "name": "CC BY 4.0 (WDI indicator-specific terms; original-provider attribution required)",
            "url": TERMS, "redistribution": "allowed",
        },
        "citation": {
            "text": f"World Bank, World Development Indicators. {TITLE}. Retrieved {DATE}; "
                    "retain national statistical office, central bank, IMF and UN Comtrade attribution.",
            "url": CATALOG,
        },
        "files": sorted(files, key=lambda x: x["path"]), "lineage": [],
    }
    (target / "metadata.yaml").write_text(
        yaml.safe_dump(metadata, sort_keys=False, allow_unicode=True, width=100),
        encoding="utf-8",
    )
    table = "\n".join(
        f"| [{code}](https://data.worldbank.org/indicator/{code}) | {WDI_MARKET[code]} | "
        f"{count:,} | {990-count:,} |" for code, count in OBSERVED.items()
    )
    readme = (
        f"# {TITLE}\n\n{DESCRIPTION}\n\n"
        "## Coverage\n\n| Indicator | Concept | Observed | Explicit nulls |\n"
        "| --- | --- | ---: | ---: |\n" + table + "\n\n"
        "## Provenance and reuse\n\n"
        f"[Acquisition run {RUN}](https://github.com/DiogoRibeiro7/data/actions/runs/{RUN}), "
        f"artifact {ARTIFACT}; recorded archive SHA-256 `{ARCHIVE_SHA}`. "
        f"Manifest and original response bytes are verified against reviewed hashes; "
        f"WDI release {RELEASE}. See [original manifest](raw/manifest.json). "
        "All five WDI indicator pages list CC BY 4.0. "
        f"Follow the [World Bank dataset terms]({TERMS}) and retain original-provider "
        "attribution, including IMF Balance of Payments Statistics and UN Comtrade/WITS. "
        "Only these WDI-published aggregate responses are registered, not the underlying "
        "third-party databases.\n\n"
        "## Interpretation limits\n\n"
        "Constant-dollar manufacturing measures real growth, not PPP levels. "
        "China has only one real manufacturing observation (2015); do not interpolate or "
        "calculate its real growth from this series. Bulgaria is missing in both manufacturing "
        "series. China's nominal manufacturing coverage is 2004–2024 and the published world "
        "denominator covers 1997–2024. Calculate shares only in common observed years; "
        "keep the provider EU aggregate separate from national totals. "
        "IP charges are cross-border licensing proxies, not total innovation sales, and "
        "can reflect multinational tax and ownership structures. High-tech exports are "
        "gross trade shares, not domestic value added or technological ownership. "
        "Do not average national shares or interpret intra-EU flows as external trade. "
        "No direct harmonised innovation-sales or adoption measure is established. "
        "The December 16 WDI release differs from earlier November 11 GDP and population "
        "snapshots; review compatibility before normalization. No interpolation or zero filling.\n"
    )
    (target / "README.md").write_text(readme, encoding="utf-8")
    policy["exemptions"].append({
        "dataset_id": SLUG,
        "rationale": "Reviewed source registration precedes European Paradox Part 2 "
                     "curation and consumer acceptance. Remove when the consumer records "
                     "the merged registry revision, exact paths, hashes and implementation.",
    })
    policy_path.write_text(json.dumps(policy, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    attrs = root / ".gitattributes"
    current = attrs.read_text(encoding="utf-8")
    line = f"datasets/{SLUG}/raw/** -text"
    if line not in current.splitlines():
        attrs.write_text(current.rstrip("\n") + "\n" + line + "\n", encoding="utf-8")


def main() -> None:
    """Stage the reviewed snapshot in the selected checkout."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    promote(args.root, args.candidate)


if __name__ == "__main__":
    main()
