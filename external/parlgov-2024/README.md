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
