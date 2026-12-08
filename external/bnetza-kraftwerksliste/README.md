# Bundesnetzagentur, Kraftwerksliste

The power plant list of the German network agency: every generating unit at a site of 10 MW or more, in operation, in a reserve, temporarily or finally closed, with energy carrier, net capacity, year of commissioning and year and legal route of closure. Since 2021 the data come from the Marktstammdatenregister.

- Source: [bundesnetzagentur.de, Kraftwerksliste](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/Versorgungssicherheit/Erzeugungskapazitaeten/Kraftwerksliste/start.html), file `Kraftwerksliste.xlsx`.
- Snapshot of the list of 5 November 2026, stored 8 December 2026: `datasets/bnetza-kraftwerksliste-2026-12-08`.

## Rights

Datenlizenz Deutschland – Namensnennung – Version 2.0 (dl-de/by-2-0). Cite the Bundesnetzagentur and the Marktstammdatenregister.

## Data notes

- The file is replaced several times a year and the version parameter of its URL changes. Use the dated snapshot.
- Wind and solar units below the site threshold are not listed individually.

## Consumer contracts

- `Medium-Blog/fossil-plant-closures`: commissioning and closure years of German coal, lignite and gas units for a survival analysis with left truncation.
