# Domestic transactions in Portuguese professional football

This external evidence register supports the study of economic interdependence among clubs. It measures **documented transaction channels**, not the economic value of a counterfactual league without any particular club. Related sources: [club financial reporting](../liga-portugal-professional-football-financial-reports/README.md), [audiovisual rights](../portugal-football-audiovisual-contract-disclosures/README.md).

## 2024/25 pilot

[observations.csv](observations.csv) contains ten observations across six transactions. This is a deliberately small, non-random proof of concept, not a census or league-wide comparison. All clubs are Portuguese; the reports include transactions outside this scope that are not recorded here.

| Transaction (direction of sporting rights) | Reported observation | Source |
|---|---|---|
| Braga → Benfica: Bruma | EUR 6,500,000 gross disposal; EUR 2,231,584 accounting gain | [Braga 2024/25 accounts, p. 132](https://scbraga.pt/wp-content/uploads/2025/10/RC-SAD-24-25.pdf#page=132), visually checked |
| Famalicão → FC Porto: Francisco Moura | EUR 5,000,000 gross price for 90% economic rights; EUR 4,656,000 capitalization after discount | [Porto H1 2024/25, p. 53](https://files.app.fcporto.pt/docs/5dbabe913ecc4a86fb2dd02cf8750069.pdf#page=53), visually checked |
| Francisco Moura onward transfer, third-party participation | Braga recorded income from a 50% share of the gain; individual amount unallocated | [Braga 2024/25, p. 35](https://scbraga.pt/wp-content/uploads/2025/10/RC-SAD-24-25.pdf#page=35), visually checked |
| Vitória SC → Benfica: Manu Silva | EUR 12,707,000 buyer investment including other costs and contingent consideration; Vitória retains 20% of future gain | [Benfica 2024/25, p. 142](https://media.slbenfica.pt/-/media/BenficaDP/Images/Instituicao/SAD/prestacao-de-contas/anuais/20251001-relatorio-contas-24-25#page=142), text only pending visual validation |
| Vitória SC → Sporting: Rui Borges and staff | EUR 4,100,000 acquisition as reported in comparative data | [Sporting H1 2025/26, PDF p. 76](https://docs.publicnow.com/viewDoc?filename=12078%5CEXT%5C3D2250AC78146EFB02139AA8EEFFD42EF30C2132_68E3BF5A97388D897CB3F7EDCF11FAABF7FB9994.PDF#page=76), issuer filing mirror, text only; [Vitória's own 2024/25 report, p. 9](https://vitoriasc.pt/wp-content/uploads/2025/10/ReC_SAD.pdf#page=9) confirms compensation without a figure in that passage |
| FC Porto → Braga: Fran Navarro loan; Estoril → Braga: Rafik Guitane loan | Named in Braga's loan expense disclosure; individual amounts not isolated | [Braga 2024/25, p. 49](https://scbraga.pt/wp-content/uploads/2025/10/RC-SAD-24-25.pdf#page=49), visually checked |

The direction above describes sporting rights, not payment direction. The third-party example shows that a single deal can benefit more than two clubs, without involving Benfica. The loan disclosures also show smaller or non-Big-Three clubs can acquire rights from larger clubs.

## Data contract

- `event_id` identifies an economic event (not a unique row). The unique observation key is event, reporter, and measure. Keep related observations linked rather than adding them together.
- `season_start` is the first calendar year of the sporting season; the source reporting period may differ. `acquirer_club_id` and `transferor_club_id` identify sporting-rights counterparties, not necessarily every actual payer or payee. `beneficiary_club_id` identifies the named beneficiary of the reported measure or contractual interest, **not proof of net cash receipt**. Blank means not assigned.
- `reported_eur` is the source-specific monetary measure in euros. `reported_precision_eur` records the source's presentation unit (not statistical uncertainty). `reported_percentage` applies only to share-of-gain measures, not to gross transfer value. Blank is unknown/not applicable, never zero.
- Gross disposal/acquisition amounts are before deductions; a capitalization value is a purchaser accounting measure and may include other charges, discounting and contingencies. A disposal gain is a seller accounting outcome. None is automatically cash received.
- `source_url`, `pdf_page` (one-based PDF page) and `verification` identify the evidence. `issuer_page_visual_verified` means the cited page was rendered and reviewed. `issuer_text_pending_visual` means only the text extraction was read. `issuer_mirror_text_pending_visual` means a mirror of the issuer filing was consulted, not the issuer-hosted original. Use primary issuer pages for final numerical claims; exclude both provisional categories from verified-only totals.
- See [Sporting's issuer annual-account index](https://backoffice.sporting.pt/pt/node/31266) for original-document discovery. Neither document byte hashes nor reuse rights are established. No report files or market-value estimates are included.

## Interpretation and expansion

Compare the same transaction definitions over the same seasons. Collect all qualifying transactions for all clubs and reconcile overlaps in buying and selling accounts. Collect loan fees, contingent amounts when realized, solidarity, training compensation, sell-on proceeds and coaching compensation separately. Record coverage and denominators before comparing aggregate net or gross amounts. Avoid treating missing transaction values as zeros; also avoid counting both a gross transfer and a portion redistributed to a third club as independent new money.

A club's transfer spend is not necessarily the wealth it creates. Domestic transfers may redistribute resources in the league, while transactions with foreign counterparties may bring resources into or out of the domestic boundary. Player development, investment and sporting performance are distinct inputs. League GDP/value added, audiovisual demand and incremental match-day receipts require separate measurements. Do not rank the three largest clubs from this selected evidence or infer their marginal causal contribution.

## Status

External reference only; not a canonical dataset. Source-rights review, complete source retrieval, byte fingerprints and broader coverage remain outstanding.
