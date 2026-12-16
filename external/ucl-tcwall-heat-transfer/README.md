# UCL TCWall: measured heat flux and temperature

Marincioni, V., and Altamirano, H. (2016). Measurement of heat flux and
temperature on a solid wall in an environmental chamber. [UCL Discovery](https://discovery.ucl.ac.uk/id/eprint/1527422/).

The source contains 864 consecutive five-minute measurements from 20–23 April
2012. Columns are `Q_in`, `Q_out` (W/m²), `T_int` and `T_ext` (°C), with a
timestamp column. The CSV includes a units row and an aggregation-label row
following the header. Internal wall temperatures and fluxes are not measured
in this table.

## Verified source identity

- [Authoritative CSV](https://discovery.ucl.ac.uk/id/eprint/1527422/1/DataTCWall.csv)
- Retrieved 2026-12-16.
- Size: 37,139 bytes.
- SHA-256: `a67d15d293d6b3f9bea229fe83e8d379ae6c9503516a8411149d9cdfb6e0538c`
- Measurement period: 2012-04-20 16:45 to 2012-04-23 16:40, as recorded.

This is a fixed observation period, not an annually updated release.

## Intended research use

The planned neural-stencil heat-transfer study in
[medium-research-lab](https://github.com/DiogoRibeiro7/medium-research-lab)
will compare a conservative learned flux law with classical heat-transfer
models. Conditional predictions use recorded boundary temperatures; neither
internal states nor independent weather forecasts are supplied. Register the
consumer only once its verified input contract is implemented.

## Licence and redistribution

The source is publicly accessible; a CSV-specific redistribution licence
has not been established. No raw bytes are committed or mirrored in this
registry. This record does not authorise republication of source data.
Follow applicable published terms before storage or reuse. Use an offline
verified input for research execution rather than runtime downloads.

Associated publication: Gori, V., Marincioni, V., Biddulph, P., and Elwell,
C. A. (2017). Inferring the thermal resistance and effective thermal mass
distribution of a wall from in situ measurements to characterise heat
transfer at both the interior and exterior surfaces. Energy and Buildings,
135, 398–409. [DOI](https://doi.org/10.1016/j.enbuild.2016.10.043).
