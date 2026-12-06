# Liquid NBA liquidity audit: 2026-12-05

Generated 2026-12-06 00:34 UTC from 904 book snapshots (Dec 04 19:49–Dec 06 00:34 UTC). Source: Hyperliquid's public `l2Book` for each HIP-4 outcome (the same books Co-Invest's `show_prediction_orderbook` shows; checked on market 54724). Prices in cents per $1 contract. Metric definitions: handoff section 5 (depth and fills count only levels within 3¢ of mid; slippage = average fill minus mid, so it includes half the spread). Paper mode was on; no orders were placed.

## Headline (latest snapshot of each game)

- **15 NBA games** listed with tip in the next 72 hours. Settlement rule on every one: "the full game including overtime" (15). Source: Hyperliquid's public `outcomeMeta`; no Co-Invest tool shows it.
- **Median spread 0.656¢** (Oct 29 baseline: 0.27¢). **Median ask depth within 1¢ $593** (baseline: $917).
- A $1,000 market buy of outcome 0 fills within 3¢ of mid on **8 of 15** games; $2,500 fills on **5 of 15**.

## Per game (latest snapshot)

| Game | Tip (ET) | Hrs to tip | Outcome 0 price | Spread | Ask $ ≤1¢ | Bid $ ≤1¢ | $500 buy | $1,000 buy | $2,500 buy | $1,000 buy, other side | Orders ≤1¢ | Biggest level, share of ask $ ≤3¢ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Atlanta Hawks vs Philadelphia 76ers (54724) | Fri 7:00 PM | 0.1 | ATL 48.4¢ | 0.656¢ | $533 | $10,000 | +0.46¢ | +0.74¢ | +1.61¢ | other side +0.36¢ | 13 | 82% |
| Dallas Mavericks vs San Antonio Spurs (54725) | Fri 9:30 PM | 0.1 | DAL 25.3¢ | 0.277¢ | $2,936 | $719 | +0.14¢ | +0.27¢ | +0.43¢ | other side +0.36¢ | 14 | 48% |
| Detroit Pistons vs Boston Celtics (56977) | Sat 7:30 PM | 0.1 | DET 36.3¢ | 0.625¢ | $240 | $5,241 | +0.87¢ | +1.65¢ | +2.30¢ | BOS +0.38¢ | 12 | 83% |
| Portland Trail Blazers vs Memphis Grizzlies (56978) | Sat 10:00 PM | 2.4 | POR 60.0¢ | 0.001¢ | $3,761 | $3,807 | +0.03¢ | +0.15¢ | +0.30¢ | MEM +0.21¢ | 38 | 66% |
| Houston Rockets vs Phoenix Suns (56980) | Sun 3:30 PM | 19.9 | HOU 77.6¢ | 3.435¢ | $0 | $0 | only $176 fills | only $176 fills | only $176 fills | PHX only $64 fills | 0 | 32% |
| Utah Jazz vs Milwaukee Bucks (56981) | Sun 5:00 PM | 21.4 | UTA 58.3¢ | 1.223¢ | $519 | $312 | +0.66¢ | only $738 fills | only $738 fills | MIL only $335 fills | 7 | 39% |
| New York Knicks vs Washington Wizards (56982) | Sun 6:00 PM | 22.4 | NYK 81.5¢ | 0.108¢ | $4,088 | $1,830 | +0.11¢ | +0.13¢ | +0.29¢ | WAS only $440 fills | 21 | 20% |
| Cleveland Cavaliers vs Orlando Magic (56983) | Sun 6:00 PM | 22.4 | CLE 52.9¢ | 0.113¢ | $779 | $603 | +0.33¢ | only $972 fills | only $972 fills | ORL only $674 fills | 15 | 30% |
| Minnesota Timberwolves vs Los Angeles Clippers (56984) | Sun 7:00 PM | 23.4 | MIN 72.9¢ | 1.342¢ | $731 | $572 | +0.67¢ | +0.82¢ | only $1,255 fills | LAC only $295 fills | 8 | 48% |
| Oklahoma City Thunder vs Los Angeles Lakers (56986) | Sun 7:00 PM | 23.4 | OKC 44.6¢ | 0.727¢ | $361 | $825 | only $389 fills | only $389 fills | only $389 fills | LAL +0.50¢ | 13 | 42% |
| Denver Nuggets vs Sacramento Kings (56987) | Sun 9:00 PM | 25.4 | DEN 86.9¢ | 1.720¢ | $1,561 | $870 | +0.86¢ | +0.86¢ | only $2,182 fills | SAC only $219 fills | 6 | 64% |
| Indiana Pacers vs Miami Heat (58384) | Mon 7:00 PM | 47.4 | IND 46.2¢ | 0.556¢ | $593 | $562 | +0.41¢ | only $593 fills | only $593 fills | MIA only $858 fills | 13 | 29% |
| Toronto Raptors vs Charlotte Hornets (58385) | Mon 7:30 PM | 47.9 | TOR 67.4¢ | 0.719¢ | $1,049 | $788 | +0.36¢ | +0.41¢ | only $1,361 fills | CHA only $391 fills | 13 | 31% |
| Chicago Bulls vs Brooklyn Nets (58390) | Mon 8:00 PM | 48.4 | CHI 59.8¢ | 2.045¢ | $0 | $0 | +1.17¢ | only $629 fills | only $629 fills | BKN only $415 fills | 0 | 49% |
| New Orleans Pelicans vs Golden State Warriors (58391) | Mon 8:00 PM | 48.4 | NOP 37.1¢ | 0.084¢ | $485 | $744 | only $485 fills | only $485 fills | only $485 fills | GSW +0.24¢ | 15 | 25% |

