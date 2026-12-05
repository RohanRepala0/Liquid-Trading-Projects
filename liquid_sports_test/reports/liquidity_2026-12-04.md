# Liquid NBA liquidity audit: 2026-12-04

Generated 2026-12-05 02:33 UTC from 453 book snapshots (Dec 04 19:49–Dec 05 02:30 UTC). Source: Hyperliquid's public `l2Book` for each HIP-4 outcome (the same books Co-Invest's `show_prediction_orderbook` shows; checked on market 54724). Prices in cents per $1 contract. Metric definitions: handoff section 5 (depth and fills count only levels within 3¢ of mid; slippage = average fill minus mid, so it includes half the spread). Paper mode was on; no orders were placed.

## Headline (latest snapshot of each game)

- **15 NBA games** listed with tip in the next 72 hours. Settlement rule on every one: "the full game including overtime" (15). Source: Hyperliquid's public `outcomeMeta`; no Co-Invest tool shows it.
- **Median spread 0.208¢** (Oct 29 baseline: 0.27¢). **Median ask depth within 1¢ $761** (baseline: $917).
- A $1,000 market buy of outcome 0 fills within 3¢ of mid on **7 of 15** games; $2,500 fills on **4 of 15**.

## Per game (latest snapshot)

| Game | Tip (ET) | Hrs to tip | Outcome 0 price | Spread | Ask $ ≤1¢ | Bid $ ≤1¢ | $500 buy | $1,000 buy | $2,500 buy | $1,000 buy, other side | Orders ≤1¢ | Biggest level, share of ask $ ≤3¢ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Atlanta Hawks vs Philadelphia 76ers (54724) | Fri 7:00 PM | 0.1 | ATL 48.4¢ | 0.656¢ | $533 | $10,000 | +0.46¢ | +0.74¢ | +1.61¢ | PHI +0.36¢ | 13 | 82% |
| Dallas Mavericks vs San Antonio Spurs (54725) | Fri 9:30 PM | 0.1 | DAL 25.3¢ | 0.277¢ | $2,936 | $719 | +0.14¢ | +0.27¢ | +0.43¢ | SAS +0.36¢ | 14 | 48% |
| Detroit Pistons vs Boston Celtics (56977) | Sat 7:30 PM | 22.0 | DET 37.6¢ | 0.001¢ | $418 | $679 | only $428 fills | only $428 fills | only $428 fills | BOS +0.20¢ | 16 | 32% |
| Portland Trail Blazers vs Memphis Grizzlies (56978) | Sat 10:00 PM | 24.5 | POR 61.5¢ | 0.005¢ | $1,120 | $628 | +0.07¢ | +0.30¢ | only $1,120 fills | MEM only $401 fills | 14 | 30% |
| Houston Rockets vs Phoenix Suns (56980) | Sun 3:30 PM | 42.0 | HOU 76.9¢ | 2.345¢ | $0 | $0 | only $321 fills | only $321 fills | only $321 fills | PHX only $40 fills | 0 | 100% |
| Utah Jazz vs Milwaukee Bucks (56981) | Sun 5:00 PM | 43.5 | UTA 54.5¢ | 0.126¢ | $952 | $1,053 | +0.16¢ | only $952 fills | only $952 fills | MIL only $999 fills | 19 | 26% |
| New York Knicks vs Washington Wizards (56982) | Sun 6:00 PM | 44.5 | NYK 80.2¢ | 0.083¢ | $3,911 | $1,198 | +0.06¢ | +0.13¢ | +0.18¢ | WAS only $356 fills | 21 | 24% |
| Cleveland Cavaliers vs Orlando Magic (56983) | Sun 6:00 PM | 44.5 | CLE 52.4¢ | 0.002¢ | $1,002 | $779 | +0.07¢ | +0.27¢ | only $1,002 fills | ORL only $836 fills | 20 | 32% |
| Minnesota Timberwolves vs Los Angeles Clippers (56984) | Sun 7:00 PM | 45.5 | MIN 71.7¢ | 0.021¢ | $923 | $553 | +0.25¢ | +0.45¢ | only $1,258 fills | LAC only $239 fills | 11 | 41% |
| Oklahoma City Thunder vs Los Angeles Lakers (56986) | Sun 7:00 PM | 45.5 | OKC 43.5¢ | 0.208¢ | $761 | $754 | +0.32¢ | only $789 fills | only $789 fills | LAL +0.42¢ | 15 | 28% |
| Denver Nuggets vs Sacramento Kings (56987) | Sun 9:00 PM | 47.5 | DEN 83.5¢ | 4.416¢ | $0 | $0 | +2.21¢ | +2.21¢ | +2.37¢ | SAC only $107 fills | 0 | 48% |
| Indiana Pacers vs Miami Heat (58384) | Mon 7:00 PM | 69.5 | IND 45.7¢ | 0.181¢ | $782 | $782 | +0.37¢ | only $892 fills | only $892 fills | MIA only $942 fills | 17 | 20% |
| Toronto Raptors vs Charlotte Hornets (58385) | Mon 7:30 PM | 70.0 | TOR 66.6¢ | 8.798¢ | $0 | $0 | nothing within 3¢ | nothing within 3¢ | nothing within 3¢ | CHA nothing within 3¢ | 0 | – |
| Chicago Bulls vs Brooklyn Nets (58390) | Mon 8:00 PM | 70.5 | CHI 59.2¢ | 0.454¢ | $444 | $502 | +0.65¢ | only $634 fills | only $634 fills | BKN only $352 fills | 9 | 47% |
| New Orleans Pelicans vs Golden State Warriors (58391) | Mon 8:00 PM | 70.5 | NOP 38.6¢ | 6.738¢ | $0 | $0 | nothing within 3¢ | nothing within 3¢ | nothing within 3¢ | GSW nothing within 3¢ | 0 | – |

