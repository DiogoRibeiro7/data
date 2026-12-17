# Eurostat business demography (bd_9bd_sz_cl_r2), enterprise births and survivals

Business demography statistics count, for each country, sector and size class, the enterprises born in a year and how many of them are still active one to five years later. They come from the national business registers under the structural business statistics regulations.

- Source: [Eurostat, bd_9bd_sz_cl_r2](https://ec.europa.eu/eurostat/databrowser/view/bd_9bd_sz_cl_r2/default/table), business demography by size class and NACE Rev. 2 activity (2004-2020), and its [metadata](https://ec.europa.eu/eurostat/cache/metadata/en/bd_esms.htm).
- Snapshot: `datasets/eurostat-bd-9bd-sz-cl-r2-2026-12-17`, one filtered JSON-stat response (size class total, NACE sections B to N and B-N_X_K642, births and survivors after one to five years).

## Rights

Eurostat free re-use policy (Commission Decision 2011/833/EU), with attribution: source Eurostat, dataset bd_9bd_sz_cl_r2.

## Data notes

- An enterprise birth is the creation of a combination of production factors with no other enterprise involved: mergers, take-overs, break-ups and changes of activity are not births. A survival in t of an enterprise born in t-k means the enterprise is still active, or its activity was taken over by a linked enterprise.
- The table ends in 2020. From reference year 2021 the statistics follow the European Business Statistics regulation and are published as `bd_size`, with a break in series.
- Status flags mark provisional values (`p`), breaks (`b`), estimates (`e`), differing definitions (`d`), low reliability (`u`) and confidential cells (`C`).

## Consumer contracts

- `medium-research-lab/survival-analysis-for-data-scientists`: Part 8 of the survival series, frailty models, on the survival of enterprise birth cohorts by country and sector.
