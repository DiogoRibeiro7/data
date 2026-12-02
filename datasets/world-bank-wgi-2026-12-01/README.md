# World Bank Worldwide Governance Indicators (five series)

Five exact World Bank API responses retrieved 2026-12-01 with `scripts/acquire_world_bank_wgi.py`, every country and year:

* `raw/wgi_ge_est.json`: government effectiveness, estimate.
* `raw/wgi_ge_se.json`: government effectiveness, standard error of the estimate.
* `raw/wgi_rq_est.json`: regulatory quality, estimate.
* `raw/wgi_rl_est.json`: rule of law, estimate.
* `raw/wgi_cc_est.json`: control of corruption, estimate.

Estimates are on a standard normal scale across all countries (roughly -2.5 to 2.5). They combine surveys and expert assessments and carry sizeable standard errors, which is why the standard error of government effectiveness is kept. Records for territories without an ISO3 code have an empty `countryiso3code`.

Licence CC BY 4.0, attribute the World Bank and the WGI authors.

First consumer: `Medium-Blog/eu-funds-absorption`.
