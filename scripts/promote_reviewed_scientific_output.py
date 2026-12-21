"""Register exact reviewed European Paradox scientific-output candidates offline.

Only public aggregate series are staged. Preserve original bytes and flags,
and retain release differences and source-specific interpretation limits.
No provider downloads or automatic writes to main.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import yaml

from acquire_innovation_convergence import (
    OECD_OUTPUT_COUNTRIES,
    WDI_OUTPUT_COUNTRIES,
    validate_triadic,
    validate_wdi,
    validate_wdi_metadata,
)
from promote_reviewed_innovation import verify_files

RUN = 50771006362
DATE = "2026-12-21"
RELEASE = "2026-12-16"
INDICATOR = "IP.JRN.ARTC.SC"
WDI_FILE = f"{INDICATOR}.json"
WDI_META = f"{INDICATOR}.metadata.json"
OECD_FILE = "msti_triadic_patent_families.csv"
SLUGS = {
    "wdi": "world-bank-wdi-european-paradox-publications-2026-12-21",
    "oecd": "oecd-msti-european-paradox-triadic-patents-2026-12-21",
}
MANIFESTS = {
    "wdi": "523b32a7c666bc4e472bdc8fd43ee3e3b90444d9ad4d722ac31def944d3e3127",
    "oecd": "ec22b3f0660ec47fc0c7024ef374df54bd23914c16bc2516707bff466040bc11",
}
ARTIFACTS = {
    "wdi": (17424309540, "6fee318fa6ec5ef39bf196b0f4b0f4ae4b2a90a70305559b8df9189e3bfa31ee"),
    "oecd": (17424598708, "1155abb0705f6815c6666a4fda78d716124cfde9172686dbd1baa30a19887bb1"),
}
PUBLICATION_DESCRIPTION = (
    "32 geographies including the EU aggregate; 960 records, 896 observed "
    "and 64 explicit nulls, no absent keys. All geographies have annual "
    "observations in 1996–2023. Fractional science and engineering publication counts."
)
PATENT_DESCRIPTION = (
    "30 geographies including EU27_2020; 870 observed of 900 requested "
    "cells, 30 absent, no explicit nulls. All requested geographies have "
    "observations in 1995–2023. Primary flags: 780 blank, 30 B, 60 E."
)


def check_coverage(
    coverage: dict[str, Any], countries: tuple[str, ...], start: int,
    end: int, *, explicit_nulls: bool,
) -> None:
    """Require the independently reviewed annual coverage for every geography."""
    observed = end - start + 1
    missing = 30 - observed
    expected = {
        "requested": 30, "records": 30 if explicit_nulls else observed,
        "observed": observed, "explicit_nulls": missing if explicit_nulls else 0,
        "absent": 0 if explicit_nulls else missing,
        "first_observed": start, "last_observed": end,
    }
    if set(coverage) != set(countries) or any(
        item != expected for item in coverage.values()
    ):
        raise ValueError("Coverage differs from reviewed annual grid")


def verify_candidate(
    directory: Path, provider: str
) -> tuple[bytes, dict[str, Any], dict[str, bytes]]:
    """Replay validation and compare against pinned evidence before registration."""
    is_wdi = provider == "wdi"
    countries = WDI_OUTPUT_COUNTRIES if is_wdi else OECD_OUTPUT_COUNTRIES
    expected = {WDI_FILE, WDI_META} if is_wdi else {OECD_FILE}
    manifest_bytes, manifest, raw = verify_files(directory, MANIFESTS[provider], expected)
    if (
        manifest.get("schema_version") != 1
        or manifest.get("scope") != "european-paradox-output"
        or manifest.get("status") != "candidate-not-canonical"
        or manifest.get("review_required") is not True
        or manifest.get("countries") != list(countries)
        or (manifest.get("start"), manifest.get("end")) != (1995, 2024)
    ):
        raise ValueError("Unexpected scientific-output candidate scope")
    records = {entry["path"]: entry for entry in manifest["files"]}
    if is_wdi:
        stamp, coverage = validate_wdi(
            raw[WDI_FILE], INDICATOR, countries=countries, required=("CHN", "USA", "PRT")
        )
        check_coverage(coverage, countries, 1996, 2023, explicit_nulls=True)
        if (
            stamp != RELEASE or records[WDI_FILE]["source_updated"] != RELEASE
            or coverage != records[WDI_FILE]["coverage"]
        ):
            raise ValueError("WDI release or coverage differs from reviewed evidence")
        source = validate_wdi_metadata(raw[WDI_META], INDICATOR)
        if any(records[WDI_META].get(key) != value for key, value in source.items()):
            raise ValueError("WDI source metadata differs from reviewed evidence")
        if "National Science Foundation" not in source["source_organization"]:
            raise ValueError("Unexpected publication source")
    else:
        checked = validate_triadic(raw[OECD_FILE])
        check_coverage(checked["coverage"], countries, 1995, 2023, explicit_nulls=False)
        if any(records[OECD_FILE].get(key) != value for key, value in checked.items()):
            raise ValueError("OECD validation report differs from reviewed evidence")
        if checked["observation_status_counts"] != {"(blank)": 780, "B": 30, "E": 60}:
            raise ValueError("OECD flags differ from reviewed evidence")
    return manifest_bytes, manifest, raw


def stage(
    root: Path, provider: str, verified: tuple[bytes, dict[str, Any], dict[str, bytes]]
) -> None:
    """Stage an immutable dataset, preserving all original response bytes."""
    manifest_bytes, manifest, raw = verified
    is_wdi = provider == "wdi"
    slug = SLUGS[provider]
    target = root / "datasets" / slug
    raw_dir = target / "raw"
    raw_dir.mkdir(parents=True, exist_ok=False)
    files: list[dict[str, Any]] = []
    for entry in manifest["files"]:
        name = entry["path"]
        (raw_dir / name).write_bytes(raw[name])
        item = {
            "path": f"raw/{name}", "role": "raw",
            "format": "json" if is_wdi else "csv", "encoding": "utf-8",
            "compression": None, "sha256": entry["sha256"],
            "notes": f"Exact source bytes; {entry['bytes']} bytes; retrieved "
                     f"{entry['retrieved_utc']}; URL: {entry['url']}",
        }
        if name == WDI_FILE:
            item["source_updated"] = RELEASE
        files.append(item)
    (raw_dir / "manifest.json").write_bytes(manifest_bytes)
    files.append({
        "path": "raw/manifest.json", "role": "raw", "format": "json",
        "encoding": "utf-8", "compression": None, "sha256": MANIFESTS[provider],
        "notes": "Original acquisition manifest; candidate status is historical provenance.",
    })
    if is_wdi:
        title = "World Bank WDI: scientific and technical journal articles, 1995–2024"
        description = PUBLICATION_DESCRIPTION
        publisher = "World Bank (National Science Foundation, Science and Engineering Indicators)"
        catalog = "https://data.worldbank.org/indicator/IP.JRN.ARTC.SC"
        terms = "https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets"
        license_name = "CC BY 4.0 (WDI indicator-specific terms; NSF attribution required)"
        vintage = f"WDI source 2, observation lastupdated {RELEASE}"
        limitation = (
            "The indicator page explicitly lists CC BY 4.0. Attribute the World Bank "
            "and NSF/NCSES; the aggregate counts originate from selected Scopus-indexed "
            "journals and conference proceedings, not an unrestricted article database. "
            "Fractional institutional-address attribution measures publication quantity, "
            "not research quality or citation impact. The provider aggregate uses a "
            "gap-filled total; compare it with the fixed-member sum before interpreting "
            "differences. Earlier years, particularly before 2003, have edition and "
            "coverage limitations. See the [provider methodology]"
            "(https://databank.worldbank.org/metadataglossary/environment-social-and-governance-(esg)-data/series/IP.JRN.ARTC.SC). "
            "The release differs from the November 11 WDI R&D vintage. Retain separate "
            "release identifiers and review denominator compatibility."
        )
    else:
        title = "OECD MSTI: triadic patent families by inventor residence, 1995–2024"
        description = PATENT_DESCRIPTION
        publisher = "OECD, Main Science and Technology Indicators"
        catalog = "https://www.oecd.org/en/data/indicators/triadic-patent-families.html"
        terms = "https://www.oecd.org/en/about/terms-conditions.html"
        license_name = "OECD terms section 3 (Data), reuse with attribution subject to additional restrictions"
        vintage = "SDMX dataflow DSD_MSTI@DF_MSTI version 1.3; observation vintage not established by HTTP headers"
        limitation = (
            "Only the published OECD aggregate indicator is registered, not underlying "
            "patent documents or PATSTAT microdata. The OECD MSTI description identifies "
            "OECD patent databases as the source; section 3 permits distribution of "
            "published data subject to source-specific exceptions. No separate restriction "
            "was identified on the published indicator or MSTI descriptions. Attribute OECD, "
            "retain original flags and revisit rights if additional source restrictions emerge. "
            "Triadic families select inventions protected in EPO, JPO and USPTO, using "
            "inventor residence and first filing date. They do not measure all inventions, "
            "commercial success or PCT filings. Preserve fractional counts; see the "
            "[OECD counting methodology](https://doi.org/10.1787/443844125004). "
            "Recent estimates and time-series breaks remain visible; do not infer a 2024 collapse "
            "from absent observations. Cyprus and Malta are not separately requested; "
            "use the published EU27_2020 aggregate without adding member totals to it."
        )
    artifact_id, archive_sha = ARTIFACTS[provider]
    metadata = {
        "schema_version": 1, "id": slug, "title": title, "description": description,
        "domain": ["economics", "innovation", "research-and-development"],
        "source": {
            "publisher": publisher, "url": catalog, "retrieved_at": DATE,
            "snapshot": f"{vintage}; acquisition run {RUN}, artifact {artifact_id}; "
                        f"manifest SHA-256 {MANIFESTS[provider]}",
        },
        "license": {"name": license_name, "url": terms, "redistribution": "allowed"},
        "citation": {"text": f"{publisher}. {title}. Retrieved {DATE}.", "url": catalog},
        "files": sorted(files, key=lambda x: x["path"]), "lineage": [],
    }
    (target / "metadata.yaml").write_text(
        yaml.safe_dump(metadata, sort_keys=False, allow_unicode=True, width=100),
        encoding="utf-8",
    )
    (target / "README.md").write_text(
        f"# {title}\n\n{description}\n\n"
        f"## Provenance\n\n[Acquisition run {RUN}]"
        f"(https://github.com/DiogoRibeiro7/data/actions/runs/{RUN}), "
        f"artifact {artifact_id}; recorded archive SHA-256 `{archive_sha}`. "
        f"Exact manifest and source hashes are verified before registration. {vintage}. "
        "See [original manifest](raw/manifest.json).\n\n"
        f"## Reuse and interpretation\n\n[Source]({catalog}); [reuse terms]({terms}). "
        f"{limitation} No interpolation, zero filling or causal interpretation.\n",
        encoding="utf-8",
    )


def promote(root: Path, wdi: Path, oecd: Path) -> None:
    """Verify both candidates before staging either; never replace a dataset."""
    policy_path = root / "reports" / "canonical-adoption-policy.json"
    policy = json.loads(policy_path.read_text(encoding="utf-8"))
    for slug in SLUGS.values():
        if (root / "datasets" / slug).exists() or any(
            x["dataset_id"] == slug for x in policy["exemptions"]
        ):
            raise FileExistsError(f"Refusing to overwrite snapshot or exemption: {slug}")
    verified = {
        "wdi": verify_candidate(wdi, "wdi"),
        "oecd": verify_candidate(oecd, "oecd"),
    }
    for provider, payload in verified.items():
        stage(root, provider, payload)
    for slug in SLUGS.values():
        policy["exemptions"].append({
            "dataset_id": slug,
            "rationale": "Reviewed source registration precedes European Paradox Part 2 "
                         "curation and consumer acceptance. Remove when the consumer records "
                         "the merged registry revision, exact paths, hashes and implementation.",
        })
    policy_path.write_text(json.dumps(policy, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    attrs = root / ".gitattributes"
    current = attrs.read_text(encoding="utf-8")
    for slug in SLUGS.values():
        line = f"datasets/{slug}/raw/** -text"
        if line not in current.splitlines():
            current = current.rstrip("\n") + "\n" + line + "\n"
    attrs.write_text(current, encoding="utf-8")


def main() -> None:
    """Stage the two reviewed output snapshots in the selected checkout."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--wdi", type=Path, required=True)
    parser.add_argument("--oecd", type=Path, required=True)
    args = parser.parse_args()
    promote(args.root, args.wdi, args.oecd)


if __name__ == "__main__":
    main()
