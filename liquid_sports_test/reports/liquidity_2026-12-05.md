# Liquid NBA liquidity audit: 2026-12-05

Generated 2026-12-06 03:04 UTC from 1019 book snapshots (Dec 04 19:49–Dec 06 03:01 UTC). Source: Hyperliquid's public `l2Book` for each HIP-4 outcome (the same books Co-Invest's `show_prediction_orderbook` shows; checked on market 54724). Prices in cents per $1 contract. Metric definitions: handoff section 5 (depth and fills count only levels within 3¢ of mid; slippage = average fill minus mid, so it includes half the spread). Paper mode was on; no orders were placed.

## Headline (latest snapshot of each game)

- **15 NBA games** listed with tip in the next 72 hours. Settlement rule on every one: "the full game including overtime" (15). Source: Hyperliquid's public `outcomeMeta`; no Co-Invest tool shows it.
- **Median spread 0.248¢** (Oct 29 baseline: 0.27¢). **Median ask depth within 1¢ $812** (baseline: $917).
- A $1,000 market buy of outcome 0 fills within 3¢ of mid on **10 of 15** games; $2,500 fills on **5 of 15**.

## Per game (latest snapshot)

| Game | Tip (ET) | Hrs to tip | Outcome 0 price | Spread | Ask $ ≤1¢ | Bid $ ≤1¢ | $500 buy | $1,000 buy | $2,500 buy | $1,000 buy, other side | Orders ≤1¢ | Biggest level, share of ask $ ≤3¢ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Atlanta Hawks vs Philadelphia 76ers (54724) | Fri 7:00 PM | 0.1 | ATL 48.4¢ | 0.656¢ | $533 | $10,000 | +0.46¢ | +0.74¢ | +1.61¢ | other side +0.36¢ | 13 | 82% |
| Dallas Mavericks vs San Antonio Spurs (54725) | Fri 9:30 PM | 0.1 | DAL 25.3¢ | 0.277¢ | $2,936 | $719 | +0.14¢ | +0.27¢ | +0.43¢ | other side +0.36¢ | 14 | 48% |
| Detroit Pistons vs Boston Celtics (56977) | Sat 7:30 PM | 0.1 | DET 36.3¢ | 0.625¢ | $240 | $5,241 | +0.87¢ | +1.65¢ | +2.30¢ | BOS +0.38¢ | 12 | 83% |
| Portland Trail Blazers vs Memphis Grizzlies (56978) | Sat 10:00 PM | 0.1 | POR 59.3¢ | 0.696¢ | $2,595 | $769 | +0.35¢ | +0.35¢ | +0.59¢ | MEM +0.87¢ | 16 | 69% |
| Houston Rockets vs Phoenix Suns (56980) | Sun 3:30 PM | 17.5 | HOU 78.5¢ | 0.006¢ | $2,309 | $590 | +0.19¢ | +0.27¢ | only $2,455 fills | PHX only $653 fills | 17 | 30% |
| Utah Jazz vs Milwaukee Bucks (56981) | Sun 5:00 PM | 19.0 | UTA 57.9¢ | 0.001¢ | $395 | $1,203 | +0.25¢ | only $917 fills | only $917 fills | MIL only $880 fills | 18 | 31% |
| New York Knicks vs Washington Wizards (56982) | Sun 6:00 PM | 20.0 | NYK 81.5¢ | 0.001¢ | $4,359 | $1,463 | +0.00¢ | +0.02¢ | +0.16¢ | WAS only $349 fills | 25 | 19% |
| Cleveland Cavaliers vs Orlando Magic (56983) | Sun 6:00 PM | 20.0 | CLE 53.8¢ | 0.001¢ | $1,803 | $1,767 | +0.07¢ | +0.15¢ | only $1,863 fills | ORL +0.25¢ | 31 | 17% |
| Minnesota Timberwolves vs Los Angeles Clippers (56984) | Sun 7:00 PM | 21.0 | MIN 72.9¢ | 0.227¢ | $766 | $888 | +0.11¢ | +0.58¢ | only $1,760 fills | LAC only $832 fills | 10 | 34% |
| Oklahoma City Thunder vs Los Angeles Lakers (56986) | Sun 7:00 PM | 21.0 | OKC 44.6¢ | 0.248¢ | $1,152 | $1,403 | +0.36¢ | +0.47¢ | only $1,180 fills | LAL +0.30¢ | 22 | 46% |
| Denver Nuggets vs Sacramento Kings (56987) | Sun 9:00 PM | 23.0 | DEN 87.1¢ | 0.160¢ | $1,471 | $2,825 | +0.09¢ | +0.10¢ | only $2,221 fills | SAC only $668 fills | 16 | 31% |
| Indiana Pacers vs Miami Heat (58384) | Mon 7:00 PM | 45.0 | IND 45.9¢ | 0.007¢ | $371 | $653 | only $371 fills | only $371 fills | only $371 fills | MIA only $938 fills | 16 | 29% |
| Toronto Raptors vs Charlotte Hornets (58385) | Mon 7:30 PM | 45.5 | TOR 67.3¢ | 0.560¢ | $812 | $585 | +0.28¢ | only $812 fills | only $812 fills | CHA only $311 fills | 8 | 51% |
| Chicago Bulls vs Brooklyn Nets (58390) | Mon 8:00 PM | 46.0 | CHI 58.7¢ | 1.940¢ | $386 | $230 | +1.09¢ | only $574 fills | only $574 fills | BKN only $300 fills | 5 | 59% |
| New Orleans Pelicans vs Golden State Warriors (58391) | Mon 8:00 PM | 46.0 | NOP 37.4¢ | 0.349¢ | $627 | $1,019 | +0.28¢ | only $651 fills | only $651 fills | GSW +0.37¢ | 16 | 21% |

