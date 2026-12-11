# World Bank WDI: PPP conversion factors, exchange rates and population by age

Nine World Development Indicators for the 20 European markets and the United States in the UBS Global Wealth Report 2026 tables, 2009 to 2025.

- Source: [World Bank WDI API v2](https://api.worldbank.org/v2/), source 2: PPP conversion factor for GDP (`PA.NUS.PPP`) and for private consumption (`PA.NUS.PRVT.PP`), official exchange rate, period average (`PA.NUS.FCRF`), and total, female, male, 0-14 and 15-19 population (`SP.POP.TOTL`, `SP.POP.TOTL.FE.IN`, `SP.POP.TOTL.MA.IN`, `SP.POP.0014.TO`, `SP.POP.1519.FE.5Y`, `SP.POP.1519.MA.5Y`).
- Snapshot: `datasets/world-bank-wdi-wealth-ranking-conversions-2026-12-11`.

## Rights

World Bank WDI, CC BY 4.0, subject to data-provider exceptions. Cite the World Bank, World Development Indicators.

## Data notes

- PPP factors are in national currency per international dollar. Values for 2022 onwards are extrapolations from the 2021 ICP round.
- The exchange rate is a period average in national currency per US dollar; euro members report euro per dollar.
- Adults aged 20 and over (the UBS population base) are total population minus 0-14 minus 15-19, the 15-19 count rebuilt from the female and male shares.

## Consumer contracts

- `medium-research-lab/wealth-ranking-choices`: converts UBS and OECD wealth figures between market exchange rates and PPP, and between adults and persons.
