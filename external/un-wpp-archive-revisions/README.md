# UN World Population Prospects: archived 1992 to 2002 Revisions

Source: United Nations, Department of Economic and Social Affairs, Population Division,
World Population Prospects, <https://population.un.org/wpp/>. The files are on its Downloads page,
<https://population.un.org/wpp/downloads?folder=Archive&group=Standard%20Projections>, which answers a direct request with HTTP 404
although it is a page of the site's application (see `metadata.yaml`).

Licence: [CC BY 3.0 IGO](https://creativecommons.org/licenses/by/3.0/igo/).

Used to score UN population projections of 1992 to 2002 against later estimates. The exact zips are requested in `acquisitions/` and stored by the acquisition workflow.

The superseded revisions as the Population Division serves them, one zip per revision: Excel files for 1992, 1994 and 1996 (no CSV is published) and CSV files for 1998, 2000 and 2002 (no Excel zip is published for 1998). Each holds the estimates from 1950 and the projection variants printed at the time, so a forecast can be compared with later estimates using only what was known at its own date. The 2004, 2006 and 2008 archives are above the registry's review size (about 49 MB each) and are not mirrored. File names and country lists change from one revision to the next. Shell access to population.un.org is refused from some environments, so the snapshot is acquired in GitHub Actions.
