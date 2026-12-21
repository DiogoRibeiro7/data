# OECD MSTI: triadic patent families by inventor residence, 1995–2024

30 geographies including EU27_2020; 870 observed of 900 requested cells, 30 absent, no explicit nulls. All requested geographies have observations in 1995–2023. Primary flags: 780 blank, 30 B, 60 E.

## Provenance

[Acquisition run 50771006362](https://github.com/DiogoRibeiro7/data/actions/runs/50771006362), artifact 17424598708; recorded archive SHA-256 `1155abb0705f6815c6666a4fda78d716124cfde9172686dbd1baa30a19887bb1`. Exact manifest and source hashes are verified before registration. SDMX dataflow DSD_MSTI@DF_MSTI version 1.3; observation vintage not established by HTTP headers. See [original manifest](raw/manifest.json).

## Reuse and interpretation

[Source](https://www.oecd.org/en/data/indicators/triadic-patent-families.html); [reuse terms](https://www.oecd.org/en/about/terms-conditions.html). Only the published OECD aggregate indicator is registered, not underlying patent documents or PATSTAT microdata. The OECD MSTI description identifies OECD patent databases as the source; section 3 permits distribution of published data subject to source-specific exceptions. No separate restriction was identified on the published indicator or MSTI descriptions. Attribute OECD, retain original flags and revisit rights if additional source restrictions emerge. Triadic families select inventions protected in EPO, JPO and USPTO, using inventor residence and first filing date. They do not measure all inventions, commercial success or PCT filings. Preserve fractional counts; see the [OECD counting methodology](https://doi.org/10.1787/443844125004). Recent estimates and time-series breaks remain visible; do not infer a 2024 collapse from absent observations. Cyprus and Malta are not separately requested; use the published EU27_2020 aggregate without adding member totals to it. No interpolation, zero filling or causal interpretation.