## By hours to tip (all snapshots so far)

| Hours to tip | Snapshots | Games | Median spread | Median ask $ ≤1¢ | Median bid $ ≤1¢ | Median ask $ ≤3¢ | Median $1,000 buy slippage |
|---|---|---|---|---|---|---|---|
| 48h+ | 91 | 11 | 0.327¢ | $769 | $691 | $1,098 | 0.39¢ |
| 24-48h | 104 | 9 | 0.221¢ | $869 | $694 | $935 | 0.37¢ |
| 6-24h | 10 | 2 | 0.006¢ | $591 | $864 | $1,023 | 0.32¢ |
| 2-6h | 19 | 2 | 0.110¢ | $525 | $884 | $2,738 | 0.80¢ |
| 30m-2h | 8 | 2 | 0.016¢ | $929 | $908 | $4,434 | 0.60¢ |
| under 30m | 4 | 2 | 0.466¢ | $1,441 | $687 | $4,559 | 0.68¢ |

## Checkpoints (ask $ within 1¢ / spread)

| Game | T-24h | T-6h | T-2h | T-30m | T-5m |
|---|---|---|---|---|---|
| Atlanta Hawks vs Philadelphia 76ers | – | – | $459 / 0.02¢ | $468 / 0.86¢ | $533 / 0.66¢ |
| Dallas Mavericks vs San Antonio Spurs | – | $501 / 0.18¢ | $629 / 0.00¢ | $2,349 / 0.12¢ | $2,936 / 0.28¢ |
| Detroit Pistons vs Boston Celtics | $462 / 0.33¢ | – | – | – | – |
| Portland Trail Blazers vs Memphis Grizzlies | $1,120 / 0.01¢ | – | – | – | – |
| Houston Rockets vs Phoenix Suns | – | – | – | – | – |
| Utah Jazz vs Milwaukee Bucks | – | – | – | – | – |
| New York Knicks vs Washington Wizards | – | – | – | – | – |
| Cleveland Cavaliers vs Orlando Magic | – | – | – | – | – |
| Minnesota Timberwolves vs Los Angeles Clippers | – | – | – | – | – |
| Oklahoma City Thunder vs Los Angeles Lakers | – | – | – | – | – |
| Denver Nuggets vs Sacramento Kings | – | – | – | – | – |
| Indiana Pacers vs Miami Heat | – | – | – | – | – |
| Toronto Raptors vs Charlotte Hornets | – | – | – | – | – |
| Chicago Bulls vs Brooklyn Nets | – | – | – | – | – |
| New Orleans Pelicans vs Golden State Warriors | – | – | – | – | – |

