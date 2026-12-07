# PNNL hourly wind and solar profiles for every EIA 2020 plant in the CONUS

The Pacific Northwest National Laboratory simulated hourly output of every wind and solar plant in EIA-860 2020 with
the WRF model driven by ERA5, so each weather year from 1980 to 2019 is applied to the same fleet. The historical
archive of version 1.2.0 holds 1,395 wind plants (118.4 GW) and 4,026 solar plants (48.1 GW, with bias-corrected
files).

- Source: [Zenodo record 16414713](https://zenodo.org/records/16414713),
  [doi:10.5281/zenodo.16414713](https://doi.org/10.5281/zenodo.16414713).
- Described in Campbell, Bracken, Underwood and Voisin (2024), *Scientific Data* 11,
  [doi:10.1038/s41597-024-03894-w](https://doi.org/10.1038/s41597-024-03894-w).
- Hours are hour ending, UTC. Each year has 8,760 hours, so the last day of a leap year is incomplete.

## Rights

CC0 1.0. The bytes are not mirrored only because the archive is 3.1 GB.

## Consumer contracts

- `Medium-Blog/wind-solar-droughts`: capacity-weighted capacity factors of the EIA-930 regions.
- `Medium-Blog/wind-solar-elcc`: capacity-weighted capacity factors of the ERCOT balancing authority, as weather
  years for a reliability model.

Each consumer pins the archive by URL, size and SHA-256 in its contract.