## By hours to tip (all snapshots so far)

| Hours to tip | Snapshots | Games | Median spread | Median ask $ ≤1¢ | Median bid $ ≤1¢ | Median ask $ ≤3¢ | Median $1,000 buy slippage |
|---|---|---|---|---|---|---|---|
| 48h+ | 164 | 11 | 0.332¢ | $604 | $583 | $729 | 0.47¢ |
| 24-48h | 233 | 13 | 0.388¢ | $858 | $668 | $963 | 0.45¢ |
| 6-24h | 104 | 10 | 0.281¢ | $702 | $664 | $972 | 0.60¢ |
| 2-6h | 41 | 4 | 0.025¢ | $844 | $960 | $3,552 | 0.60¢ |
| 30m-2h | 15 | 4 | 0.022¢ | $981 | $977 | $3,632 | 0.49¢ |
| under 30m | 9 | 4 | 0.277¢ | $1,423 | $769 | $5,617 | 0.64¢ |

## Checkpoints (ask $ within 1¢ / spread)

| Game | T-24h | T-6h | T-2h | T-30m | T-5m |
|---|---|---|---|---|---|
| Atlanta Hawks vs Philadelphia 76ers | – | – | $459 / 0.02¢ | $468 / 0.86¢ | $533 / 0.66¢ |
| Dallas Mavericks vs San Antonio Spurs | – | $501 / 0.18¢ | $629 / 0.00¢ | $2,349 / 0.12¢ | $2,936 / 0.28¢ |
| Detroit Pistons vs Boston Celtics | $462 / 0.33¢ | $1,996 / 0.00¢ | $3,452 / 0.01¢ | $2,865 / 0.03¢ | $240 / 0.62¢ |
| Portland Trail Blazers vs Memphis Grizzlies | $1,253 / 0.07¢ | $2,670 / 0.02¢ | $831 / 0.07¢ | $278 / 0.04¢ | $2,595 / 0.70¢ |
| Houston Rockets vs Phoenix Suns | $0 / 5.70¢ | – | – | – | – |
| Utah Jazz vs Milwaukee Bucks | $565 / 0.38¢ | – | – | – | – |
| New York Knicks vs Washington Wizards | $1,490 / 1.74¢ | – | – | – | – |
| Cleveland Cavaliers vs Orlando Magic | $682 / 0.21¢ | – | – | – | – |
| Minnesota Timberwolves vs Los Angeles Clippers | $852 / 1.38¢ | – | – | – | – |
| Oklahoma City Thunder vs Los Angeles Lakers | $187 / 0.10¢ | – | – | – | – |
| Denver Nuggets vs Sacramento Kings | $253 / 0.34¢ | – | – | – | – |
| Indiana Pacers vs Miami Heat | – | – | – | – | – |
| Toronto Raptors vs Charlotte Hornets | – | – | – | – | – |
| Chicago Bulls vs Brooklyn Nets | – | – | – | – | – |
| New Orleans Pelicans vs Golden State Warriors | – | – | – | – | – |