## By hours to tip (all snapshots so far)

| Hours to tip | Snapshots | Games | Median spread | Median ask $ ≤1¢ | Median bid $ ≤1¢ | Median ask $ ≤3¢ | Median $1,000 buy slippage |
|---|---|---|---|---|---|---|---|
| 48h+ | 164 | 11 | 0.332¢ | $604 | $583 | $729 | 0.47¢ |
| 24-48h | 207 | 11 | 0.383¢ | $890 | $714 | $1,003 | 0.44¢ |
| 6-24h | 64 | 9 | 0.229¢ | $713 | $589 | $949 | 0.59¢ |
| 2-6h | 41 | 4 | 0.025¢ | $844 | $960 | $3,552 | 0.60¢ |
| 30m-2h | 12 | 3 | 0.016¢ | $1,639 | $908 | $3,467 | 0.49¢ |
| under 30m | 6 | 3 | 0.451¢ | $1,441 | $687 | $3,622 | 0.69¢ |

## Checkpoints (ask $ within 1¢ / spread)

| Game | T-24h | T-6h | T-2h | T-30m | T-5m |
|---|---|---|---|---|---|
| Atlanta Hawks vs Philadelphia 76ers | – | – | $459 / 0.02¢ | $468 / 0.86¢ | $533 / 0.66¢ |
| Dallas Mavericks vs San Antonio Spurs | – | $501 / 0.18¢ | $629 / 0.00¢ | $2,349 / 0.12¢ | $2,936 / 0.28¢ |
| Detroit Pistons vs Boston Celtics | $462 / 0.33¢ | $1,996 / 0.00¢ | $3,452 / 0.01¢ | $2,865 / 0.03¢ | $240 / 0.62¢ |
| Portland Trail Blazers vs Memphis Grizzlies | $1,253 / 0.07¢ | $2,670 / 0.02¢ | – | – | – |
| Houston Rockets vs Phoenix Suns | $0 / 5.70¢ | – | – | – | – |
| Utah Jazz vs Milwaukee Bucks | $565 / 0.38¢ | – | – | – | – |
| New York Knicks vs Washington Wizards | $1,490 / 1.74¢ | – | – | – | – |
| Cleveland Cavaliers vs Orlando Magic | $682 / 0.21¢ | – | – | – | – |
| Minnesota Timberwolves vs Los Angeles Clippers | $852 / 1.38¢ | – | – | – | – |
| Oklahoma City Thunder vs Los Angeles Lakers | $187 / 0.10¢ | – | – | – | – |
| Denver Nuggets vs Sacramento Kings | – | – | – | – | – |
| Indiana Pacers vs Miami Heat | – | – | – | – | – |
| Toronto Raptors vs Charlotte Hornets | – | – | – | – | – |
| Chicago Bulls vs Brooklyn Nets | – | – | – | – | – |
| New Orleans Pelicans vs Golden State Warriors | – | – | – | – | – |

