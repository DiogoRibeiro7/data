# NYSERDA large-scale renewable projects

The New York State Energy Research and Development Authority publishes on the state's open data portal (dataset [dprp-55ye](https://data.ny.gov/d/dprp-55ye)) every large-scale renewable project it has contracted since 2004: solicitation, eligibility tier, technology, fixed REC price or index (O)REC strike price, developer, capacity, delivery dates and project status, including cancelled contracts. The dataset's metadata on the portal carries no licence of its own (it names NYSERDA for attribution), so the portal's [OPEN-NY Terms of Use](https://data.ny.gov/dataset/OPEN-NY-Terms-Of-Use/77gx-ii52) of 8 March 2013 apply. Reviews of that document describe a non-exclusive, revocable licence to use the content freely, with no attribution or share-alike requirement. The document itself (a PDF) could not be read from the registry's environment, so redistribution stays recorded as unresolved until its text is checked.

## Consumer contract

`Medium-Blog/wind-auctions-winners-curse` downloads the full CSV export, checks it against `metadata.yaml` and keeps the contracts of the competitive solicitations (RESRFP for land-based renewables, ORECRFP for offshore wind). `source_updated` is the dataset's Data Through Date, 30 September 2026. For contracts of the 2017 to 2019 solicitations the index strike price is NYSERDA's 2021 conversion offer, not the original fixed-price bid.

## Why the bytes are not mirrored

NYSERDA is the authoritative source and refreshes the table in place, so the pin stops matching at the next refresh. A public snapshot needs the redistribution question settled from the text of the terms first. Until then a private copy of the pinned CSV is kept in the R2 bucket only ([`private-backups/nyserda-large-scale-renewables.json`](../../private-backups/nyserda-large-scale-renewables.json)).
