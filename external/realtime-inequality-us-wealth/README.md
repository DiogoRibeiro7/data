# Realtime Inequality: monthly US wealth distribution

## Source identity and scope

[Realtime Inequality](https://realtimeinequality.org/) publishes monthly
US distributional income and wealth estimates beginning in January 1976.
See the [methodology](https://realtimeinequality.org/methodology/),
[working paper](https://www.nber.org/papers/w30229) and
[2022 replication package](https://github.com/thomasblanchet/real-time-inequality).

The portal offers group, population, wealth-definition and frequency
options. Preserve their original dimensions, including any total group,
top percentiles and other available rank groups. Do not sum overlapping
percentile groups. If an export contains group mean wealth and group
population, a share must be calculated using corresponding group and
total aggregates for the same date, unit and wealth concept; confirm
the definitions before computing the ratio.

Use historical monthly estimates, not the current-day projected series.
The site reported monthly estimates through September 2026 (update
25 November 2026) in the review on 11 December 2026. This does not pin
any export or establish its actual contents.

## Reuse decision

The [replication licence](https://github.com/thomasblanchet/real-time-inequality/blob/main/LICENSE.txt)
specifies CC BY 4.0 for databases and tables, and modified BSD for
software. The [replication README](https://github.com/thomasblanchet/real-time-inequality)
documents source-specific restrictions, including IRS and IPUMS inputs.
The exact current aggregate export and its licence scope still need
verification. Keep redistribution unresolved pending review. Do not
mirror the underlying synthetic microfiles or any restricted inputs.

## Acquisition and validation

- Identify the provider's actual aggregate download endpoint and parameters
  using the official download control. Save the original export with release
  label, byte size and SHA-256 only after the reuse/storage decision.
- Check time, group, unit, metric, unique keys, units and missingness.
- Distinguish release date, retrieval date and observation date.
- Reproduce 1978 and 2025 chart values from annual averages only after
  confirming the population and annual aggregation convention. Compare
  overlapping estimates with the separate Saez–Zucman/WID series.

See proposal [#427](https://github.com/DiogoRibeiro7/data/issues/427).
No active consumer or canonical snapshot is declared.
