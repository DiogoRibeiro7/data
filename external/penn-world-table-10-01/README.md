# Penn World Table 10.01 (Feenstra, Inklaar and Timmer), as shipped in the CRAN package pwt10 10.01-0

External reference, no bytes stored. Publisher: Groningen Growth and Development Centre, University of Groningen; R packaging by Achim Zeileis (CRAN, mirrored at github.com/cran/pwt10). Source: https://www.rug.nl/ggdc/productivity/pwt/pwt-releases/pwt1001.

PWT 10.01 (January 2023) covers 183 countries, 1950-2019; the release is also on DataverseNL, doi:10.34894/QT5BCC. The consumer reads the R data file data/pwt10.01.rda of package pwt10 10.01-0 from the read-only GitHub mirror of CRAN at one fixed commit, so that a Git commit fixes the bytes, and checks its SHA-256. PWT 11.0 (October 2025, through 2023) supersedes it but has no pinned mirror yet. Variables used: cgdpo, emp, cn, hc (output-side GDP and capital stock at current PPPs, persons engaged, human capital index) by estado-novo-legacy, rgdpna, pop, emp (real GDP at constant national prices, population, persons engaged) by wild-bootstrap-few-treated, and labsh, rgdpna, emp by pay-gap-decomposition, which read the same file through the same contract. Cite Feenstra, Inklaar and Timmer (2015), "The Next Generation of the Penn World Table", American Economic Review 105(10), 3150-3182. No bytes are mirrored here.

## Files the consumer verifies

| File | Bytes | SHA-256 | URL |
| --- | ---: | --- | --- |
| `external/pwt10.01.rda` | 1,357,636 | `6d9e028a69669e1550d6dea48ae8383bf0b629af9467fc826d2ed9ab222ead1a` | https://raw.githubusercontent.com/cran/pwt10/957b298fd706a567af96ccb1663ad68d5e5d07ba/data/pwt10.01.rda |

Consumers: `DiogoRibeiro7/Medium-Blog`, folders `estado-novo-legacy`, `wild-bootstrap-few-treated` and `pay-gap-decomposition` (labour share `labsh`, `rgdpna`, `emp`), all through the contract `data_sources/penn-world-table-10-01.json`.
