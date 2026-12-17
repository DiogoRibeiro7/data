"""Stage the exact reviewed European Paradox innovation candidates offline.

No source requests, automatic publication to main, or replacement of existing
snapshots. The manifest hashes are pinned from the successful acquisition logs;
the workflow downloads only the two retained artifacts.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import yaml

from acquire_innovation_convergence import (
    OECD_SUPPLEMENT,
    WDI,
    WDI_SUPPLEMENT,
    validate_oecd,
    validate_wdi,
    validate_wdi_metadata,
)

RUN = 49343417713
DATE = "2026-12-14"
RELEASE = "2026-11-11"
WDI_SLUG = "world-bank-wdi-european-paradox-innovation-2026-12-14"
OECD_SLUG = "oecd-msti-european-paradox-innovation-2026-12-14"
WDI_ORIGINAL = "world-bank-wdi-innovation-convergence-2026-12-07"
OECD_ORIGINAL = "oecd-msti-innovation-convergence-2026-12-07"
MANIFESTS = {
    "wdi": "dffcca6da7264d7528ae9ce8e76aed5c68b9d2efb1f0dab843a85f5f1b8f9501",
    "oecd": "fd9a2b96a4193c86fc8d8a7b48945dc38311ed280395e3d8d06bd13e2f1e4591",
}
ARTIFACTS = {
    "wdi": (16784468943, "aeb040c578c0d87baac866703f972eb55e6d3877ffbbf8c49d186f1237d2f98f"),
    "oecd": (16787120102, "c215ed981a9f6bbe549769ffd1ed39530c4b08c53c0fcc8aade190b2d3552811"),
}
WDI_OBSERVED = {
    "GB.XPD.RSDV.GD.ZS": 673,
    "SP.POP.SCIE.RD.P6": 648,
    "IP.PAT.RESD": 668,
    "IP.PAT.NRES": 667,
}
OECD_FILE = "msti_gerd_berd_pct_gdp.csv"


def sha256(raw: bytes) -> str:
    """Return the digest of the original bytes."""
    return hashlib.sha256(raw).hexdigest()


def read_regular(path: Path) -> bytes:
    """Refuse missing and symlinked source entries."""
    if not path.is_file() or path.is_symlink():
        raise ValueError(f"Missing or nonregular file: {path}")
    return path.read_bytes()


def verify_files(
    candidate: Path, manifest_sha: str, expected: set[str]
) -> tuple[bytes, dict[str, Any], dict[str, bytes]]:
    """Check the independently pinned manifest, exact inventory and every file."""
    manifest_bytes = read_regular(candidate / "manifest.json")
    if sha256(manifest_bytes) != manifest_sha:
        raise ValueError("Candidate manifest differs from the reviewed acquisition")
    manifest = json.loads(manifest_bytes)
    entries = manifest["files"]
    names = [entry["path"] for entry in entries]
    if len(names) != len(expected) or set(names) != expected:
        raise ValueError("Unexpected or duplicate manifest files")
    if {p.name for p in candidate.iterdir()} != expected | {"manifest.json"}:
        raise ValueError("Unexpected candidate directory entries")
    raw_files: dict[str, bytes] = {}
    for entry in entries:
        name = entry["path"]
        raw = read_regular(candidate / name)
        if (len(raw), sha256(raw)) != (entry["bytes"], entry["sha256"]):
            raise ValueError(f"Reviewed bytes differ: {name}")
        raw_files[name] = raw
    return manifest_bytes, manifest, raw_files


def verify_candidate(
    candidate: Path, provider: str, root: Path
) -> tuple[bytes, dict[str, Any], dict[str, bytes]]:
    """Replay the coverage checks and verify the original metadata references."""
    is_wdi = provider == "wdi"
    expected = (
        {f"{code}{suffix}" for code in WDI for suffix in (".json", ".metadata.json")}
        if is_wdi else {OECD_FILE}
    )
    manifest_bytes, manifest, raw = verify_files(candidate, MANIFESTS[provider], expected)
    countries = WDI_SUPPLEMENT if is_wdi else OECD_SUPPLEMENT
    if (
        manifest.get("schema_version") != 1
        or manifest.get("scope") != "european-paradox"
        or manifest.get("status") != "candidate-not-canonical"
        or manifest.get("review_required") is not True
        or manifest.get("countries") != list(countries)
        or (manifest.get("start"), manifest.get("end")) != (1995, 2024)
        or manifest.get("complements") != (WDI_ORIGINAL if is_wdi else OECD_ORIGINAL)
    ):
        raise ValueError("Unexpected candidate scope")
    records = {entry["path"]: entry for entry in manifest["files"]}
    if is_wdi:
        if manifest.get("matches_previous_wdi_release") is not True:
            raise ValueError("WDI release is not compatible with original snapshot")
        for code in WDI:
            name = f"{code}.json"
            meta = f"{code}.metadata.json"
            stamp, counts = validate_wdi(
                raw[name], code, countries=countries, required=("CHN",)
            )
            if (
                stamp != RELEASE or records[name]["source_updated"] != RELEASE
                or counts != records[name]["coverage"]
                or sum(c["records"] for c in counts.values()) != 750
                or sum(c["observed"] for c in counts.values()) != WDI_OBSERVED[code]
            ):
                raise ValueError(f"Reviewed WDI coverage or vintage differs: {code}")
            validate_wdi_metadata(raw[meta], code)
            previous = root / "datasets" / WDI_ORIGINAL / "raw" / meta
            if read_regular(previous) != raw[meta]:
                raise ValueError(f"Previously registered WDI metadata differs: {meta}")
    else:
        checked = validate_oecd(
            raw[OECD_FILE], countries=countries, required_countries=("CHN", "EU27_2020")
        )
        # JSON normalisation only compares report structures, never source bytes.
        checked = json.loads(json.dumps(checked))
        if any(checked[key] != records[OECD_FILE][key] for key in checked):
            raise ValueError("OECD validation report differs from the reviewed manifest")
        totals = {
            measure: sum(c["observed"] for c in coverage.values())
            for measure, coverage in checked["coverage"].items()
        }
        if totals != {"B": 659, "G": 663}:
            raise ValueError("Unexpected OECD observation counts")
    return manifest_bytes, manifest, raw


def stage(
    root: Path, provider: str, verified: tuple[bytes, dict[str, Any], dict[str, bytes]]
) -> None:
    """Stage a canonical supplement, omitting byte-identical WDI metadata copies."""
    manifest_bytes, manifest, raw = verified
    is_wdi = provider == "wdi"
    slug = WDI_SLUG if is_wdi else OECD_SLUG
    original = WDI_ORIGINAL if is_wdi else OECD_ORIGINAL
    target = root / "datasets" / slug
    raw_dir = target / "raw"
    raw_dir.mkdir(parents=True, exist_ok=False)
    files: list[dict[str, Any]] = []
    references: list[str] = []
    for entry in manifest["files"]:
        name = entry["path"]
        if is_wdi and name.endswith(".metadata.json"):
            references.append(
                f"- [{name}](../{original}/raw/{name}) — SHA-256 `{entry['sha256']}`."
            )
            continue
        (raw_dir / name).write_bytes(raw[name])
        item = {
            "path": f"raw/{name}", "role": "raw",
            "format": "json" if is_wdi else "csv", "encoding": "utf-8",
            "compression": None, "sha256": entry["sha256"],
            "notes": f"Exact source bytes; {entry['bytes']} bytes; retrieved "
                     f"{entry['retrieved_utc']}; URL: {entry['url']}",
        }
        if is_wdi:
            item["source_updated"] = RELEASE
        files.append(item)
    (raw_dir / "manifest.json").write_bytes(manifest_bytes)
    files.append({
        "path": "raw/manifest.json", "role": "raw", "format": "json",
        "encoding": "utf-8", "compression": None, "sha256": MANIFESTS[provider],
        "notes": "Original acquisition manifest; candidate status is historical provenance.",
    })
    if is_wdi:
        title = "World Bank WDI: European Paradox innovation supplement, 1995–2024"
        description = (
            "25 additional geographies including China, UK and EUU; 3,000 records, "
            "2,656 observed, 344 explicit nulls, no absent keys. R&D expenditure, "
            "researchers, resident and nonresident patent applications. EUU patent "
            "observations are all null. Four identical indicator metadata files "
            "are referenced from the original snapshot, not duplicated."
        )
        publisher = "World Bank (UNESCO Institute for Statistics; WIPO)"
        catalog = "https://databank.worldbank.org/source/world-development-indicators"
        terms = "https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets"
        license_name = "CC BY 4.0 (WDI indicator-specific terms; original provider attribution required)"
        vintage = f"WDI source 2, observation lastupdated {RELEASE}; matches original snapshot"
        limitation = (
            "R&D expenditure and researcher data originate with UNESCO UIS; patent "
            "data originate with WIPO. WIPO assumes no responsibility for transformations. "
            "Resident/nonresident patent applications are office-based indicators, not "
            "unique international inventions or international patent families. EUU has "
            "no patent observations; do not construct a unique EU invention count by "
            "summing national patent office filings."
        )
    else:
        title = "OECD MSTI: European Paradox R&D expenditure supplement, 1995–2024"
        description = (
            "23 additional geographies including China, UK and EU27_2020; 1,322 "
            "observed of 1,380 requested cells, 58 absent, no explicit nulls. "
            "GERD and BERD as percentages of GDP; China and EU27_2020 have complete "
            "30-year series for both measures. Cyprus and Malta are not separately requested."
        )
        publisher = "OECD, joint OECD/Eurostat R&D statistics collection"
        catalog = "https://www.oecd.org/en/data/datasets/main-science-and-technology-indicators.html"
        terms = "https://www.oecd.org/en/about/terms-conditions.html"
        license_name = "OECD terms section 3 (Data), reuse with attribution subject to source-specific restrictions"
        vintage = "SDMX dataflow DSD_MSTI@DF_MSTI version 1.3; vintage comparability requires review"
        limitation = (
            "GERD and BERD are expenditure performed domestically and by business, "
            "respectively, not sources of financing or commercialisation outcomes. "
            "Primary flags: 1,006 blank, 67 B, 42 D, 164 E and 43 P; additional flags "
            "are retained in the original CSV. HTTP Last-Modified is not a statistical "
            "release stamp. Same SDMX structure does not prove identical observation vintage."
        )
    artifact_id, archive_sha = ARTIFACTS[provider]
    metadata = {
        "schema_version": 1, "id": slug, "title": title, "description": description,
        "domain": ["economics", "innovation", "research-and-development", "economic-growth"],
        "source": {
            "publisher": publisher, "url": catalog, "retrieved_at": DATE,
            "snapshot": f"{vintage}; acquisition run {RUN}, artifact {artifact_id}; "
                        f"manifest SHA-256 {MANIFESTS[provider]}",
        },
        "license": {"name": license_name, "url": terms, "redistribution": "allowed"},
        "citation": {
            "text": f"{publisher}. {title}. Retrieved {DATE}; retain original-provider attribution.",
            "url": catalog,
        },
        "files": sorted(files, key=lambda x: x["path"]), "lineage": [],
    }
    (target / "metadata.yaml").write_text(
        yaml.safe_dump(metadata, sort_keys=False, allow_unicode=True, width=100),
        encoding="utf-8",
    )
    reference_text = (
        "\n## Reused indicator metadata\n\n" + "\n".join(sorted(references)) + "\n"
        if references else ""
    )
    (target / "README.md").write_text(
        f"# {title}\n\n{description}\n\n"
        f"## Provenance\n\nComplements the [original snapshot](../{original}/README.md); "
        f"the requested geography sets are disjoint. [Acquisition run {RUN}]"
        f"(https://github.com/DiogoRibeiro7/data/actions/runs/{RUN}), "
        f"artifact {artifact_id}, recorded archive SHA-256 `{archive_sha}`. "
        f"Manifest and original source bytes are checked against independently reviewed hashes. "
        f"{vintage}. See [manifest](raw/manifest.json).\n"
        f"{reference_text}\n## Reuse and interpretation\n\n"
        f"[Source]({catalog}); [reuse terms]({terms}). {limitation} "
        "No interpolation, zero filling, causal attribution or unverified vintage splicing.\n",
        encoding="utf-8",
    )


def promote(root: Path, wdi: Path, oecd: Path) -> None:
    """Verify both candidates and existing references before staging either."""
    policy_path = root / "reports" / "canonical-adoption-policy.json"
    policy = json.loads(policy_path.read_text(encoding="utf-8"))
    slugs = (WDI_SLUG, OECD_SLUG)
    for slug in slugs:
        if (root / "datasets" / slug).exists() or any(
            x["dataset_id"] == slug for x in policy["exemptions"]
        ):
            raise FileExistsError(f"Refusing to overwrite snapshot or exemption: {slug}")
    verified = {
        "wdi": verify_candidate(wdi, "wdi", root),
        "oecd": verify_candidate(oecd, "oecd", root),
    }
    for provider, payload in verified.items():
        stage(root, provider, payload)
    for slug in slugs:
        policy["exemptions"].append({
            "dataset_id": slug,
            "rationale": "Reviewed source registration precedes European Paradox Part 2 "
                         "curation and consumer acceptance. Remove when the consumer records "
                         "the merged registry revision, exact paths, hashes and implementation.",
        })
    policy_path.write_text(json.dumps(policy, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    attrs = root / ".gitattributes"
    current = attrs.read_text(encoding="utf-8")
    for slug in slugs:
        line = f"datasets/{slug}/raw/** -text"
        if line not in current.splitlines():
            current = current.rstrip("\n") + "\n" + line + "\n"
    attrs.write_text(current, encoding="utf-8")


def main() -> None:
    """Stage both reviewed artifacts in the selected checkout."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--wdi", type=Path, required=True)
    parser.add_argument("--oecd", type=Path, required=True)
    args = parser.parse_args()
    promote(args.root, args.wdi, args.oecd)


if __name__ == "__main__":
    main()
