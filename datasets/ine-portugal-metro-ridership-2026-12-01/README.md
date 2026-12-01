# INE Portugal metro survey (passengers, passenger-km, place-km), Lisbon airport passengers, regional bus and river-line passengers (snapshot of 2026-12-01)

Source: Instituto Nacional de Estatística, I.P. (Statistics Portugal), https://www.ine.pt/xportal/xmain?xpid=INE&xpgid=ine_api_v2&xlang=pt, downloaded 2026-12-01. Licence: [CC BY 4.0 (INE statistical information)](https://creativecommons.org/licenses/by/4.0/); attribute the source and say that derived results are the user's own.

## Why the bytes are stored here

The consumers used to call the live API, which serves only the current vintage. On 2026-12-01 the API no longer served the bytes some of them had pinned (the provider had revised or re-stamped the responses), so the pinned files could not be fetched again. These are the exact responses downloaded that day; the consumers' reference outputs were reproduced on them without change. The live-API history stays in [`external/ine-portugal-metro-ridership`](../../external/ine-portugal-metro-ridership/).

## Files

7 JSON files in `raw/`, each the exact response to one query; the query URL, size, SHA-256 and the provider's own update stamp are in `metadata.yaml`.

## Consumers

`DiogoRibeiro7/Medium-Blog`: `lisbon-metro-ridership`, through `data_sources/ine-portugal-metro-ridership.json`. See `consumers/medium-blog/`.