A dash means the checkpoint hasn't happened yet or came before the first snapshot. T-5m is the close.

## Comparison markets (latest snapshot)

| Market | Price | Spread | Ask $ ≤1¢ | Bid $ ≤1¢ | $1,000 buy | Hrs to start |
|---|---|---|---|---|---|---|
| NBA champion 2026/2027: Oklahoma City Thunder (11492) | 8.5¢ | 0.848¢ | $30 | $2,168 | only $500 fills | – |
| NBA champion 2026/2027: San Antonio Spurs (11493) | 24.5¢ | 0.002¢ | $772 | $1,526 | only $973 fills | – |
| NBA champion 2026/2027: New York Knicks (11494) | 5.5¢ | 0.926¢ | $101 | $102 | only $163 fills | – |
| NBA champion 2026/2027: Philadelphia 76ers (11495) | 10.6¢ | 0.138¢ | $28 | $158 | only $112 fills | – |
| NBA champion 2026/2027: Minnesota Timberwolves (11496) | 9.1¢ | 1.808¢ | $132 | $20 | only $144 fills | – |
| NBA champion 2026/2027: Boston Celtics (11497) | 8.6¢ | 1.290¢ | $13 | $1,672 | only $480 fills | – |
| NBA champion 2026/2027: Miami Heat (11498) | 4.3¢ | 1.399¢ | $26 | $72 | only $26 fills | – |
| NBA champion 2026/2027: Cleveland Cavaliers (11499) | 1.8¢ | 0.339¢ | $10 | $20 | only $10 fills | – |
| NFL: Cleveland Browns vs Cincinnati Bengals (53179) | 24.6¢ | 0.054¢ | $3,975 | $3,619 | +0.11¢ | 15.0 |
| NFL: Chicago Bears vs Jacksonville Jaguars (53180) | 61.1¢ | 0.081¢ | $7,828 | $6,065 | +0.06¢ | 15.0 |
| NFL: New York Giants vs San Francisco 49ers (53181) | 24.0¢ | 0.157¢ | $1,660 | $4,762 | +0.14¢ | 15.0 |
| NFL: Atlanta Falcons vs Detroit Lions (53183) | 26.9¢ | 0.036¢ | $1,574 | $8,742 | +0.18¢ | 15.0 |
| NFL: Tampa Bay Buccaneers vs Los Angeles Chargers (53184) | 71.2¢ | 0.060¢ | $6,577 | $3,348 | +0.05¢ | 15.0 |
| NFL: Tennessee Titans vs Washington Commanders (53185) | 34.8¢ | 0.082¢ | $3,177 | $9,813 | +0.08¢ | 15.0 |
| NFL: New Orleans Saints vs Green Bay Packers (53186) | 28.0¢ | 0.040¢ | $1,473 | $8,279 | +0.12¢ | 15.0 |
| NFL: Arizona Cardinals vs Philadelphia Eagles (53187) | 34.9¢ | 0.146¢ | $2,392 | $3,473 | +0.10¢ | 18.1 |
| NFL: Denver Broncos vs Miami Dolphins (53189) | 92.1¢ | 0.035¢ | $11,955 | $3,347 | +0.02¢ | 18.1 |
| NFL: New England Patriots vs Buffalo Bills (53191) | 20.8¢ | 0.022¢ | $860 | $1,947 | +0.34¢ | 18.4 |
| NFL: Minnesota Vikings vs Carolina Panthers (53194) | 73.7¢ | 0.041¢ | $10,142 | $11,425 | +0.09¢ | 18.4 |
| NFL: Pittsburgh Steelers vs Houston Texans (53196) | 45.8¢ | 0.024¢ | $4,721 | $9,277 | +0.08¢ | 22.3 |
| NFL: Seattle Seahawks vs Dallas Cowboys (53200) | 73.4¢ | 0.159¢ | $13,829 | $4,112 | +0.08¢ | 46.2 |
| CS2: PGL Major Singapore S3: Nemiga vs Legacy (58758) | 57.7¢ | 0.087¢ | $4,375 | $3,293 | +0.11¢ | 9.9 |
| CS2: PGL Major Singapore S3: Ninjas in Pyjamas vs Vitality (58759) | 20.6¢ | 0.298¢ | $362 | $371 | +0.97¢ | 9.9 |
| CS2: PGL Major Singapore S3: 1win vs MOUZ (58761) | 20.7¢ | 0.366¢ | $349 | $578 | only $554 fills | 12.4 |
| CS2: PGL Major Singapore S3: Natus Vincere vs BETBOOM (58762) | 65.3¢ | 0.395¢ | $1,312 | $1,279 | +0.32¢ | 12.4 |
| CS2: PGL Major Singapore S3: Aurora vs Falcons (58763) | 39.0¢ | 0.025¢ | $2,269 | $3,256 | +0.13¢ | 14.9 |
| CS2: PGL Major Singapore S3: G2 vs Spirit (58767) | 27.1¢ | 0.256¢ | $495 | $769 | only $495 fills | 14.9 |