A dash means the checkpoint hasn't happened yet or came before the first snapshot. T-5m is the close.

## Comparison markets (latest snapshot)

| Market | Price | Spread | Ask $ ≤1¢ | Bid $ ≤1¢ | $1,000 buy | Hrs to start |
|---|---|---|---|---|---|---|
| NBA champion 2026/2027: Oklahoma City Thunder (11492) | 9.0¢ | 0.035¢ | $157 | $68 | only $574 fills | – |
| NBA champion 2026/2027: San Antonio Spurs (11493) | 24.3¢ | 0.044¢ | $780 | $1,198 | only $982 fills | – |
| NBA champion 2026/2027: New York Knicks (11494) | 5.9¢ | 0.001¢ | $204 | $220 | only $231 fills | – |
| NBA champion 2026/2027: Philadelphia 76ers (11495) | 10.6¢ | 0.181¢ | $254 | $470 | only $338 fills | – |
| NBA champion 2026/2027: Minnesota Timberwolves (11496) | 8.3¢ | 0.409¢ | $117 | $226 | only $178 fills | – |
| NBA champion 2026/2027: Boston Celtics (11497) | 8.1¢ | 0.191¢ | $186 | $1,760 | only $646 fills | – |
| NBA champion 2026/2027: Miami Heat (11498) | 3.9¢ | 0.401¢ | $63 | $132 | only $90 fills | – |
| NBA champion 2026/2027: Cleveland Cavaliers (11499) | 1.8¢ | 0.223¢ | $30 | $33 | only $30 fills | – |
| NFL: Cleveland Browns vs Cincinnati Bengals (53179) | 24.6¢ | 0.042¢ | $3,974 | $3,942 | +0.10¢ | 17.4 |
| NFL: Chicago Bears vs Jacksonville Jaguars (53180) | 61.1¢ | 0.018¢ | $6,994 | $6,242 | +0.07¢ | 17.4 |
| NFL: New York Giants vs San Francisco 49ers (53181) | 24.4¢ | 0.001¢ | $1,341 | $3,441 | +0.14¢ | 17.4 |
| NFL: Atlanta Falcons vs Detroit Lions (53183) | 26.7¢ | 0.001¢ | $1,201 | $8,309 | +0.21¢ | 17.4 |
| NFL: Tampa Bay Buccaneers vs Los Angeles Chargers (53184) | 71.6¢ | 0.022¢ | $8,348 | $3,460 | +0.07¢ | 17.4 |
| NFL: Tennessee Titans vs Washington Commanders (53185) | 34.9¢ | 0.002¢ | $2,629 | $8,426 | +0.22¢ | 17.4 |
| NFL: New Orleans Saints vs Green Bay Packers (53186) | 28.1¢ | 0.084¢ | $1,732 | $8,811 | +0.16¢ | 17.4 |
| NFL: Arizona Cardinals vs Philadelphia Eagles (53187) | 34.9¢ | 0.275¢ | $2,431 | $2,120 | +0.24¢ | 20.5 |
| NFL: Denver Broncos vs Miami Dolphins (53189) | 92.2¢ | 0.025¢ | $5,551 | $2,948 | +0.05¢ | 20.5 |
| NFL: New England Patriots vs Buffalo Bills (53191) | 20.4¢ | 0.001¢ | $1,571 | $3,270 | +0.18¢ | 20.8 |
| NFL: Minnesota Vikings vs Carolina Panthers (53194) | 73.8¢ | 0.075¢ | $12,021 | $11,764 | +0.07¢ | 20.8 |
| NFL: Pittsburgh Steelers vs Houston Texans (53196) | 46.0¢ | 0.009¢ | $4,036 | $9,509 | +0.06¢ | 24.8 |
| NFL: Seattle Seahawks vs Dallas Cowboys (53200) | 73.2¢ | 0.019¢ | $15,283 | $4,087 | +0.04¢ | 48.7 |
| CS2: PGL Major Singapore S3: Nemiga vs Legacy (58758) | 57.7¢ | 0.087¢ | $4,375 | $3,293 | +0.11¢ | 9.9 |
| CS2: PGL Major Singapore S3: Ninjas in Pyjamas vs Vitality (58759) | 20.6¢ | 0.298¢ | $362 | $371 | +0.97¢ | 9.9 |
| CS2: PGL Major Singapore S3: 1win vs MOUZ (58761) | 20.7¢ | 0.366¢ | $349 | $578 | only $554 fills | 12.4 |
| CS2: PGL Major Singapore S3: Natus Vincere vs BETBOOM (58762) | 65.3¢ | 0.395¢ | $1,312 | $1,279 | +0.32¢ | 12.4 |
| CS2: PGL Major Singapore S3: Aurora vs Falcons (58763) | 39.0¢ | 0.025¢ | $2,269 | $3,256 | +0.13¢ | 14.9 |
| CS2: PGL Major Singapore S3: G2 vs Spirit (58767) | 27.1¢ | 0.256¢ | $495 | $769 | only $495 fills | 14.9 |

