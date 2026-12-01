# Eurostat employed persons aged 15-74 by NUTS 2 region, Portugal, Grande Lisboa and Península de Setúbal (snapshot of 2026-12-01)

Source: Eurostat (European Commission), https://ec.europa.eu/eurostat/databrowser/view/lfst_r_lfe2emp/default/table, downloaded 2026-12-01. Licence: [Eurostat free re-use policy (Commission Decision 2011/833/EU)](https://ec.europa.eu/eurostat/help/copyright-notice); attribute the source and say that derived results are the user's own.

## Why the bytes are stored here

The consumers used to call the live API, which serves only the current vintage. On 2026-12-01 the API no longer served the bytes some of them had pinned (the provider had revised or re-stamped the responses), so the pinned files could not be fetched again. These are the exact responses downloaded that day; the consumers' reference outputs were reproduced on them without change. The live-API history stays in [`external/eurostat-regional-employment-pt`](../../external/eurostat-regional-employment-pt/).

## Files

1 JSON files in `raw/`, each the exact response to one query; the query URL, size, SHA-256 and the provider's own update stamp are in `metadata.yaml`.

## Consumers

`DiogoRibeiro7/Medium-Blog`: `lisbon-metro-ridership`, through `data_sources/eurostat-regional-employment-pt.json`. See `consumers/medium-blog/`.
