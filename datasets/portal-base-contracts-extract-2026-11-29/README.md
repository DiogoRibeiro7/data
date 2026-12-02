# Portal BASE (IMPIC): Portuguese public contracts 2012–2026, pseudonymised extract

Every public contract registered on Portal BASE and published by IMPIC on dados.gov.pt in the fifteen yearly files of 29 November 2026: 2,305,354 contracts signed from 2012 to 29 November 2026, one gzipped CSV per signing year (`derived/contracts_YYYY.csv.gz`), 42 columns.

## What is kept and what is not

Kept: contract identifier, signing, publication, award-decision and closing dates, procedure type, legal basis and regime as published, special-measures flag, contract types, buyer tax number and name, buyer NUTS region, CPV code of the main object, first place of execution, contract price, base price, estimated price and effective price (euros, without VAT), contract status, duration, and the counts of bidders, proposals, lots and invited firms.

Not kept: the raw files themselves (16–77 MB each, replaced every two weeks by IMPIC); any name of a supplier, bidder or invited firm; the contract description and every free-text field. Suppliers are integer codes in order of first appearance, reading the files from 2012 to 2026, so the coding is reproducible from the same raw files and stable within this extract. A buyer whose tax number belongs to a person is coded the same way (prefix `P`), and the region of a supplier who is a person is left blank.

## Provenance

`raw/dados_gov_dataset.json` is the dados.gov.pt API record of the source dataset (id `66d72d488ca4b7cb2de28712`), listing each yearly file with its URL, size and SHA-1. `derived/manifest.json` records, for each year, the raw file's URL, size, SHA-1 (as published and as recomputed; they match) and SHA-256, and the extract's rows and SHA-256. The extract is rebuilt with

```bash
python scripts/extract_portal_base_contracts.py --raw <dir with contratosYYYY.zip> --output <dir> --resources raw/dados_gov_dataset.json
```

Coverage notes: simplified direct awards (article 128, below EUR 5,000) are almost absent from the files except in 2020–2022; contracts under the regional regimes of the Azores and Madeira and under special decrees carry their own regime label; 2026 runs to 29 November.

Licence: public domain as published on dados.gov.pt ("Outra (Domínio Público)"). Cite IMPIC, Portal BASE.

First consumer: `Medium-Blog/portugal-procurement-thresholds`.
