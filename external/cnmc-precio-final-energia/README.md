# CNMC, precio final de la energía (Spain)

The Spanish markets and competition commission publishes the average final price of electricity in the Spanish market by component: day-ahead market, intraday market, technical constraints, system operator processes, capacity payments and, from 15 June 2022 to the end of 2023, the cost of the adjustment mechanism of Real Decreto-ley 10/2022 (the Iberian gas price cap). It also published the hourly unit cost of that mechanism borne by demand that was not exempt from it.

- Source: [cnmc.es/estadistica/precios-mercado-2022](https://cnmc.es/estadistica/precios-mercado-2022) and [precios-mercado-2023](https://cnmc.es/estadistica/precios-mercado-2023): `Definitivos_2022.zip`, `Definitivos_2023.zip` and the two files `coste unitario del mecanismo de ajuste soportado por la energía no exenta C2`.

## Rights

Spanish public sector information. The CNMC website states no specific reuse licence for these files, so the bytes are not stored here and consumers download them from the CNMC. Cite the CNMC.

## Data notes

- `Definitivos_YYYY.zip` nests one zip per month (`C5_YYYYMM.zip`), each with hourly (`PFMHORAS`), daily (`PFMDIASM`) and monthly (`PFMMESES`) files for all purchasing units (`TOD`) and by supply type (`COM`, `LIB`, `DEM`), and an annual file. The column "Liquidación otros conceptos (Mecanismo ajuste)" is the adjustment cost spread over all demand.
- The non-exempt cost is higher per MWh than the cost spread over all demand, because exempt energy did not pay it.
- Text files are Latin-1 with semicolons or tabs and a decimal comma.

## Consumer contracts

- `Medium-Blog/iberian-exception-prices`: the monthly cost of the adjustment mechanism per MWh of Spanish demand, added to the day-ahead price.
