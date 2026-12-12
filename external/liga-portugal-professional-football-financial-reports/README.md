# Portuguese professional football financial reporting

## Source inventory and coverage

- [Liga Portugal official publications](https://www.ligaportugal.pt/press-releases/281/futebol-em-numeros): season reviews,
  activity and accounts reports, and yearbooks.
- [2024/25 professional football yearbook](https://www.ligaportugal.pt/press-releases/366/anuario-do-futebol-profissional-2024-25), released on
  10 April 2026, prepared by Liga Portugal. [Official release notice](https://www.ligaportugal.pt/news/27443/futebol-profissional-atinge-maximos-historicos-em-2024-25).
- [2023/24 Liga Portugal/EY yearbook](https://www.ey.com/content/dam/ey-unified-site/ey-com/pt-pt/newsroom/2025/03/document/ey_anuarioligaportugal2023_24_af.pdf):
  candidate earlier source; inspect the original pages before extraction.
- Candidate 2024/25 individual financial statements:
  [Benfica SAD](https://media.slbenfica.pt/-/media/BenficaDP/Images/Instituicao/SAD/prestacao-de-contas/anuais/Relatorio_Benfica_SAD_24_25),
  [Vitória SC SAD](https://vitoriasc.pt/wp-content/uploads/2025/10/ReC_SAD.pdf),
  [Rio Ave SAD](https://rioavefc.pt/wp-content/uploads/2026/02/Relatorio-e-Contas-RA-SAD-24.25_PUBLIC-merged.pdf).
  Verify complete source bytes, page numbers, fiscal boundaries and availability.
  At initial review the latter two PDFs could not be retrieved in full. See the [12 December evidence capture](evidence-2026-12-12.md) for updated page-level verification, additional sources and selected facts.

The [RTP/Lusa report of 10 April 2026](https://www.rtp.pt/noticias/futebol-nacional/futebol-profissional-contribuiu-com-956-me-e-pagou-288-me-de-impostos-em-202425_d1732805) reports, citing the
2024/25 yearbook, EUR 1,059m in first-division revenues, EUR 189m in
domestic audiovisual rights, EUR 374m in player transactions/loans,
and EUR 206m in participation in competitions. These are rounded secondary
reported aggregates and a discovery cross-check, not an independently
validated extraction or a complete category decomposition. Retrieve
the original tables and notes before committing a numerical dataset.
Separate the Liga Portugal legal entity, top division, second division
and broader football industry. Turnover, gains on player trading,
tax payments, value added and GDP contribution are not interchangeable.

## Planned data

Target: 2016/17–2025/26, prioritising the common fully reported 2024/25
accounting year, and extend to 2025/26 where accounts exist. Build a
club-season-accounting-entity-measure panel. Do not assume complete coverage.

Keep original label, source URL, page/note reference, reporting and fiscal
dates, restated versus original amounts, currency/units, consolidation
scope and comparability flags for:

- Domestic audiovisual rights; distinguish bundled club channels and
  advertising arrangements from league rights where disclosed.
- Match revenue, ordinary ticket sales, season tickets, hospitality,
  membership fees and other admission-related items.
- Sponsorship, commercial revenue, merchandise and other operating revenue.
- UEFA and other competition receipts, player transfer proceeds and net
  accounting gains, solidarity/training compensation and league distributions.
- Operating costs, fiscal measures, and any actual counterparty-specific
  transfers, with consolidation and intra-sector double-counting checks.

Use annual reports to measure the revenue structure of individual clubs.
These data do not generally identify which visiting club generated
which matchday receipts, what portion of rights income is attributable to
a particular visitor, or the marginal loss from removing a club.

## Status

External source reference only; no source PDF bytes or canonical financial panel are committed. A small selected factual observation register is retained for review. The registry has a separate [fixture-level financial returns
record](../liga-portugal-match-financial-returns/README.md).
Use exact primary sources and approved reuse terms before canonical storage
or commercial publication. Do not invent missing amounts or attribute
all non-Big-Three revenue to a single club.