A dash means the checkpoint hasn't happened yet or came before the first snapshot. T-5m is the close.

## Comparison markets (latest snapshot)

| Market | Price | Spread | Ask $ ≤1¢ | Bid $ ≤1¢ | $1,000 buy | Hrs to start |
|---|---|---|---|---|---|---|
| NBA champion 2026/2027: Oklahoma City Thunder (11492) | 9.2¢ | 0.241¢ | $205 | $51 | only $534 fills | – |
| NBA champion 2026/2027: San Antonio Spurs (11493) | 25.1¢ | 0.003¢ | $903 | $680 | only $929 fills | – |
| NBA champion 2026/2027: New York Knicks (11494) | 6.6¢ | 0.351¢ | $190 | $137 | only $261 fills | – |
| NBA champion 2026/2027: Philadelphia 76ers (11495) | 10.7¢ | 0.249¢ | $264 | $227 | only $349 fills | – |
| NBA champion 2026/2027: Minnesota Timberwolves (11496) | 8.1¢ | 0.356¢ | $114 | $204 | only $119 fills | – |
| NBA champion 2026/2027: Boston Celtics (11497) | 8.1¢ | 0.187¢ | $182 | $1,703 | only $648 fills | – |
| NBA champion 2026/2027: Miami Heat (11498) | 4.1¢ | 0.401¢ | $93 | $135 | only $93 fills | – |
| NBA champion 2026/2027: Cleveland Cavaliers (11499) | 1.8¢ | 0.228¢ | $30 | $33 | only $30 fills | – |
| NFL: Cleveland Browns vs Cincinnati Bengals (53179) | 24.2¢ | 0.041¢ | $2,827 | $2,723 | +0.14¢ | 40.5 |
| NFL: Chicago Bears vs Jacksonville Jaguars (53180) | 61.0¢ | 0.026¢ | $4,477 | $3,945 | +0.05¢ | 40.5 |
| NFL: New York Giants vs San Francisco 49ers (53181) | 26.9¢ | 0.207¢ | $303 | $774 | only $446 fills | 40.5 |
| NFL: Atlanta Falcons vs Detroit Lions (53183) | 26.8¢ | 0.035¢ | $423 | $5,009 | +1.45¢ | 40.5 |
| NFL: Tampa Bay Buccaneers vs Los Angeles Chargers (53184) | 72.3¢ | 0.024¢ | $9,219 | $3,925 | +0.06¢ | 40.5 |
| NFL: Tennessee Titans vs Washington Commanders (53185) | 34.4¢ | 0.071¢ | $1,440 | $2,190 | +0.10¢ | 40.5 |
| NFL: New Orleans Saints vs Green Bay Packers (53186) | 28.0¢ | 0.037¢ | $842 | $6,920 | +0.55¢ | 40.5 |
| NFL: Arizona Cardinals vs Philadelphia Eagles (53187) | 35.0¢ | 0.036¢ | $1,305 | $2,081 | +0.14¢ | 43.6 |
| NFL: Denver Broncos vs Miami Dolphins (53189) | 91.9¢ | 0.026¢ | $12,954 | $6,574 | +0.36¢ | 43.6 |
| NFL: New England Patriots vs Buffalo Bills (53191) | 19.7¢ | 0.001¢ | $386 | $1,035 | +0.80¢ | 43.9 |
| NFL: Minnesota Vikings vs Carolina Panthers (53194) | 73.5¢ | 0.002¢ | $9,352 | $8,823 | +0.01¢ | 43.9 |
| NFL: Pittsburgh Steelers vs Houston Texans (53196) | 46.0¢ | 0.075¢ | $2,094 | $6,863 | +0.08¢ | 47.8 |
| NFL: Seattle Seahawks vs Dallas Cowboys (53200) | 72.8¢ | 0.144¢ | $697 | $2,100 | +0.57¢ | 71.7 |
| CS2: PGL Major Singapore S3: Nemiga vs Legacy (58758) | 57.7¢ | 0.087¢ | $4,375 | $3,293 | +0.11¢ | 9.9 |
| CS2: PGL Major Singapore S3: Ninjas in Pyjamas vs Vitality (58759) | 20.6¢ | 0.298¢ | $362 | $371 | +0.97¢ | 9.9 |
| CS2: PGL Major Singapore S3: 1win vs MOUZ (58761) | 20.7¢ | 0.366¢ | $349 | $578 | only $554 fills | 12.4 |
| CS2: PGL Major Singapore S3: Natus Vincere vs BETBOOM (58762) | 65.3¢ | 0.395¢ | $1,312 | $1,279 | +0.32¢ | 12.4 |
| CS2: PGL Major Singapore S3: Aurora vs Falcons (58763) | 39.0¢ | 0.025¢ | $2,269 | $3,256 | +0.13¢ | 14.9 |
| CS2: PGL Major Singapore S3: G2 vs Spirit (58767) | 27.1¢ | 0.256¢ | $495 | $769 | only $495 fills | 14.9 |