## By sport and market type (latest snapshot of each market)

| Market type | Books | Median hrs to start | Median spread | Median ask $ ≤1¢ | Median bid $ ≤1¢ | Median ask $ ≤3¢ | Median bid $ ≤3¢ | $1,000 fills both sides | Snapshot |
|---|---|---|---|---|---|---|---|---|---|
| NFL game | 13 | 17 | 0.019¢ | $3,974 | $4,087 | $5,487 | $9,064 | 12 of 13 | Dec 06 00:34Z |
| English Premier League match (each 3-way outcome) | 30 | 20 | 0.141¢ | $1,272 | $2,415 | $1,682 | $2,666 | 24 of 30 | Dec 04 20:09Z |
| CS2 game | 6 | 12 | 0.277¢ | $903 | $1,024 | $1,614 | $1,069 | 3 of 6 | Dec 04 20:07Z |
| NBA game | 15 | 22 | 0.656¢ | $593 | $744 | $1,255 | $861 | 4 of 15 | Dec 06 00:33Z |
| UEFA Champions League (future) | 6 | – | 0.263¢ | $153 | $263 | $382 | $383 | 0 of 6 | Dec 04 20:08Z |
| NBA champion (future) | 8 | – | 0.186¢ | $171 | $223 | $285 | $369 | 0 of 8 | Dec 06 00:33Z |
| USA National Football League (NFL) (future) | 6 | – | 0.117¢ | $55 | $108 | $59 | $108 | 1 of 6 | Dec 04 20:08Z |
| English Premier League (future) | 6 | – | 0.782¢ | $40 | $71 | $46 | $95 | 1 of 6 | Dec 04 20:08Z |

Futures and soccer outcomes are Yes/No books, so "both sides" means Yes and No. 24h volume per game (Co-Invest `volume_24h`, Dec 4 ~20:12Z): NFL median ~$661k, NBA median ~$58k.

## Against the Oct 29 baseline

| | Oct 29 (5 games, ~7–10 days out) | 2026-12-05 (15 games, latest snapshot) |
|---|---|---|
| Median spread | 0.27¢ | 0.656¢ |
| Median ask $ within 1¢ | $917 | $593 |

## Mirror check (outcome 1 vs outcome 0)

Outcome 1 was pulled 26 times. When it was pulled within 10 s of outcome 0 (15 pulls), 11 showed at least 90% of outcome 0's levels at 100 − price with the same size; with longer gaps the book had moved (15 of 26 overall). Every mismatch inspected on Dec 4 was an order that moved between the two pulls (e.g. 56987's top two asks re-priced by 0.002¢ within 2 s; in 56983 two orders merged at one price). It is one book seen from both sides, so outcome 0 alone describes a game's market.

## Findings logged so far (WS1)

