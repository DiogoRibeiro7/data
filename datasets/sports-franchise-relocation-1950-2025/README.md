# Franchise relocations and anti-relocation guardrails, 1950-2025

Author compilation comparing how often a top-tier team changes metropolitan area in the
five North American major leagues and in European top-division football, and the structural
features that explain the gap.

## Why this dataset

`DiogoRibeiro7/Medium-Blog` (folder `franchise-relocation`) needs these three files to
reproduce its numbers exactly: a relocation rate (events divided by franchise-seasons), a
guardrail index, and a stylized relocation-surplus model. The bytes are an author compilation
under CC BY 4.0, so a stored snapshot already settles redistribution.

## Files

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `raw/relocations.csv` | 2,750 | `3c3d67bd11a9987d5778ed60b7f08f78bb8ce5c2375da93c791ae507345c7efc` |
| `raw/league_sizes.csv` | 1,236 | `30ffc233cd2c245412fe4c69624bf6141e9de93d81358b1bb76625b2badb024d` |
| `raw/guardrails.csv` | 462 | `e4261028856e345281ea6fed71f5d6ace548685dc7d609a86ac06993a5767645` |

## What counts as a relocation

A franchise moving its home games to a different metropolitan area, 1950 on, in a top tier.
Included: the 55 North American major-league moves in the Wikipedia relocation record, and the
one professional city move in European top-division football in the window (Wimbledon to Milton
Keynes, 2003), flagged because the club was in the second tier at the time. Excluded: temporary
moves while a stadium is rebuilt; mergers; and phoenix refoundings. The Browns/Ravens split
(1996) and the Coyotes/Utah deactivation (2024) are counted as relocations but carry a note,
because the leagues treat them as something more complicated.

## Guardrails

Six structural features that work against relocation, each scored 0/1:

- `promotion_relegation`: an open pyramid, so a club's top-tier place is earned each season, not owned.
- `no_territorial_monopoly`: no exclusive protected territory sold with a franchise.
- `no_closed_membership`: the league is open, not a fixed set of franchises.
- `local_licensing`: the governing body ties a club's licence and place to its locality.
- `fan_member_ownership`: members or a 50+1 rule give supporters a veto over a move.
- `identity_tied_to_place`: the club's name and history are bound, legally or culturally, to its town.

The companion's guardrail index is the row sum (0-6). US leagues score 0; European countries 5-6.

## Notes for users

- `league_sizes.csv` is approximate at segment ends; the relocation rate is not sensitive to it.
- European relocations are counted at the top-flight level, which is why the Wimbledon row (second
  tier) does not add to the European rate.
- Classifications in `guardrails.csv` are the author's; a reader who scores a feature differently
  can re-run the companion and see the index change.

## Licence

CC BY 4.0.