## By sport and market type (latest snapshot of each market)

| Market type | Books | Median hrs to start | Median spread | Median ask $ ≤1¢ | Median bid $ ≤1¢ | Median ask $ ≤3¢ | Median bid $ ≤3¢ | $1,000 fills both sides | Snapshot |
|---|---|---|---|---|---|---|---|---|---|
| NFL game | 13 | 40 | 0.036¢ | $1,440 | $3,925 | $4,212 | $7,139 | 12 of 13 | Dec 05 01:31Z |
| English Premier League match (each 3-way outcome) | 30 | 20 | 0.141¢ | $1,272 | $2,415 | $1,682 | $2,666 | 24 of 30 | Dec 04 20:09Z |
| CS2 game | 6 | 12 | 0.277¢ | $903 | $1,024 | $1,614 | $1,069 | 3 of 6 | Dec 04 20:07Z |
| NBA game | 15 | 44 | 0.208¢ | $761 | $679 | $952 | $679 | 2 of 15 | Dec 05 02:30Z |
| UEFA Champions League (future) | 6 | – | 0.263¢ | $153 | $263 | $382 | $383 | 0 of 6 | Dec 04 20:08Z |
| NBA champion (future) | 8 | – | 0.245¢ | $186 | $170 | $305 | $327 | 0 of 8 | Dec 05 01:31Z |
| USA National Football League (NFL) (future) | 6 | – | 0.117¢ | $55 | $108 | $59 | $108 | 1 of 6 | Dec 04 20:08Z |
| English Premier League (future) | 6 | – | 0.782¢ | $40 | $71 | $46 | $95 | 1 of 6 | Dec 04 20:08Z |

Futures and soccer outcomes are Yes/No books, so "both sides" means Yes and No. 24h volume per game (Co-Invest `volume_24h`, Dec 4 ~20:12Z): NFL median ~$661k, NBA median ~$58k.

## Against the Oct 29 baseline

| | Oct 29 (5 games, ~7–10 days out) | 2026-12-04 (15 games, latest snapshot) |
|---|---|---|
| Median spread | 0.27¢ | 0.208¢ |
| Median ask $ within 1¢ | $917 | $761 |

## Mirror check (outcome 1 vs outcome 0)

