# Fortune 500 lists, 1955-2019 (cmusam/fortune500)

Fortune magazine's annual lists of the 500 largest US companies by revenue, one CSV file per list year with the columns `rank`, `company`, `revenue ($ millions)` and `profit ($ millions)`, as compiled by the GitHub user cmusam in [cmusam/fortune500](https://github.com/cmusam/fortune500).

## Pinned identity

| Field | Value |
| --- | --- |
| Repository | `cmusam/fortune500` |
| Commit | `29ef4c3e10c60eea841f98fdd3c1fac4f597842c` (5 December 2019) |
| `csv/fortune500-1960.csv` | 14,802 bytes, SHA-256 `b7835c35f5bcab2bdd551bbdbfd22505fb759123e363ad21c85a610a55d6562c` |
| `csv/fortune500-1961.csv` | 14,867 bytes, SHA-256 `2f3a03647e36173df2a8ee94fc256fc52fb7d4c0a0a31ad214c08322c5d3b828` |
| `csv/fortune500-1964.csv` | 14,800 bytes, SHA-256 `c516e7db66544982a561bbe513e914eeeb80fea308db87578a5234fe5a17225f` |
| `csv/fortune500-1968.csv` | 14,792 bytes, SHA-256 `95cd9429814ea3820537ed4e6fbf226106483d4c0a2e5671d31620d538c1e614` |
| `csv/fortune500-1971.csv` | 14,768 bytes, SHA-256 `1b1c1e9b8bb40bb74ca82932162312d38d661935431ce8054280815428b77388` |
| `csv/fortune500-1976.csv` | 14,980 bytes, SHA-256 `3d1869067b99804eea6e57ee4440066c6c8515c3e7b9e3dd106f8dcbfa14bf0b` |
| `csv/fortune500-1977.csv` | 14,999 bytes, SHA-256 `a788364ea2193ce1d482ce4e373e8ddb6d99b98955d9ac0603a9029d4e48f412` |
| `csv/fortune500-1978.csv` | 15,062 bytes, SHA-256 `f98119e48c3b3fa50876c9d7cc80247c6f6cd69d12831c2f8b1a2fad5dfeb434` |
| `csv/fortune500-1979.csv` | 15,147 bytes, SHA-256 `a000a034893d2d7bbb38cf38f8cd1ce43e0992e98799914a8ab65ff7d8953ba3` |
| `csv/fortune500-1996.csv` | 16,030 bytes, SHA-256 `e5593d778692b22f7c8b29445a2d989c4ddfa7c8f113f6a128c6368c1d1cc8ef` |
| `csv/fortune500-1999.csv` | 16,082 bytes, SHA-256 `3a757f9dbd9f105d91296e0ebf254c153beb19dffa467bdb77743a55cf1548ea` |
| `csv/fortune500-2002.csv` | 16,288 bytes, SHA-256 `c73b04235d3749a2b624cb2c684cf680cba04367602e12352ecc95ed8dd8b52c` |
| `csv/fortune500-2006.csv` | 16,394 bytes, SHA-256 `34a2b7d0eb9b7c98fe5eb9ed1a7a67b34ffdefe24a2c04c37eb85c637dff8662` |
| `csv/fortune500-2007.csv` | 15,795 bytes, SHA-256 `1ac5d32922bbeae644349235020d02f9d1a7767a05bfc06b077aba524c594f6e` |
| `csv/fortune500-2009.csv` | 16,320 bytes, SHA-256 `f8f5441ad642f09e9b157eeef77f73430f7e7385c996d8c03b7a059ea7e4dd53` |
| `csv/fortune500-2010.csv` | 16,624 bytes, SHA-256 `e162ba41082aa0f71b2b8a7e4158c00885f40c775e695151460b382b96273578` |
| `csv/fortune500-2011.csv` | 16,701 bytes, SHA-256 `a06697bf0215410863efa6055b1193e66a0acf02ee27ff9efbd2ddf7695ca309` |
| `csv/fortune500-2012.csv` | 16,474 bytes, SHA-256 `24d1a6d1ffe9d56731c746495bb4dd2a79c4d9d9468fc07819325964d30b43ac` |
| `csv/fortune500-2017.csv` | 15,347 bytes, SHA-256 `782b063341c2b7e371e1aa8dc2c24e00c58816e40f99ed8a7232b47ea792b3ca` |
| `csv/fortune500-2018.csv` | 17,487 bytes, SHA-256 `6cc095fc02900ff7546b471a4d657cefb32d651fd0ba75fd50d47668e568ce0a` |
| `csv/fortune500-2019.csv` | 16,499 bytes, SHA-256 `d0399ef720dbb9f46d3ff1e7131586afcf5f9c4341dcf312cc385912ed74159d` |

Only the list years a consumer reads are pinned; add others from the same commit as needed.

## Licence

The repository has no licence file and the lists are Fortune's. No bytes are mirrored in this registry. Cite Fortune.

## Coverage notes

* The list of year Y ranks companies by the revenue of fiscal year Y-1.
* Lists before 1995 ranked industrial companies only; service companies (retailers, internet services) were added in 1995. A firm missing from a list is smaller than the 500th company only if it was in scope that year.
* Names are partly normalised to later names: Philip Morris is "Altria Group", Adolph Coors is "Molson Coors Brewing", Exxon is "Exxon Mobil". IBM is "Intl. Business Machines" before 2008, "International Business Machines" from 2008 and "IBM" from 2015.
* The 2019 file has 499 rows.

## Consumers

- `medium-blog/pioneer-follower-survival`: `DiogoRibeiro7/Medium-Blog`, folder `pioneer-follower-survival`, fetched and checked by `fetch.py`; it compares the revenue of an entrant and the leader of its category in the entry year.