- **Co-Invest search found 9 of the 11 NBA games listed for the next 72 hours. HOU vs PHX (56980) and OKC vs LAL (56986) were not returned by 'NBA', team names, short names or the exact title; 'Lakers' returned three La Liga matches. Both books are live, and show_prediction_orderbook serves 56986 by ID.** Evidence: `data/raw/coinvest/20261204T194500Z_search_prediction_markets_log.md`. Suggested fix: Index every listed HIP-4 game for search, and match team nicknames and abbreviations (LAL, Lakers) before fuzzy matches.
- **Co-Invest's ends_at is the resolution deadline (tip + 90 days), e.g. ATL vs PHI ends_at 2027-03-05T00:00Z for a 2026-12-05T00:00Z tip. No Co-Invest field gives tip time, so 'games tonight' and time-to-tip can't be answered from the tools.** Evidence: `data/raw/hl/20261204T194100Z_outcomeMeta.json (scheduledStart, resolutionDeadline)`. Suggested fix: Return scheduledStart as starts_at and label the deadline resolves_by.
- **Liquid lists every NBA game on the schedule for Fri Dec 4 to Sun Dec 6: 11 of 11 games per CourtAI's slate (2, 2 and 7), each listed 2+ days ahead; Dec 7 games were already listed on Dec 4. In every market the first-listed team (outcome 0) is the home team.** Evidence: `data/raw/courtai/20261204T195800Z_get_slate_summary.md; data/raw/hl/20261204T194100Z_outcomeMeta.json`. Suggested fix: None needed for coverage. Label home/away in titles ('PHI @ ATL') so users don't have to infer it from order.
- **NFL game books are deeper and busier than NBA at the same horizon (~2 days out, one snapshot each). Median $ within 3c of mid: NFL ask $4,219 / bid $6,958 vs NBA ask $1,497 / bid $928. A $1,000 buy fills within 3c on both sides in 12 of 13 NFL games vs 3 of 11 NBA games. Median 24h volume per game: NFL ~$661k vs NBA ~$58k (Co-Invest volume_24h).** Evidence: `data/raw/hl/20261204T200709Z_sweep_compare_sports.jsonl; data/raw/coinvest/20261204T194500Z_search_prediction_markets_log.md`. Suggested fix: Recruit NBA market makers for the 1-3 days before tip; NFL shows the depth this venue can carry.
- **Liquid's HIP-4 catalog on Dec 4 (323 outcomes): sports game winners (15 NBA, 13 NFL, 6 CS2), 23 European soccer 3-way matches, 4 season futures (NBA, NFL, EPL, UCL), about 150 crypto/stock price markets, and one Fed rate decision. No awards (MVP returns nothing), no player props, no politics or culture markets.** Evidence: `data/raw/hl/20261204T194908Z_outcomeMeta.json.gz; data/raw/coinvest/20261204T194500Z_search_prediction_markets_log.md`. Suggested fix: Awards and player props are natural next sports listings; player props match the usage-model work.
- **Liquid already lists Sunday Dec 6's 7 NBA games; the engine's sportsbook feed (SportsGameOdds) had no odds for any of them at 20:27Z Friday. For a while Liquid's books exist with no benchmark beside them.** Evidence: `edge_engine/reports/slate_2026-12-04_3d.md`. Suggested fix: Cards for those games say 'no benchmark yet' and abstain, rather than show Liquid's price alone.
- **Friday's two NBA games, depth into tip: SAS@DAL's ask within 1c of mid grew from $629 at T-2h to $2,349 at T-30m and $2,936 at T-5m (4.7x), while PHI@ATL stayed flat ($459, $468, $533). Across all snapshots the median ask within 3c rose from $1,098 (48h+) to $4,559 (under 30m), but spreads widened in the last 30 minutes (median 0.47c vs 0.02c at 30m-2h; ATL 0.02c at T-2h to 0.86c at T-30m), so a $1,000 buy cost more near tip (median slippage 0.68c vs 0.39c at 48h+). Only 2 games reach the last windows: treat as a first read, not a pattern.** Evidence: `liquid_sports_test/reports/liquidity_2026-12-04.md`. Suggested fix: Depth arrives late and unevenly by game: the engine's $250 ticket passed the depth gate on DAL at T-30m (11% of $2,349) but would fail on ATL (53% of $468). Keep checking depth per card rather than assuming it; re-test the T-2h vs T-30m execution window on Saturday's and Sunday's games before drawing a rule.

### Corrections

- 2026-12-04T20:15:00Z: RETRACTION of the 19:50Z finding 'search returned at most 10 groups': an NFL search at 20:12Z returned 14 groups with limit 25. The NBA query returned 10 because only 10 NBA groups are indexed; the two missing games are an index gap, not a result cap.

