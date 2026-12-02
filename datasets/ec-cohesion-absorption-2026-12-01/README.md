# European Commission cohesion open data: how fast EU funds were paid and spent

Six exact CSV responses retrieved 2026-12-01 from the [Cohesion Open Data Platform](https://cohesiondata.ec.europa.eu/) with `scripts/acquire_ec_cohesion_absorption.py`:

* `raw/kk86-ceun_payments_2007_2013.csv`: annual EU payments by member state and fund, 2007-2013 programmes (advances, interim and final payments). Countries by name.
* `raw/aqhg-azqx_programmes_2007_2013.csv`: 2007-2013 programmes, initially planned and net planned EU amounts, decommitments and payments at closure. Cross-border programmes under `CB`.
* `raw/gayr-92qh_payments_2014_2020.csv`: 2014-2020 programmes by fund, category of region and year, cumulative payments and planned EU amount.
* `raw/pbbz-hmfu_payments_2021_2027.csv`: 2021-2027 programmes by fund, category of region and year, cumulative payments and planned EU amount. The last year is the year to date.
* `raw/99js-gm52_planned_selected_spent_2014_2020.csv`: grouped query, planned amounts, total cost of selected projects and eligible expenditure declared, by member state, fund and year.
* `raw/3git-md5z_planned_selected_spent_2021_2027.csv`: the same for 2021-2027 by reporting cycle (`tod_cycle`, YYYYMM), intervention-field rows only, so that amounts are not counted once per categorisation dimension.

Greece is `GR` in the 2007-2013 and 2014-2020 views and `EL` in the 2021-2027 ones. Payments to countries under a financial assistance programme were topped up by 10 percentage points of co-financing from 2010-2011 (Regulation (EU) No 1311/2011), which raises their 2007-2013 payment rates. The manifest keeps each view's name, last update time and column definitions. The view metadata itself is not stored because it names the staff who maintain the views.

Reuse under the Commission's reuse policy (Decision 2011/833/EU), with attribution.

First consumer: `Medium-Blog/eu-funds-absorption`.
