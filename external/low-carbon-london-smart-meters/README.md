# Low Carbon London smart-meter readings (UK Power Networks, London Datastore)

Low Carbon London was UK Power Networks' trial programme of 2011 to 2014, funded through Ofgem's Low Carbon Networks Fund. Its smart-meter sample recorded the electricity use of 5,566 London households every half hour from November 2011 to February 2014. In 2013, 1,123 of them were on a dynamic time-of-use tariff supplied by EDF Energy, with High, Low or Normal prices announced a day ahead; the others stayed on a flat rate.

- Source: [London Datastore, SmartMeter Energy Consumption Data in London Households](https://data.london.gov.uk/dataset/smartmeter-energy-use-data-in-london-households): `LCL-FullData.zip` (the readings) and `Tariffs.xlsx` (the 2013 price schedule).
- Trial design and data guide: J. Schofield et al., *Low Carbon London project: Data from the dynamic time-of-use electricity pricing trial, 2013*, UK Data Service SN 7857 (a restricted release with survey answers), and J. Schofield, PhD thesis, Imperial College London, 2015.

## Rights

CC BY 4.0. Attribution: UK Power Networks, Low Carbon London.

## Data notes

- The tariff group was not randomised: households opted in to the dynamic tariff from the same pool of EDF Energy customers, with payments for joining and staying and a guarantee against paying more. The timing of the supply-following price events was randomised over 2013; the constraint-management events were placed on network peaks.
- Time stamps are on a half-hour grid, with a few readings at other times. 5,560 readings are Null.
- The provider replaced both files on 21 October 2025. The current readings file has four columns and no ACORN group.
- The archive (801.7 MB, Deflate64) is too large for this repository. A private copy is kept in R2 through `private-backups/low-carbon-london-smart-meters.json`. The price schedule is stored in `datasets/low-carbon-london-dtou-price-schedule-2013-2026-12-07/`.

## Consumer contracts

- `Medium-Blog/dynamic-pricing-london`: all readings and the 2013 price schedule, for the effect of the dynamic tariff and of its price events.
