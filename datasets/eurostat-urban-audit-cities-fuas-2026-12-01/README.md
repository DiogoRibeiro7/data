# Eurostat city statistics (Urban Audit) for cities and functional urban areas, with national-accounts employment (snapshot of 2026-12-01)

Source: Eurostat (European Commission), https://ec.europa.eu/eurostat/web/cities/database, downloaded 2026-12-01. Licence: [Eurostat free re-use policy (Commission Decision 2011/833/EU)](https://ec.europa.eu/eurostat/help/copyright-notice); attribute the source and say that derived results are the user's own.

## Why the bytes are stored here

The consumers used to call the live API, which serves only the current vintage. On 2026-12-01 the API no longer served the bytes some of them had pinned (the provider had revised or re-stamped the responses), so the pinned files could not be fetched again. These are the exact responses downloaded that day; the consumers' reference outputs were reproduced on them without change. The live-API history stays in [`external/eurostat-urban-audit-cities-fuas`](../../external/eurostat-urban-audit-cities-fuas/).

## Files

7 JSON files in `raw/`, each the exact response to one query; the query URL, size, SHA-256 and the provider's own update stamp are in `metadata.yaml`.

## Consumers

`DiogoRibeiro7/Medium-Blog`: `centres-users-residents`, through `data_sources/eurostat-urban-audit-cities-fuas.json`. See `consumers/medium-blog/`.