## By sport and market type (latest snapshot of each market)

| Market type | Books | Median hrs to start | Median spread | Median ask $ ≤1¢ | Median bid $ ≤1¢ | Median ask $ ≤3¢ | Median bid $ ≤3¢ | $1,000 fills both sides | Snapshot |
|---|---|---|---|---|---|---|---|---|---|
| NFL game | 13 | 15 | 0.054¢ | $3,975 | $4,762 | $4,185 | $9,077 | 13 of 13 | Dec 06 03:01Z |
| NBA game | 15 | 20 | 0.248¢ | $812 | $1,019 | $1,863 | $1,854 | 6 of 15 | Dec 06 03:00Z |
| English Premier League match (each 3-way outcome) | 30 | 20 | 0.141¢ | $1,272 | $2,415 | $1,682 | $2,666 | 24 of 30 | Dec 04 20:09Z |
| CS2 game | 6 | 12 | 0.277¢ | $903 | $1,024 | $1,614 | $1,069 | 3 of 6 | Dec 04 20:07Z |
| UEFA Champions League (future) | 6 | – | 0.263¢ | $153 | $263 | $382 | $383 | 0 of 6 | Dec 04 20:08Z |
| NBA champion (future) | 8 | – | 0.887¢ | $29 | $130 | $153 | $266 | 0 of 8 | Dec 06 03:00Z |
| USA National Football League (NFL) (future) | 6 | – | 0.117¢ | $55 | $108 | $59 | $108 | 1 of 6 | Dec 04 20:08Z |
| English Premier League (future) | 6 | – | 0.782¢ | $40 | $71 | $46 | $95 | 1 of 6 | Dec 04 20:08Z |

Futures and soccer outcomes are Yes/No books, so "both sides" means Yes and No. 24h volume per game (Co-Invest `volume_24h`, Dec 4 ~20:12Z): NFL median ~$661k, NBA median ~$58k.

## Against the Oct 29 baseline

| | Oct 29 (5 games, ~7–10 days out) | 2026-12-05 (15 games, latest snapshot) |
|---|---|---|
| Median spread | 0.27¢ | 0.248¢ |
| Median ask $ within 1¢ | $917 | $812 |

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
- **BOS@DET, the third game tracked into tip, did the opposite of Friday's SAS@DAL in the last minutes. DET's ask within 1c of mid built from $462 at T-24h to $1,996 at T-6h and $3,452 at T-2h, held $2,865 at T-30m, then fell to $240 at T-5m; the spread went from 0.01-0.03c to 0.62c and a $1,000 buy's slippage from 0.37c to 1.65c. The BOS side the engine priced thinned earlier: $1,570 within 1c at T-2h, $662 at T-30m, so a $250 ticket failed the depth gate (38% of depth vs the 25% cap). At T-5m the three games so far show $2,936 (DAL), $533 (ATL) and $240 (DET): depth near tip is not reliable. Both BOS@DET cards had Liquid within about 1c of the six-book no-vig consensus (BOS 65.0c ask vs 65.9% power / 64.9% multiplicative).** Evidence: `liquid_sports_test/reports/liquidity_2026-12-05.md; edge_engine/reports/cards/2026-12-05/`. Suggested fix: Treat T-2h to T-30m as the execution window and T-5m as unreliable, pending Sunday's 7 games. The edge engine already checks depth on each card; do not add a later checkpoint for entries.

### Corrections

- 2026-12-04T20:15:00Z: RETRACTION of the 19:50Z finding 'search returned at most 10 groups': an NFL search at 20:12Z returned 14 groups with limit 25. The NBA query returned 10 because only 10 NBA groups are indexed; the two missing games are an index gap, not a result cap.

