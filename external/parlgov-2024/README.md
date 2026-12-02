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
