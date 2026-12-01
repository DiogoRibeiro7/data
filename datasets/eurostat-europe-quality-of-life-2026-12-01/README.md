# Eurostat: Portugal and 29 other European countries beyond GDP per head, 2005-2025 (population to 1 January 2026)

Canonical snapshot of thirteen Eurostat API responses that place each country of
the EU 27, Norway, Switzerland and Iceland on income, prices, health, safety,
climate, air quality, well-being, migration and tourism.

## Why this dataset is canonical

`DiogoRibeiro7/Medium-Blog` (folder `portugal-quality-of-life`) needs these
series to reproduce its numbers exactly. Eurostat's dissemination API serves
only the current vintage of each dataset, so a query cannot be pinned the way a
Git commit can. The registry keeps the responses byte for byte, with checksums,
so the downstream output does not change when Eurostat revises a series.

## Upstream identity

- Publisher: Eurostat (European Commission)
- Service: dissemination API, JSON-stat 2.0
  (`https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data`)
- Retrieved: **2026-12-01T13:56:48Z** to **13:57:01Z**
- Each file keeps Eurostat's own `updated` timestamp for the dataset, and
  `metadata.yaml` records the exact query string of each file.

## Files

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `raw/prc_ppp_ind.json` | 31,904 | `2c8d5bfd51a78f4e88f44e9b681ceaf7de88afb78c72cc141c3d25dda5f3e771` |
| `raw/ilc_di03.json` | 8,489 | `89cf919f60b45f18ca412bd333e317c1998c7b79169517d6db76a83b37b11533` |
| `raw/demo_mlexpec.json` | 7,423 | `29d23fb30d434e9a6f9b8f8c5f377cd30045aeb5078bbc07cb3d18291854c398` |
| `raw/hlth_hlye.json` | 14,598 | `b7f7e21dcb90e28cc2395998f5810cf5aa3c801a92feac7647a7b9f84d847621` |
| `raw/crim_off_cat.json` | 6,685 | `db5a6917d987912bbf85d79fe054750c11b309d61a5c4a97dbbe225e22a20624` |
| `raw/ilc_mddw03.json` | 6,546 | `7af5848d9605f5a96fe761be894d39a161b89b580e2da54b7087a937e263848f` |
| `raw/nrg_chdd_a.json` | 21,134 | `da1b7d3f040568660250e7584dc2858de3d250e7ec53d76515aefade3d27c6c0` |
| `raw/sdg_11_52.json` | 8,383 | `35008ffd8329d69cb07baf516640c6882f2bc12d7c74cda7f5b0033613a182f5` |
| `raw/ilc_pw01.json` | 7,148 | `d19f9304b4d88c99c679d39d9bad687f85c839c5ea1a97bed68bfaaec98123f4` |
| `raw/ilc_pw03.json` | 7,334 | `8c16f34e3ba2fa29da8c3515c955470ff97e86e54181e9efe1ea64f071e1f8f7` |
| `raw/demo_gind.json` | 13,306 | `6b05bf1a061da0cea7100fdf27f952ed5504bc7a03a1b3a4c87a33ac33a633d9` |
| `raw/tour_occ_ninat.json` | 13,792 | `0aaac6f3cdadf05705b04af05e6d25aea2ae08a6fbacee2af175c892a8bf94c3` |
| `raw/nrg_ind_ren.json` | 13,255 | `98f5a10f1255de9cda77a916b8a6e6d9810588bce19ccb4de1c3e9959f26a7c7` |

What each file holds:

- `prc_ppp_ind.json`: Price level indices (EU27 2020 = 100) and per-capita volume indices in PPS (EU27 2020 = 100) for GDP, actual individual consumption (A01), restaurants and hotels (A0111) and housing, water, electricity, gas and other fuels (A0104), 2015 onward.
- `ilc_di03.json`: Median equivalised net income (MED_EI) in purchasing power standards, total population, 2015 onward (EU-SILC).
- `demo_mlexpec.json`: Life expectancy at birth (age under 1), both sexes, years, 2015 onward.
- `hlth_hlye.json`: Healthy life years and life expectancy at birth, and healthy life years at 65, both sexes, years, 2015 onward.
- `crim_off_cat.json`: Police-recorded intentional homicide (ICCS0101) per hundred thousand inhabitants, 2015 onward.
- `ilc_mddw03.json`: Share of the population reporting crime, violence or vandalism in their area, all households, 2015 onward (EU-SILC).
- `nrg_chdd_a.json`: Heating degree days (HDD) and cooling degree days (CDD), annual, 2005 onward.
- `sdg_11_52.json`: Premature deaths due to exposure to fine particulate matter (PM2.5), rate per hundred thousand inhabitants, 2015 onward.
- `ilc_pw01.json`: Average overall life satisfaction (0-10), people aged 16 and over, both sexes, all education levels, every year published (2013, 2018, 2021 onward).
- `ilc_pw03.json`: Average trust in others (0-10), people aged 16 and over, both sexes, all education levels, every year published.
- `demo_gind.json`: Crude rate of net migration plus statistical adjustment (per thousand) and population on 1 January, 2015 onward.
- `tour_occ_ninat.json`: Nights spent by residents and non-residents at hotels, holiday and short-stay accommodation and camping sites (I551-I553), 2015 onward.
- `nrg_ind_ren.json`: Share of renewable energy in gross final energy consumption (REN) and in electricity (REN_ELC), percent, 2015 onward.

## Notes for users

- Iceland has no degree-day series in `nrg_chdd_a`; its life-satisfaction and
  trust values (`ilc_pw01`, `ilc_pw03`) exist only for 2013 and 2018, and its
  EU-SILC income (`ilc_di03`) ends in 2020. Composite scores that use any of
  these measures cover 29 countries, and nothing for Iceland should be read as
  covering 2019-2025 on them.
- `demo_gind` includes population on 1 January 2026; its net-migration rate ends
  in 2025. Every other file ends in 2023, 2024 or 2025.
- Switzerland's EU-SILC values (`ilc_di03`, `ilc_pw01`, `ilc_pw03`) end in 2024.
- Homicide counts are small in several countries; average several years rather
  than reading a single year.

## Licence

Eurostat free re-use policy (Commission Decision 2011/833/EU): re-use allowed
with acknowledgement of the source.
