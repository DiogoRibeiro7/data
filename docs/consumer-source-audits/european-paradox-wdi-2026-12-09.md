# European Paradox WDI candidate review

Reviewed 9 December 2026: [acquisition run 48364098918](https://github.com/DiogoRibeiro7/data/actions/runs/48364098918), artifact 16313722384. Manifest SHA-256 `4bc99eb7479958c5d8d12f3139dbd3e1cf5e6807fba3b23cc27ecfc17cf479c1`. Every one of the twelve file checksums and sizes matched; recomputed coverage from the observations matched the manifest. All six series use WDI source 2 release 2026-11-11.

| Indicator | Observed | Null |
| --- | ---: | ---: |
| [NY.GDP.MKTP.PP.KD](https://data.worldbank.org/indicator/NY.GDP.MKTP.PP.KD) | 992 | 0 |
| [NE.CON.PRVT.PP.KD](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/NE.CON.PRVT.PP.KD) | 984 | 8 |
| [SL.EMP.TOTL.SP.ZS](https://data.worldbank.org/indicator/SL.EMP.TOTL.SP.ZS) | 992 | 0 |
| [SP.POP.0014.TO.ZS](https://data.worldbank.org/indicator/SP.POP.0014.TO.ZS) | 992 | 0 |
| [SI.POV.GINI](https://data.worldbank.org/indicator/SI.POV.GINI) | 740 | 252 |
| [SP.DYN.LE00.IN](https://data.worldbank.org/indicator/SP.DYN.LE00.IN) | 960 | 32 |

The linked indicator records specify CC BY 4.0. Original metadata identifies ICP, Eurostat, OECD, IMF, ILO, UN Population Division, national statistical offices and Poverty and Inequality Platform (including LIS-based inputs), as applicable. Preserve those attributions and the [World Bank dataset terms](https://www.worldbank.org/ext/en/legal/terms-conditions/datasets), including exceptions for separately restricted third-party data. The review concerns published WDI series, not redistribution rights for underlying microdata.

No re-download, modification, imputation or new vintage is authorised by this review. The original candidate manifest retains its pre-review status. This review supplies separate promotion evidence. Household consumption is not median income or actual individual consumption; inequality is survey-based, with no EU aggregate and potentially different welfare concepts. No empirical conclusion follows from coverage alone.

Dispatch the existing registration workflow from main with profile `european-paradox`. It must locate the exact reviewed artifact, verify its manifest and every raw file, preserve bytes, regenerate registry records and validate before pushing a review branch, never main.
