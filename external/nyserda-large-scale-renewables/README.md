# NYSERDA large-scale renewable projects

The New York State Energy Research and Development Authority publishes on the state's open data portal (dataset [dprp-55ye](https://data.ny.gov/d/dprp-55ye)) every large-scale renewable project it has contracted since 2004: solicitation, eligibility tier, technology, fixed REC price or index (O)REC strike price, developer, capacity, delivery dates and project status, including cancelled contracts. The portal states no licence for the dataset, so redistribution is recorded as unresolved.

## Consumer contract

`Medium-Blog/wind-auctions-winners-curse` downloads the full CSV export, checks it against `metadata.yaml` and keeps the contracts of the competitive solicitations (RESRFP for land-based renewables, ORECRFP for offshore wind). `source_updated` is the dataset's Data Through Date, 30 September 2026. For contracts of the 2017 to 2019 solicitations the index strike price is NYSERDA's 2021 conversion offer, not the original fixed-price bid.

## Why the bytes are not mirrored

NYSERDA is the authoritative source and refreshes the table in place, so the pin stops matching at the next refresh. A canonical snapshot would need the licence question resolved first.
