# DGFiP Demandes de valeurs foncières (DVF)

Sales of land and buildings recorded by the Direction générale des Finances publiques from notarial deeds and the cadastre, over a rolling five-year window: date of the deed, nature of the transfer (sale, sale before completion, auction, exchange, expropriation), price, address, cadastral parcel, type of premises (house, flat, outbuilding, commercial), number of rooms, built and land area. France except Alsace, Moselle and Mayotte.

- Source: [data.gouv.fr, Demandes de valeurs foncières](https://www.data.gouv.fr/fr/datasets/demandes-de-valeurs-foncieres/), one pipe-delimited text file per year, zipped.
- Not stored in this registry (personal data, see below). This record pins the exact upstream files.

## Rights and personal data

Licence Ouverte / Open Licence 2.0, with the conditions of article R112 A-3 of the Livre des procédures fiscales (décret n° 2018-1350 du 28 décembre 2018). DGFiP states that the files contain personal data, that their use must not allow the re-identification of the persons concerned, and that reuse must not allow indexing by external search engines. Keep the raw files in a private local cache, never commit them, and publish only aggregates. Cite DGFiP, Demandes de valeurs foncières, with the delivery date.

## Pinned files, delivery of 12 October 2026

Sizes and SHA-1 checksums as reported by the data.gouv.fr API for the delivery published on 12 October 2026, and SHA-256 computed on 8 December 2026 from files that matched those SHA-1 values:

- `valeursfoncieres-2023.txt.zip`, 71,698,391 bytes, SHA-1 `b34a55b54c6973e395a2249f0146a5545cf65774`, SHA-256 `cc2e1de3ba44a7b8b39501be4f772ba5ed5628f96d90c8e28521e29c6e2595bd`, https://static.data.gouv.fr/resources/demandes-de-valeurs-foncieres/20261012-171627/valeursfoncieres-2023.txt.zip
- `valeursfoncieres-2024.txt.zip`, 65,417,590 bytes, SHA-1 `4d4b8a3c450b5f2a81086928519800708c946655`, SHA-256 `eb01387607144851e53723740499a22425748543754a1b6f4a82f4de7726e26b`, https://static.data.gouv.fr/resources/demandes-de-valeurs-foncieres/20261012-171636/valeursfoncieres-2024.txt.zip
- `valeursfoncieres-2025.txt.zip`, 71,037,343 bytes, SHA-1 `6446d9f536f4bfb32abcb6cf2a458b797f174d85`, SHA-256 `86ee8bfb32372daf8c668b414628dbbf6f3c750ca330f2ca27ef2896d6fa49f0`, https://static.data.gouv.fr/resources/demandes-de-valeurs-foncieres/20261012-171642/valeursfoncieres-2025.txt.zip
- `valeursfoncieres-2026-s1.txt.zip`, 31,913,761 bytes, SHA-1 `019a72a9de6baa79d2f97a4c7de435a332e12485`, SHA-256 `79387dcae02dd0e1f98525482fe8f36cc3e137f679da38ac4b83f631af5845ea`, https://static.data.gouv.fr/resources/demandes-de-valeurs-foncieres/20261012-171648/valeursfoncieres-2026-s1.txt.zip

The same delivery also has `valeursfoncieres-2021-s2.txt.zip` and `valeursfoncieres-2022.txt.zip`.

## Data notes

- One row per disposition, parcel and premises: a sale of a flat with a cellar has two rows with the same price. The consumer below rebuilds sales by grouping on département, commune, deed date, nature, price and disposition number before counting.
- The price is the price of the whole disposition, including every parcel and premises in it.
- Each half-yearly delivery revises the whole history, so counts for the same month differ between deliveries. Pin the delivery.
- Dates are written dd/mm/yyyy and amounts with a decimal comma. Rows in the 2023, 2024, 2025 and 2026 (first half) files: 3,819,188, 3,505,340, 3,793,113 and 1,697,942.

## Consumer contracts

- `medium-research-lab/eu-tax-incidence`, Part 5 (French property transfer duties, 2025): residential sales aggregated by département, month of deed and type (house, flat), 2023 to June 2026, on a GitHub-hosted runner. Only the aggregate leaves the runner.

## Stored aggregate

The residential aggregate of this delivery is stored as [`dgfip-dvf-residential-monthly-2026-10-12`](../../datasets/dgfip-dvf-residential-monthly-2026-10-12/) (no personal data), built by `scripts/aggregate_dvf_residential.py` and rebuilt from these files by the workflow `verify-dvf-residential-aggregate.yml`.
