# Transfermarkt-derived games — July 2026 snapshot

External source reference only. No raw or derived match data is committed.

## Source and reuse

- [Dataset and documentation](https://github.com/dcaribou/transfermarkt-datasets).
- [Publisher's data licence and games schema](https://github.com/dcaribou/transfermarkt-datasets/blob/master/data/prep/dataset-metadata.json): CC0 declaration for dataset resources.
- [Status announcement](https://github.com/dcaribou/transfermarkt-datasets/discussions/383): last data published 11 July 2026, games through 6 July 2026.
- Compressed games file: [games.csv.gz](https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data/games.csv.gz).
- Prior exact byte pin, reused from the [manager-change study](https://github.com/DiogoRibeiro7/Medium-Blog/blob/bbc7e57b659aac273e253171bd1484f88892a760/coach-change-decision/fetch_data.py):
  SHA-256 `142561989017d379bcf9e72bad0b87e0996bae0e7b710ebb3def9255f464c741`.
  This is a prior project pin, not a publisher-supplied checksum or a newly verified download.

The dataset publisher declares CC0; rights over underlying Transfermarkt data
remain to be reviewed before canonical redistribution or monetised reuse.
No claim of official attendance accuracy is made.

## Portuguese attendance study

Target: Portugal's first division (competition ID PO1), seasons starting
2016 through 2025 inclusive. Expected schedule: 306 games and 18 clubs per
season, 3,060 games in ten seasons. Verify actual coverage, do not assume it.
Compare attendance only after checking missing and explicitly zero values,
duplicate game identifiers and directed host–visitor pairs. Report pandemic
seasons separately. Stadium names do not establish historic usable capacity.
The source schema has match dates, not a guaranteed kickoff time or
pre-match standings. Preserve those distinctions.

The [official 2025/26 attendance table](https://www.ligaportugal.pt/competicao/618/liga-portugal-betclic/20252026/estatisticas/espectadores/jogo)
is a comparison source. [Liga Portugal terms](https://www.ligaportugal.pt/pages/termos-e-condicoes)
restrict copying, downloading and commercial use of website content.
Do not bulk scrape, mirror or republish the official table in this workflow.
Any official-data acquisition must have its own lawful reuse basis.

## Evidence check

First search the shared platform catalogue and local cache; the manager-change
study may already have the exact bytes. From the registry root, run:

```bash
python scripts/check_portuguese_attendance.py --input /path/to/games.csv.gz --output attendance-coverage.json
```

The check requires the prior compressed SHA-256, preserves blank attendance
versus recorded zero, and reports coverage by season. An incomplete schedule
is reported, not silently imputed. Duplicate identifiers and fixture pairs,
invalid counts, missing schema columns and hash mismatches fail closed.

A manually dispatched workflow can obtain the pinned file when no verified
retained copy is available. It requires confirmation that reuse was checked,
retains only the aggregate coverage receipt, and does not upload match data
or use provider credentials. It does not publish to the shared data platform.
Review the receipt before choosing the source and next ingestion step.