Outcome 1 was pulled 26 times. When it was pulled within 10 s of outcome 0 (15 pulls), 11 showed at least 90% of outcome 0's levels at 100 − price with the same size; with longer gaps the book had moved (15 of 26 overall). Every mismatch inspected on Dec 4 was an order that moved between the two pulls (e.g. 56987's top two asks re-priced by 0.002¢ within 2 s; in 56983 two orders merged at one price). It is one book seen from both sides, so outcome 0 alone describes a game's market.

## Findings logged so far (WS1)

- **Co-Invest search found 9 of the 11 NBA games listed for the next 72 hours. HOU vs PHX (56980) and OKC vs LAL (56986) were not returned by 'NBA', team names, short names or the exact title; 'Lakers' returned three La Liga matches. Both books are live, and show_prediction_orderbook serves 56986 by ID.** Evidence: `data/raw/coinvest/20261204T194500Z_search_prediction_markets_log.md`. Suggested fix: Index every listed HIP-4 game for search, and match team nicknames and abbreviations (LAL, Lakers) before fuzzy matches.
- **Co-Invest's ends_at is the resolution deadline (tip + 90 days), e.g. ATL vs PHI ends_at 2027-03-05T00:00Z for a 2026-12-05T00:00Z tip. No Co-Invest field gives tip time, so 'games tonight' and time-to-tip can't be answered from the tools.** Evidence: `data/raw/hl/20261204T194100Z_outcomeMeta.json (scheduledStart, resolutionDeadline)`. Suggested fix: Return scheduledStart as starts_at and label the deadline resolves_by.
- **Liquid lists every NBA game on the schedule for Fri Dec 4 to Sun Dec 6: 11 of 11 games per CourtAI's slate (2, 2 and 7), each listed 2+ days ahead; Dec 7 games were already listed on Dec 4. In every market the first-listed team (outcome 0) is the home team.** Evidence: `data/raw/courtai/20261204T195800Z_get_slate_summary.md; data/raw/hl/20261204T194100Z_outcomeMeta.json`. Suggested fix: None needed for coverage. Label home/away in titles ('PHI @ ATL') so users don't have to infer it from order.
- **NFL game books are deeper and busier than NBA at the same horizon (~2 days out, one snapshot each). Median $ within 3c of mid: NFL ask $4,219 / bid $6,958 vs NBA ask $1,497 / bid $928. A $1,000 buy fills within 3c on both sides in 12 of 13 NFL games vs 3 of 11 NBA games. Median 24h volume per game: NFL ~$661k vs NBA ~$58k (Co-Invest volume_24h).** Evidence: `data/raw/hl/20261204T200709Z_sweep_compare_sports.jsonl; data/raw/coinvest/20261204T194500Z_search_prediction_markets_log.md`. Suggested fix: Recruit NBA market makers for the 1-3 days before tip; NFL shows the depth this venue can carry.
- **Liquid's HIP-4 catalog on Dec 4 (323 outcomes): sports game winners (15 NBA, 13 NFL, 6 CS2), 23 European soccer 3-way matches, 4 season futures (NBA, NFL, EPL, UCL), about 150 crypto/stock price markets, and one Fed rate decision. No awards (MVP returns nothing), no player props, no politics or culture markets.** Evidence: `data/raw/hl/20261204T194908Z_outcomeMeta.json.gz; data/raw/coinvest/20261204T194500Z_search_prediction_markets_log.md`. Suggested fix: Awards and player props are natural next sports listings; player props match the usage-model work.
- **Liquid already lists Sunday Dec 6's 7 NBA games; the engine's sportsbook feed (SportsGameOdds) had no odds for any of them at 20:27Z Friday. For a while Liquid's books exist with no benchmark beside them.** Evidence: `edge_engine/reports/slate_2026-12-04_3d.md`. Suggested fix: Cards for those games say 'no benchmark yet' and abstain, rather than show Liquid's price alone.

### Corrections

- 2026-12-04T20:15:00Z: RETRACTION of the 19:50Z finding 'search returned at most 10 groups': an NFL search at 20:12Z returned 14 groups with limit 25. The NBA query returned 10 because only 10 NBA groups are indexed; the two missing games are an index gap, not a result cap.

