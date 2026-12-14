"""Register reviewed US migration inputs from exact existing Actions artifacts.

No upstream fetches, cloud writes, or generated catalogue commits. The artifact
manifests are pinned to independent checks performed on 2026-12-10. FRED and
ITEP source bytes are excluded pending redistribution review.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Final

import yaml


@dataclass(frozen=True)
class Artifact:
    """Immutable acquisition identity."""

    directory: str
    run: int
    artifact: int
    manifest_sha256: str
    count: int


ARTIFACTS: Final = (
    Artifact("initial", 48351279397, 16306723841,
             "cba62e7f753668cbb603f84c5a1789c0f814a2b12ccee8eb6de6a8e1ecf26c74", 3),
    Artifact("history", 48374408904, 16318971536,
             "f0d7542db9468273f002200e1fafd14e69aebfd2cc8060a24fc0e13bca2336c9", 26),
    Artifact("controls", 48417442847, 16340432256,
             "800f176dcee8e57b4c0100e91524c89ae6d37be924d554322afac5642db9a19f", 13),
    Artifact("tax", 48423473781, 16343012841,
             "a82cd71281a2e3bc161703abbae4924099fd116daa9564fdc34df2e58648d1b1", 5),
)
PUBLIC_DOMAIN: Final = "U.S. federal government work (public domain)"
US_CODE: Final = "https://www.law.cornell.edu/uscode/text/17/105"
CENSUS_CITE: Final = "https://www.census.gov/about/policies/citation.html"


@dataclass(frozen=True)
class Dataset:
    """One reusable publisher/vintage dataset, with explicit file selection."""

    slug: str
    title: str
    publisher: str
    url: str
    terms: str
    description: str
    files: tuple[tuple[str, str], ...]
    tags: tuple[str, ...]
    licence: str = PUBLIC_DOMAIN


IRS_PAIRS: Final = tuple(f"{year % 100:02d}{(year + 1) % 100:02d}"
                         for year in range(2015, 2024))
IRS_FILES: Final = tuple(
    ("initial" if pair == "2324" else "history", f"state{direction}{pair}.csv")
    for pair in IRS_PAIRS for direction in ("inflow", "outflow")
) + tuple(("history", f"{pair}inmigall.csv") for pair in IRS_PAIRS)

DATASETS: Final = (
    Dataset(
        "census-state-population-vintage-2025",
        "US Census state population estimates and components, Vintage 2025",
        "US Census Bureau",
        "https://www.census.gov/data/datasets/time-series/demo/popest/2020s-state-total.html",
        CENSUS_CITE,
        "Official estimates base at April 2020 and July estimates through 2025. "
        "Separate natural change, domestic migration, international migration and residual; "
        "the first period is a partial year.",
        (("initial", "NST-EST2025-ALLDATA.csv"),),
        ("population", "migration", "united-states"),
    ),
    Dataset(
        "census-state-population-vintage-2020",
        "US Census state population evaluation estimates, Vintage 2020",
        "US Census Bureau",
        "https://www.census.gov/programs-surveys/popest/technical-documentation/research/evaluation-estimates/2020-evaluation-estimates/2010s-state-total.html",
        CENSUS_CITE,
        "Historical population and demographic components; retain the complete source CSV. "
        "For this study use 2015–2019 and do not splice incompatible Census bases into a change rate.",
        (("history", "nst-est2020-alldata.csv"),),
        ("population", "migration", "united-states"),
    ),
    Dataset(
        "irs-soi-state-migration-2015-2024",
        "IRS SOI state migration, filing-year pairs 2015–2016 to 2023–2024",
        "Internal Revenue Service, Statistics of Income",
        "https://www.irs.gov/statistics/soi-tax-stats-migration-data",
        US_CODE,
        "Public aggregate state inflow and outflow tables, plus state-level gross migration "
        "income and age breakdowns. Preserve suppression and aggregate rows. "
        "Matched-return coverage changed in 2022–2023. Filing years are not Census periods.",
        IRS_FILES,
        ("migration", "income", "united-states"),
    ),
    Dataset(
        "bea-state-regional-price-parities-2026-12-09",
        "BEA regional price parities and real personal income, state archive, 2026-12-09",
        "US Bureau of Economic Analysis",
        "https://www.bea.gov/data/prices-inflation/regional-price-parities-state-and-metro-area",
        "https://www.bea.gov/help/faq/147",
        "Original SARPP ZIP includes SARPP, SARPI and SAIRPD state tables and source documentation. "
        "RPP all-items coverage validated for 2014–2024. Review the real-income and rent rows separately.",
        (("controls", "SARPP.zip"),),
        ("prices", "income", "united-states"),
    ),
    Dataset(
        "fhfa-state-all-transactions-hpi-2026-12-09",
        "FHFA quarterly state all-transactions house price index, 2026-12-09",
        "Federal Housing Finance Agency",
        "https://www.fhfa.gov/data/house-price-index",
        "https://www.fhfa.gov/about/fhfa-policies/website-privacy-policy",
        "Quarterly repeat-sales house price index; 2014–2024 state-quarter grid verified. "
        "The index measures price changes, not cross-state absolute house prices.",
        (("controls", "hpi_at_state.csv"),),
        ("housing", "prices", "united-states"),
    ),
    Dataset(
        "census-state-tax-collections-2025",
        "US Census historical state government tax collections, 2025 release",
        "US Census Bureau",
        "https://www.census.gov/programs-surveys/stc/data/datasets.html",
        CENSUS_CITE,
        "Original STC historical workbook; workbook inventory and byte identity verified. "
        "State-government fiscal-year collections are not combined state-local taxes or household incidence. "
        "Review observation codes, nominal units and coverage before curation.",
        (("tax", "STC-Historical-DB.xlsx"),),
        ("public-finance", "taxation", "united-states"),
    ),
    Dataset(
        "taxmath-income-tax-v9",
        "TaxMath income tax tables, version 9 (2026-11-26)",
        "TaxMath",
        "https://taxmath.org/data/v9/",
        "https://creativecommons.org/licenses/by/4.0/",
        "Original jurisdiction, bracket and source CSVs with publisher release manifest. "
        "Single-filer schedules in nominal local currency; decimal rates. "
        "Use only relevant US state observations and review source citations and data statuses. "
        "The release starts in 2022, not 2014.",
        (("tax", "income-tax-jurisdictions.csv"), ("tax", "income-tax-brackets.csv"),
         ("tax", "income-tax-sources.csv"), ("tax", "taxmath-v9-manifest.json")),
        ("taxation", "income", "united-states"),
        "Creative Commons Attribution 4.0 International (CC BY 4.0)",
    ),
)


def sha256(raw: bytes) -> str:
    """Hash exact bytes, without newline or encoding normalization."""
    return hashlib.sha256(raw).hexdigest()


def read_candidate(root: Path, artifact: Artifact) -> dict[str, dict[str, object]]:
    """Fail closed on changed manifests, missing, unexpected or modified files."""
    folder = root / artifact.directory
    raw_manifest = (folder / "manifest.json").read_bytes()
    if sha256(raw_manifest) != artifact.manifest_sha256:
        raise ValueError(f"{artifact.directory}: manifest identity mismatch")
    manifest = json.loads(raw_manifest)
    if manifest["status"] != "candidate-not-canonical":
        raise ValueError(f"{artifact.directory}: unexpected candidate status")
    records: dict[str, dict[str, object]] = {}
    for item in manifest["files"]:
        name = item["path"]
        if not isinstance(name, str) or Path(name).name != name or name in records or name == "manifest.json":
            raise ValueError(f"Invalid or duplicate candidate path: {name}")
        path = folder / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Missing regular file: {path}")
        content = path.read_bytes()
        if len(content) != item["bytes"] or sha256(content) != item["sha256"]:
            raise ValueError(f"Source identity mismatch: {path}")
        records[name] = item
    if len(records) != artifact.count or {p.name for p in folder.iterdir()} != set(records) | {"manifest.json"}:
        raise ValueError(f"{artifact.directory}: unexpected file inventory")
    return records


def write_dataset(
    root: Path, candidates: Path, dataset: Dataset,
    records: dict[str, dict[str, dict[str, object]]],
) -> None:
    """Write one canonical snapshot and its per-dataset acquisition receipt."""
    folder = root / "datasets" / dataset.slug
    raw = folder / "raw"
    raw.mkdir(parents=True, exist_ok=False)
    files: list[dict[str, object]] = []
    evidence: list[dict[str, object]] = []
    dates: set[str] = set()
    for origin, name in dataset.files:
        item = records[origin][name]
        data = (candidates / origin / name).read_bytes()
        if sha256(data) != item["sha256"]:
            raise ValueError(f"Input changed after review: {origin}/{name}")
        (raw / name).write_bytes(data)
        dates.add(str(item["retrieved_utc"])[:10])
        fmt = Path(name).suffix.lstrip(".").lower()
        entry: dict[str, object] = {
            "path": f"raw/{name}", "role": "raw", "format": fmt,
            "sha256": item["sha256"],
            "notes": f"Exact acquisition bytes; source URL: {item['url']}; retrieved {item['retrieved_utc']}.",
        }
        count = item.get("rows")
        if count is None and isinstance(item.get("validation"), dict):
            count = item["validation"].get("rows")
        if isinstance(count, int):
            entry["row_count"] = count
        files.append(entry)
        artifact = next(a for a in ARTIFACTS if a.directory == origin)
        evidence.append({
            "acquisition_run": artifact.run, "artifact_id": artifact.artifact,
            "original_manifest_sha256": artifact.manifest_sha256, "source": item,
        })
    receipt = {
        "dataset_id": dataset.slug, "reviewed_at": "2026-12-10",
        "source_files": evidence, "byte_preservation": "exact",
    }
    receipt_bytes = (json.dumps(receipt, indent=2, sort_keys=True) + "\n").encode()
    (raw / "manifest.json").write_bytes(receipt_bytes)
    files.append({
        "path": "raw/manifest.json", "role": "raw", "format": "json",
        "sha256": sha256(receipt_bytes),
        "notes": "Registration receipt derived from pinned acquisition manifests; not an observation file.",
    })
    citation = (
        "TaxMath. TaxMath tax tables, version 9 (2026-11-26). Source: TaxMath (taxmath.org)."
        if dataset.slug == "taxmath-income-tax-v9"
        else f"{dataset.publisher}. {dataset.title}. Retrieved {', '.join(sorted(dates))}."
    )
    metadata = {
        "schema_version": 1, "id": dataset.slug, "title": dataset.title,
        "description": dataset.description, "domain": list(dataset.tags),
        "source": {
            "publisher": dataset.publisher, "url": dataset.url,
            "retrieved_at": max(dates),
            "snapshot": f"{dataset.title}; exact acquisition receipt SHA-256 {sha256(receipt_bytes)}",
        },
        "license": {"name": dataset.licence, "url": dataset.terms, "redistribution": "allowed"},
        "citation": {"text": citation, "url": dataset.url},
        "files": files, "lineage": [],
    }
    (folder / "metadata.yaml").write_text(
        yaml.safe_dump(metadata, sort_keys=False, allow_unicode=True), encoding="utf-8"
    )
    readme = (
        f"# {dataset.title}\n\n{dataset.description}\n\n"
        f"Source: [{dataset.publisher}]({dataset.url}).\n\n"
        f"Licence: [{dataset.licence}]({dataset.terms}).\n\n"
        f"Citation: {citation}\n\n"
        "The original source bytes are immutable. See metadata.yaml and raw/manifest.json "
        "for per-file SHA-256 values, source URLs and acquisition run identities. "
        "No analytical estimates are asserted by this registration.\n"
    )
    (folder / "README.md").write_text(readme, encoding="utf-8")


def register_adoption_exemptions(root: Path) -> None:
    """Record the seven planned consumers without inventing active contracts."""
    policy_path = root / "reports" / "canonical-adoption-policy.json"
    policy = json.loads(policy_path.read_text(encoding="utf-8"))
    exemptions = policy["exemptions"]
    if not isinstance(exemptions, list):
        raise ValueError("Invalid canonical adoption policy: exemptions must be a list")
    existing = {entry["dataset_id"] for entry in exemptions}
    if len(existing) != len(exemptions):
        raise ValueError("Duplicate canonical adoption exemption")
    changed = False
    for dataset in DATASETS:
        if dataset.slug in existing:
            continue
        exemptions.append({
            "dataset_id": dataset.slug,
            "rationale": (
                "Reviewed US interstate migration source registration precedes the planned "
                "data-platform-lab curation and medium-research-lab study. "
                "Acquisition and checksum verification are complete; no implemented consumer "
                "is asserted. Remove this exemption when the actual consumer registers its "
                "implementation commit, merged registry commit, exact file paths and SHA-256 values."
            ),
        })
        changed = True
    if changed:
        policy_path.write_text(
            json.dumps(policy, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )


def promote(root: Path, candidates: Path) -> None:
    """Verify all 47 sources before staging 36 licensed source files."""
    records = {a.directory: read_candidate(candidates, a) for a in ARTIFACTS}
    selected = [item for dataset in DATASETS for item in dataset.files]
    withheld = {("controls", f"fred-laus-{index:02d}.csv") for index in range(1, 12)}
    actual = {(origin, name) for origin, items in records.items() for name in items}
    if len(selected) != 36 or len(set(selected)) != 36 or set(selected) & withheld:
        raise ValueError("Invalid reviewed publication allowlist")
    if set(selected) | withheld != actual:
        raise ValueError("Reviewed file selection no longer matches pinned acquisitions")
    if any((root / "datasets" / dataset.slug).exists() for dataset in DATASETS):
        raise FileExistsError("A target snapshot already exists; do not overwrite immutable data")
    for dataset in DATASETS:
        write_dataset(root, candidates, dataset, records)
    attributes = root / ".gitattributes"
    text = attributes.read_text(encoding="utf-8").rstrip("\n")
    rules = "\n".join(f"datasets/{dataset.slug}/raw/** -text" for dataset in DATASETS)
    attributes.write_text(text + "\n\n# Preserve exact reviewed US migration source bytes.\n"
                          + rules + "\n", encoding="utf-8")
    register_adoption_exemptions(root)
    print("Staged 7 datasets, 36 source files, and scoped adoption exemptions; 11 FRED CSVs withheld.")


def main() -> None:
    """Stage reviewed snapshots into a checked-out registry."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--candidates", type=Path, required=True)
    args = parser.parse_args()
    promote(args.root, args.candidates)


if __name__ == "__main__":
    main()
