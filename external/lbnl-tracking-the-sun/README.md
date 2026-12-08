# Tracking the Sun public data file (Lawrence Berkeley National Laboratory)

Berkeley Lab collects project-level data on grid-connected photovoltaic systems from state agencies and utilities that run incentive programmes, renewable-credit registries or interconnection processes. The public data file of 28 July 2026 lists 3,995,665 systems installed from 1998 to 2025: rooftop systems of any size and ground-mounted systems up to 7 MW DC, with 94 columns (installation date, capacity, installed price, customer segment, ownership, location, equipment).

- Source: [trackingthesun.lbl.gov](https://trackingthesun.lbl.gov/). The 2026 user guide links the file through `https://bit.ly/trackingthesun2026`, a shared Google Drive file; the pin is that file's direct download.
- Report: G. Barbose, N. Darghouth et al., *Tracking the Sun*, Berkeley Lab, annual editions.

## Rights

CC BY 4.0, as stated for the Tracking the Sun dataset on the [Open Energy Data Initiative](https://data.openei.org/submissions/3). Attribution: Lawrence Berkeley National Laboratory, Tracking the Sun.

## Data notes

- The public file leaves out data supplied under confidentiality agreements. Residential systems (segments RES, RES_SF and RES_MF, 3,872,115 rows) come from 27 states, and California alone has 2,208,964. A state's series follows its data providers: Massachusetts falls to 398 residential systems in 2024 and 47 in 2025, and 11,662 of the 14,555 Florida systems come from one municipal utility (Orlando Utilities Commission).
- Missing values are coded `-1`. Zip codes are written as decimals (`95648.0`), so leading zeros are lost.
- The zip is compressed with Deflate64, which Python's `zipfile` cannot read; Info-ZIP `unzip` can.
- `trackingthesun.lbl.gov` answers GitHub's runners with HTTP 403. The Drive file downloads in seconds.
- The zip (252.3 MB) is too large for this repository. A private copy is kept in R2 through `private-backups/lbnl-tracking-the-sun.json`.

## Consumer contracts

- `Medium-Blog/rooftop-solar-diffusion`: installation date, state, zip code, segment, capacity and price of every system, for diffusion models of residential rooftop solar.
