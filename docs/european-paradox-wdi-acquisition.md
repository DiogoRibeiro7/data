# European Paradox: WDI candidate acquisition

This is a candidate acquisition for a downstream comparative research study,
not a new canonical dataset. Reuse the existing WDI population and GDP per
employed person snapshots where their definitions and source release match.
The missing named indicator files were not present in the registry inventory
review on 9 December 2026. Preserve upstream metadata, complete raw pages,
SHA-256 identities, nulls and coverage; do not overwrite existing vintages.

| Indicator | Purpose |
| --- | --- |
| [NY.GDP.MKTP.PP.KD](https://data.worldbank.org/indicator/NY.GDP.MKTP.PP.KD) | Total real GDP in constant 2021 international dollars |
| [NE.CON.PRVT.PP.KD](https://data.worldbank.org/indicator/NE.CON.PRVT.PP.KD) | Household and NPISH final consumption in constant PPP units |
| [SL.EMP.TOTL.SP.ZS](https://data.worldbank.org/indicator/SL.EMP.TOTL.SP.ZS) | Employment rate ages 15+, ILO modelled estimate |
| [SP.POP.0014.TO.ZS](https://data.worldbank.org/indicator/SP.POP.0014.TO.ZS) | Population ages 0–14, percent |
| [SI.POV.GINI](https://data.worldbank.org/indicator/SI.POV.GINI) | Survey-based Gini; review income versus consumption concepts |
| [SP.DYN.LE00.IN](https://data.worldbank.org/indicator/SP.DYN.LE00.IN) | Life expectancy at birth |

The profile requests fixed EU-27 members, the published EU aggregate,
US, China, UK and Japan, 1995–2025. It retains the existing GDP-resilience
profile as the default. Candidate metadata reports the actual WDI release
for every series and whether it matches the previously recorded
2026-11-11 source-2 vintage. If it differs, review cross-vintage compatibility
before any derived measure. A source-date match alone is not proof of
identical statistical definitions.

The employment rate uses population ages 15+, not total population. The
age share supports a separately labelled approximate all-resident
employment ratio. Do not force a GDP productivity identity across
incompatible employment sources. Household consumption is not actual
individual consumption or median disposable income. Gini observations
are sparse survey results and must not be pooled by averaging national
Ginis. Harmonised median income and hours worked remain separate
feasibility questions.

Run the existing workflow **Acquire WDI GDP resilience candidate** with
profile `european-paradox`, or run from the registry root:

    python scripts/acquire_wdi_gdp_resilience.py --profile european-paradox --output wdi-candidate

Review the resulting `wdi-european-paradox-candidate` artifact, including
indicator-level redistribution terms and original-provider attribution,
before registering exact bytes and generating the canonical catalogue.
Do not promote a candidate merely because the download succeeds.
