# ParlGov — release 2024 (V1)

## Identity and provenance

- Authors: Holger Döring and Philip Manow.
- Published release: 12 August 2024; Harvard Dataverse V1, DOI
  [10.7910/DVN/2VZ5ZC](https://doi.org/10.7910/DVN/2VZ5ZC).
- [Publisher release announcement](https://www.parlgov.org/2024/08/12/parlgov-2024-released/).
- [Project description and citation](https://parlgov.org/about/).
- [Coding rules](https://parlgov.fly.dev/docs/codebook/).

ParlGov documents elections, parties and cabinet membership in 37 EU/OECD
democracies; the stable release extends to June 2023. It includes both
national lower-house and European Parliament elections. Filter the latter
out for the parliamentary-incumbency analysis.

The project [licence statement](https://github.com/hdigital/parlgov-web/blob/main/README.md)
explicitly identifies ParlGov Dataverse data as CC0 1.0. Code and
documentation have their own licensing; do not extend the data grant to
unverified files. Scientific citation: Döring, Holger and Philip Manow
(2024), *Parliaments and Governments Database (ParlGov): Release 2024*,
Harvard Dataverse, V1, doi:10.7910/DVN/2VZ5ZC.

## Acquisition and review

See [proposal #335](https://github.com/DiogoRibeiro7/data/issues/335).
The DOI and version identify the candidate release, not verified bytes.
No files are mirrored in this record.

1. Open the DOI landing page and select version 1.0 explicitly. Record
   the Dataverse file inventory, file IDs, original-format filenames,
   byte sizes and available upstream checksums. Inspect file-specific terms.
2. Select the release SQLite database and codebook, or original-format
   party, election and cabinet tables if available; avoid duplicating
   equivalent representations without analytical justification.
3. After proposal review, download original bytes outside the registry;
   check publisher checksums, calculate SHA-256 and capture retrieval
   timestamp, resolved URL, file ID, version and content type. Do not
   silently substitute a development branch or converted Dataverse file.
4. Inspect the database read-only: inventory tables, verify keys and
   relationships, source coverage, national election types, cabinet
   membership, PM-party indicators, election dates and party identifiers.
5. Submit a separately reviewed canonical snapshot with exact metadata,
   hashes, citations and storage review if approved. Reuse an existing
   verified snapshot instead if discovered.

Planned research use: independently validate overlapping election, party
and cabinet histories in
[the electoral-fatigue companion](https://github.com/DiogoRibeiro7/Medium-Blog/tree/main/electoral-fatigue-analysis).
The stable release is not a source for July 2023 onward. Crosswalk
party IDs, election types, caretaker governments and political entities;
do not concatenate sources as if they were independent elections.
No implemented consumer or accepted analytical archive is claimed.

## Executable acquisition

Use the [local acquisition script](../../scripts/acquire_electoral_sources.py)
with Python 3.12+ (standard library only). Run from the registry root:

```bash
python scripts/acquire_electoral_sources.py discover-parlgov \
  --output "$HOME/electoral-staging/parlgov-discovery" \
  --review-note "Reviewed ParlGov CC0 release and local research use"
python scripts/acquire_electoral_sources.py stage \
  --plan "$HOME/electoral-staging/parlgov-discovery/plan.json" \
  --output "$HOME/electoral-staging/parlgov-v1"
```

Discovery retrieves the precise Dataverse 1.0 file inventory, checks DOI,
released version, explicit CC0 and unrestricted file status. It selects
`parlgov-experimental.db`, identified by the [publisher as the complete
public database](https://parlgov.org/2024/10/01/retiring-from-parlgov/), rather
than selecting every SQLite representation. The release codebook is selected
by its conventional `codebook.pdf` name or a unique identifiable PDF;
missing or ambiguous required files fail with the logged release inventory.
It records the original metadata
locally and pins publisher size/checksum. The staging command preserves
original file bytes, checks their size, format and publisher checksum,
and records actual SHA-256 in a receipt. Keep the receipt SHA-256 from the
terminal in trusted run evidence, then verify offline:

```bash
python scripts/acquire_electoral_sources.py verify \
  --directory "$HOME/electoral-staging/parlgov-v1" \
  --receipt-sha256 <trusted-receipt-sha256>
```

The **Electoral source acquisition — ParlGov** workflow can run manually
and also runs on pull requests touching its acquisition script, tests or
workflow definition. It performs the same live steps and uploads the
reviewed plan and receipt only. No source bytes or original Dataverse metadata are uploaded or
committed. A checksum receipt is not a canonical approval or a validated
relational schema. If discovery fails, inspect the upstream version and
file metadata; never switch to a floating latest release to bypass it.

The REPDEM election codebook identifies ParlGov as an input source.
Accordingly, overlap checks may find coding discrepancies but are not
independent verification of electoral facts. Use original national
electoral authorities for genuinely independent spot checks.

## Verified capture and pinned candidate (3 December 2026)

[Acquisition run 47099945285](https://github.com/DiogoRibeiro7/data/actions/runs/47099945285)
completed successfully, including nine offline tests and original-format
downloads. The original [plan](capture-2026-12-03/plan.json) and
[receipt](capture-2026-12-03/receipt.json) are preserved byte for byte from
the workflow artifact. The receipt digest was also reported in the run log.

| File | Dataverse file ID | Bytes | SHA-256 |
| --- | ---: | ---: | --- |
| parlgov-experimental.db | 10437084 | 7307264 | `e7ed3de0d22f31085b09edb1b08de3e74b25b1e0b473706630c6ff4066a2877f` |
| codebook.pdf | 10437091 | 248194 | `a445af6a4e9e8b396c1dc777c070ae491c44963f2cae6f42903f9545dc29199d` |

Both upstream MD5 values were checked during capture. The first run
discarded the raw bytes after publishing its metadata-only artifact.
Therefore the next recovery obtains **only these pinned bytes**, reusing
a local cache where available rather than acquiring a new release.

```bash
python scripts/capture_pinned_parlgov.py \
  --output "$HOME/electoral-staging/parlgov-reviewed"
# Or add --source-dir /path/to/previously-captured/raw to avoid a new download.
```

The [recovery workflow](../../.github/workflows/capture-pinned-parlgov.yml)
runs automatically for relevant PRs and supports manual dispatch. It
compares recovered SHA-256 and sizes with the original receipt, checks
SQLite integrity and inspects the actual schema and the three core views
(view_party, view_election, view_cabinet). It retains original raw bytes,
both receipts, the plan and schema-audit.json as a review candidate artifact.
The database and codebook were unrestricted files in the release with
verified CC0 metadata; no REPDEM bytes are captured or uploaded.

Review the observed column definitions, election type codes, cabinet
membership/formation grain, missingness and date ranges before constructing
a source-specific normalization adapter. Duplicate groups in a candidate
key are diagnostic; they are not silently dropped or taken as proof of
invalid data. SQLite integrity does not establish historical completeness,
correctness, or compatible political/economic definitions.

No canonical dataset is registered yet. Following review of the candidate
and approval of the [dataset proposal](https://github.com/DiogoRibeiro7/data/issues/335),
promote the exact files under the registry's immutable snapshot and
adoption rules. Any subsequent consumer must pin the accepted commit and
hashes. The new schema audit is not a real electoral panel or model result.

## Canonical registration review (4 December 2026)

The recovered artifact from [run 47222718194](https://github.com/DiogoRibeiro7/data/actions/runs/47222718194)
(artifact 15781274063) was downloaded and inspected locally. Both original
file SHA-256 and publisher MD5 values matched the receipt independently.
The artifact ZIP SHA-256 is
`f51a72ff296be2fc6e7c8b92cccb379e86ee4c057de323b5dafdc8967b611c0b`;
its schema audit SHA-256 is
`7f7ff29bea335e45573d441c4ffa44ced862135c6b58e98081b84756278ca21f`.

Read-only SQLite inspection confirmed 40 tables/views; 845 distinct
national parliamentary elections and 183 European Parliament elections,
1,621 cabinets, 1,707 parties and 37 countries. Filtering national
parliamentary election dates to 1952–2025 gives 610 candidates, not an
eligible analysis sample. The latest source election is June 2023.
Seven cabinet-party duplicate key groups and 37 cabinets with no recorded
PM flag require documented review in normalization. The source codebook
covers established democracies and uses experimental coverage before 1945.
Source party identities and alliance conventions must be retained and
reviewed rather than assumed comparable.

The [registration script](../../scripts/promote_reviewed_parlgov.py)
stages the exact source files under `datasets/parlgov-2024-v1/`, but does
not commit or push them. The canonical-adoption policy records a temporary
exemption until the real companion consumer is implemented. No source
data are re-downloaded and no consumer contract is fabricated.

The [registration workflow](../../.github/workflows/register-reviewed-parlgov.yml)
runs a read-only staging/validation job on relevant PRs, regenerates the
repository reports and static distribution, and saves a binary-safe
registration patch for review. After merging the implementation, dispatch
the workflow on main to create the separate
`data/parlgov-2024-v1-canonical` branch. It refuses to overwrite an existing
branch and does not write main. Review and merge the resulting dataset
registration PR before declaring canonical adoption. If the original
candidate artifact expires, stop rather than select another vintage.
