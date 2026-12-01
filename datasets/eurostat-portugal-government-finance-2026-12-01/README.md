# Eurostat Portugal general government debt, deficit, interest, GDP and bond yields (snapshot of 2026-12-01)

Source: Eurostat (European Commission), https://ec.europa.eu/eurostat/data/database, downloaded 2026-12-01. Licence: [Eurostat free re-use policy (Commission Decision 2011/833/EU)](https://ec.europa.eu/eurostat/help/copyright-notice); attribute the source and say that derived results are the user's own.

## Why the bytes are stored here

The consumers used to call the live API, which serves only the current vintage. On 2026-12-01 the API no longer served the bytes some of them had pinned (the provider had revised or re-stamped the responses), so the pinned files could not be fetched again. These are the exact responses downloaded that day; the consumers' reference outputs were reproduced on them without change. The live-API history stays in [`external/eurostat-portugal-government-finance`](../../external/eurostat-portugal-government-finance/).

## Files

4 JSON files in `raw/`, each the exact response to one query; the query URL, size, SHA-256 and the provider's own update stamp are in `metadata.yaml`.

## Consumers

`DiogoRibeiro7/Medium-Blog`: `portugal-debt-2035-probability`, through `data_sources/eurostat-portugal-government-finance.json`. See `consumers/medium-blog/`.
