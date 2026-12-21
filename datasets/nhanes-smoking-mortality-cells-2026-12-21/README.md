# US NHANES 1999-2018 adults linked to deaths through 2019: person-year cells by smoking status (aggregate counts)

Deaths and person-time of US adults by smoking status at the interview and the covariates that confound it, for survival models that contrast hazard ratios with causal effects. Sources: the National Health and Nutrition Examination Survey (NHANES) 1999-2000 to 2017-2018 and the National Center for Health Statistics' [2019 public-use linked mortality files](https://www.cdc.gov/nchs/data-linkage/mortality-public.htm), US federal works used under the [NCHS data use agreement](https://www.cdc.gov/nchs/policy/data-user-agreement.html).

The 40 source files are pinned in
[`external/nchs-nhanes-linked-mortality/capture-2026-12-21`](../../external/nchs-nhanes-linked-mortality/capture-2026-12-21/inventory.json)
and are not stored here. [`scripts/aggregate_nhanes_smoking_mortality.py`](../../scripts/aggregate_nhanes_smoking_mortality.py)
builds the files, and [`build-nhanes-smoking-mortality.yml`](../../.github/workflows/build-nhanes-smoking-mortality.yml)
rebuilds them from the pinned files and fails unless the content matches.

No row per person is stored. Each row of the source files describes one participant, and the cells below are the sufficient statistics of piecewise-exponential and life-table models with these covariates.

## Definitions

- Universe: participants aged 20 and over at the interview (`RIDAGEYR`), eligible for mortality follow-up (`ELIGSTAT` 1) and with a known smoking status.
- Smoking status: never (`SMQ020` 2, fewer than 100 cigarettes in life), former (`SMQ020` 1, `SMQ040` 3) and current (`SMQ020` 1, `SMQ040` 1 or 2, every day or some days).
- Covariates at the interview: five-year age band (20-24 to 75-79, then 80+), sex, race and Hispanic origin (`RIDRETH1`: hispanic, non-hispanic-white, non-hispanic-black, other), education (`DMDEDUC2`: less-than-high-school, high-school, some-college, college-graduate, unknown), ratio of family income to poverty (`INDFMPIR`: below-1.3, 1.3-3.5, 3.5-plus, unknown) and prior disease (yes if ever told of congestive heart failure, coronary heart disease, a heart attack, a stroke, emphysema or cancer, `MCQ160B`, `C`, `E`, `F`, `G` and `MCQ220`, no if all were answered no, otherwise unknown).
- Follow-up: months from the interview to death or 31 December 2019 (`PERMTH_INT`). Year k covers months 12k to 12(k + 1), so a person followed for m months contributes to years 0 to (m - 1) // 12. Causes: `UCOD_LEADING` 001 heart disease, 002 cancer, 003 chronic lower respiratory disease.
- Weights: the pooled 1999-2018 interview weight, `WTINT4YR` x 2/10 for 1999-2002 and `WTINT2YR` x 1/10 for 2003-2018, each rounded to 0.0001 before scaling and summed exactly. The weighted persons in year 0 add up to 216.5 million adults.

## Contents

- 101,316 participants in the ten cycles, 55,081 aged 20 and over. 136 were not eligible for follow-up and 71 had no smoking status, leaving 54,874 adults: 29,892 never, 13,567 former and 11,415 current smokers.
- 9,166 deaths (2,394 from heart disease, 2,005 from cancer and 483 from chronic lower respiratory disease) in 6,329,948 person-months, with up to 21 years of follow-up for the 1999-2000 cycle and up to 3 for 2017-2018.
- 6,981 occupied baseline cells and 96,050 cell-years. 1,926 baseline cells hold a single person.

## Files

- `derived/person_years.csv.gz`: smoking, age_band, sex, race_ethnicity, education, income_poverty, prior_disease, year, persons, deaths, deaths_heart, deaths_cancer, deaths_respiratory, person_months, weighted_persons, weighted_deaths, weighted_person_months.
- `derived/nhanes_smoking_mortality_profile.json`: parameters, per-cycle files, variables found, records read and kept with the reasons for leaving persons out, and totals.

## Use notes

- Persons leaving follow-up alive in year k of a cell (censored at the end of 2019) are persons in year k minus deaths in year k minus persons in year k + 1, and the same holds for the weighted sums.
- Censoring is administrative: it depends on the survey cycle, which is not a cell variable. Later cycles contribute only to the first years of follow-up.
- The cells keep neither the survey strata nor the primary sampling units, so design-based standard errors cannot be computed from them. NCHS perturbed follow-up time or cause of death for some records of the public-use mortality files, but not vital status.
- Prior disease is measured at the interview and can be a consequence of smoking, so it is a mediator for some questions and a confounder for others.
