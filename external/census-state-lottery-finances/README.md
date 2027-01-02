# State-administered lottery funds: United States

The US Census Bureau's [Annual Survey of State Government Finances table
GS00STATEFIN02](https://data.census.gov/table/GOVSSTATEFINTIMESERIES.GS00STATEFIN02)
covers fiscal years 2012–2024, national and state governments. Census lists
the [downloadable ZIP](https://www2.census.gov/programs-surveys/state/data/GS00STATEFIN02.zip)
in its [official directory](https://www2.census.gov/programs-surveys/state/data/).
The archive's exact bytes were verified in capture run 53223086531; see
[identity.json](capture-2027-01-02/identity.json). The layout and coverage
remain subject to schema inspection.

## Intended use

For the proposed lottery-regressivity research, compare nominal ticket sales,
prizes, administrative expenses, and proceeds for government purposes by
state and year. Calculate the aggregate payout share and the gross retention
share, and keep government proceeds distinct. Use national totals for national
accounting; avoid double counting totals plus states. Document unavailable (N), inapplicable (X), and zero or rounded-to-zero (Z)
symbols as defined in the source; do not silently conflate them. Do not assign
a state fiscal observation to a household or infer who actually purchased
tickets. Census [published summary](https://www.census.gov/library/stories/2026/04/state-lottery-ticket-sales-soar.html)
covers 2008–2024 in nominal dollars; the 2012–2024 downloadable timeseries must
be validated separately. Do not treat nominal growth as real growth.

Public-domain federal source; cite the Census Bureau. A reviewed acquisition contract selects the exact small public ZIP, with
revised bytes disallowed. The source-inspection workflow independently
audits its tabular layout and documentation. Canonical promotion uses the
registry's ordinary acquisition workflow and review process. No scientific
consumer pin is asserted until the downstream implementation is verified.
