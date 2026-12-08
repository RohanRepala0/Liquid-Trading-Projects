# Liquid NBA liquidity audit: 2026-12-07

Generated 2026-12-08 02:00 UTC from 2505 book snapshots (Dec 04 19:49–Dec 08 01:10 UTC). Source: Hyperliquid's public `l2Book` for each HIP-4 outcome (the same books Co-Invest's `show_prediction_orderbook` shows; checked on market 54724). Prices in cents per $1 contract. Metric definitions: handoff section 5 (depth and fills count only levels within 3¢ of mid; slippage = average fill minus mid, so it includes half the spread). Paper mode was on; no orders were placed.

## Headline (latest snapshot of each game)

- **15 NBA games** listed with tip in the next 72 hours. Settlement rule on every one: "the full game including overtime" (15). Source: Hyperliquid's public `outcomeMeta`; no Co-Invest tool shows it.
- **Median spread 0.656¢** (Oct 29 baseline: 0.27¢). **Median ask depth within 1¢ $2,615** (baseline: $917).
- A $1,000 market buy of outcome 0 fills within 3¢ of mid on **15 of 15** games; $2,500 fills on **15 of 15**.

## Per game (latest snapshot)

| Game | Tip (ET) | Hrs to tip | Outcome 0 price | Spread | Ask $ ≤1¢ | Bid $ ≤1¢ | $500 buy | $1,000 buy | $2,500 buy | $1,000 buy, other side | Orders ≤1¢ | Biggest level, share of ask $ ≤3¢ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Atlanta Hawks vs Philadelphia 76ers (54724) | Fri 7:00 PM | 0.1 | ATL 48.4¢ | 0.656¢ | $533 | $10,000 | +0.46¢ | +0.74¢ | +1.61¢ | other side +0.36¢ | 13 | 82% |
| Dallas Mavericks vs San Antonio Spurs (54725) | Fri 9:30 PM | 0.1 | DAL 25.3¢ | 0.277¢ | $2,936 | $719 | +0.14¢ | +0.27¢ | +0.43¢ | other side +0.36¢ | 14 | 48% |
| Detroit Pistons vs Boston Celtics (56977) | Sat 7:30 PM | 0.1 | DET 36.3¢ | 0.625¢ | $240 | $5,241 | +0.87¢ | +1.65¢ | +2.30¢ | other side +0.38¢ | 12 | 83% |
| Portland Trail Blazers vs Memphis Grizzlies (56978) | Sat 10:00 PM | 0.1 | POR 59.3¢ | 0.696¢ | $2,595 | $769 | +0.35¢ | +0.35¢ | +0.59¢ | other side +0.87¢ | 16 | 69% |
| Houston Rockets vs Phoenix Suns (56980) | Sun 3:30 PM | 0.1 | HOU 77.6¢ | 0.600¢ | $5,686 | $6,780 | +0.30¢ | +0.30¢ | +0.31¢ | other side +0.76¢ | 14 | 67% |
| Utah Jazz vs Milwaukee Bucks (56981) | Sun 5:00 PM | 0.1 | UTA 56.6¢ | 1.108¢ | $8,073 | $1,859 | +0.57¢ | +0.58¢ | +0.70¢ | other side +0.57¢ | 15 | 72% |
| New York Knicks vs Washington Wizards (56982) | Sun 6:00 PM | 0.1 | NYK 76.9¢ | 0.506¢ | $3,009 | $2,572 | +0.25¢ | +0.26¢ | +0.30¢ | other side +0.90¢ | 15 | 66% |
| Cleveland Cavaliers vs Orlando Magic (56983) | Sun 6:00 PM | 0.1 | CLE 52.9¢ | 0.545¢ | $1,817 | $6,257 | +0.27¢ | +0.27¢ | +0.67¢ | other side +0.27¢ | 12 | 72% |
| Minnesota Timberwolves vs Los Angeles Clippers (56984) | Sun 7:00 PM | 0.1 | MIN 66.4¢ | 0.985¢ | $2,135 | $1,839 | +0.49¢ | +0.50¢ | +0.68¢ | other side +0.70¢ | 11 | 42% |
| Oklahoma City Thunder vs Los Angeles Lakers (56986) | Sun 7:00 PM | 0.1 | OKC 51.8¢ | 0.457¢ | $1,345 | $1,382 | +0.71¢ | +0.74¢ | +1.23¢ | other side +0.34¢ | 11 | 79% |
| Denver Nuggets vs Sacramento Kings (56987) | Sun 9:00 PM | 0.1 | DEN 87.9¢ | 0.760¢ | $5,599 | $10,115 | +0.38¢ | +0.46¢ | +0.56¢ | other side +0.40¢ | 13 | 72% |
| Indiana Pacers vs Miami Heat (58384) | Mon 7:00 PM | 0.1 | IND 60.4¢ | 0.581¢ | $1,407 | $1,744 | +0.29¢ | +0.29¢ | +0.69¢ | MIA +0.71¢ | 11 | 43% |
| Toronto Raptors vs Charlotte Hornets (58385) | Mon 7:30 PM | 0.1 | TOR 67.8¢ | 0.768¢ | $12,565 | $3,689 | +0.39¢ | +0.39¢ | +0.47¢ | CHA +0.38¢ | 11 | 60% |
| Chicago Bulls vs Brooklyn Nets (58390) | Mon 8:00 PM | 0.1 | CHI 51.6¢ | 0.703¢ | $2,615 | $6,827 | +0.36¢ | +0.36¢ | +0.59¢ | BKN +0.37¢ | 19 | 61% |
| New Orleans Pelicans vs Golden State Warriors (58391) | Mon 8:00 PM | 0.1 | NOP 43.0¢ | 0.944¢ | $2,738 | $1,308 | +0.49¢ | +0.49¢ | +0.50¢ | GSW +0.47¢ | 9 | 57% |

## By hours to tip (all snapshots so far)

| Hours to tip | Snapshots | Games | Median spread | Median ask $ ≤1¢ | Median bid $ ≤1¢ | Median ask $ ≤3¢ | Median $1,000 buy slippage |
|---|---|---|---|---|---|---|---|
| 48h+ | 164 | 11 | 0.332¢ | $604 | $583 | $729 | 0.47¢ |
| 24-48h | 456 | 13 | 0.417¢ | $680 | $591 | $837 | 0.55¢ |
| 6-24h | 550 | 14 | 0.159¢ | $1,875 | $1,319 | $2,644 | 0.31¢ |
| 2-6h | 155 | 15 | 0.089¢ | $2,754 | $2,078 | $8,790 | 0.32¢ |
| 30m-2h | 59 | 15 | 0.083¢ | $2,466 | $1,229 | $8,201 | 0.40¢ |
| under 30m | 32 | 15 | 0.529¢ | $2,148 | $1,791 | $8,769 | 0.50¢ |

## Checkpoints (ask $ within 1¢ / spread)

| Game | T-24h | T-6h | T-2h | T-30m | T-5m |
|---|---|---|---|---|---|
| Atlanta Hawks vs Philadelphia 76ers | – | – | $459 / 0.02¢ | $468 / 0.86¢ | $533 / 0.66¢ |
| Dallas Mavericks vs San Antonio Spurs | – | $501 / 0.18¢ | $629 / 0.00¢ | $2,349 / 0.12¢ | $2,936 / 0.28¢ |
| Detroit Pistons vs Boston Celtics | $462 / 0.33¢ | $1,996 / 0.00¢ | $3,452 / 0.01¢ | $2,865 / 0.03¢ | $240 / 0.62¢ |
| Portland Trail Blazers vs Memphis Grizzlies | $1,253 / 0.07¢ | $2,670 / 0.02¢ | $831 / 0.07¢ | $278 / 0.04¢ | $2,595 / 0.70¢ |
| Houston Rockets vs Phoenix Suns | $0 / 5.70¢ | $4,298 / 0.02¢ | $5,083 / 0.03¢ | $3,082 / 0.06¢ | $5,686 / 0.60¢ |
| Utah Jazz vs Milwaukee Bucks | $565 / 0.38¢ | $1,100 / 0.00¢ | $8,142 / 0.15¢ | $7,340 / 0.80¢ | $8,073 / 1.11¢ |
| New York Knicks vs Washington Wizards | $1,490 / 1.74¢ | $5,327 / 0.07¢ | $2,840 / 0.00¢ | $1,342 / 0.51¢ | $3,009 / 0.51¢ |
| Cleveland Cavaliers vs Orlando Magic | $682 / 0.21¢ | $614 / 0.42¢ | $1,075 / 0.18¢ | $524 / 0.25¢ | $1,817 / 0.55¢ |
| Minnesota Timberwolves vs Los Angeles Clippers | $852 / 1.38¢ | $2,626 / 0.01¢ | $2,466 / 0.00¢ | $12,522 / 0.36¢ | $2,135 / 0.98¢ |
| Oklahoma City Thunder vs Los Angeles Lakers | $187 / 0.10¢ | $713 / 0.50¢ | $904 / 0.03¢ | $683 / 0.01¢ | $1,345 / 0.46¢ |
| Denver Nuggets vs Sacramento Kings | $253 / 0.34¢ | $9,329 / 0.00¢ | $8,588 / 0.24¢ | $2,160 / 0.14¢ | $5,599 / 0.76¢ |
| Indiana Pacers vs Miami Heat | $1,529 / 0.06¢ | $2,055 / 0.18¢ | $3,511 / 0.12¢ | $1,410 / 0.73¢ | $1,407 / 0.58¢ |
| Toronto Raptors vs Charlotte Hornets | $63 / 1.77¢ | $13,157 / 0.45¢ | $7,905 / 0.05¢ | $78 / 0.35¢ | $13,652 / 0.73¢ |
| Chicago Bulls vs Brooklyn Nets | $0 / 2.02¢ | $3,574 / 0.04¢ | $4,553 / 0.06¢ | $649 / 0.02¢ | $2,615 / 0.70¢ |
| New Orleans Pelicans vs Golden State Warriors | $390 / 0.61¢ | $1,090 / 0.00¢ | $1,051 / 0.10¢ | $571 / 0.41¢ | $2,738 / 0.94¢ |

A dash means the checkpoint hasn't happened yet or came before the first snapshot. T-5m is the close.

## Comparison markets (latest snapshot)

| Market | Price | Spread | Ask $ ≤1¢ | Bid $ ≤1¢ | $1,000 buy | Hrs to start |
|---|---|---|---|---|---|---|
| NBA champion 2026/2027: Oklahoma City Thunder (11492) | 8.3¢ | 0.206¢ | $219 | $2,247 | only $306 fills | – |
| NBA champion 2026/2027: San Antonio Spurs (11493) | 26.1¢ | 0.026¢ | $379 | $311 | only $406 fills | – |
| NBA champion 2026/2027: New York Knicks (11494) | 5.6¢ | 0.967¢ | $73 | $107 | only $140 fills | – |
| NBA champion 2026/2027: Philadelphia 76ers (11495) | 10.5¢ | 0.115¢ | $178 | $89 | only $267 fills | – |
| NBA champion 2026/2027: Minnesota Timberwolves (11496) | 8.9¢ | 1.908¢ | $71 | $174 | only $203 fills | – |
| NBA champion 2026/2027: Boston Celtics (11497) | 8.4¢ | 0.848¢ | $7 | $1,457 | only $73 fills | – |
| NBA champion 2026/2027: Miami Heat (11498) | 4.3¢ | 1.427¢ | $26 | $72 | only $26 fills | – |
| NBA champion 2026/2027: Cleveland Cavaliers (11499) | 1.8¢ | 0.339¢ | $10 | $20 | only $10 fills | – |
| NFL: Cleveland Browns vs Cincinnati Bengals (53179) | 24.5¢ | 1.399¢ | $45 | $4,890 | only $91 fills | -0.0 |
| NFL: Chicago Bears vs Jacksonville Jaguars (53180) | 61.3¢ | 1.200¢ | $181 | $133 | +1.14¢ | -0.0 |
| NFL: New York Giants vs San Francisco 49ers (53181) | 24.6¢ | 0.537¢ | $103 | $4,676 | +1.99¢ | -0.0 |
| NFL: Atlanta Falcons vs Detroit Lions (53183) | 26.3¢ | 1.417¢ | $115 | $26 | +2.44¢ | -0.0 |
| NFL: Tampa Bay Buccaneers vs Los Angeles Chargers (53184) | 70.8¢ | 1.542¢ | $74 | $223 | +1.90¢ | -0.0 |
| NFL: Tennessee Titans vs Washington Commanders (53185) | 34.5¢ | 0.859¢ | $58 | $187 | +1.29¢ | -0.0 |
| NFL: New Orleans Saints vs Green Bay Packers (53186) | 26.6¢ | 0.907¢ | $55 | $127 | only $172 fills | -0.0 |
| NFL: Arizona Cardinals vs Philadelphia Eagles (53187) | 33.6¢ | 0.439¢ | $911 | $5,948 | +0.83¢ | 0.1 |
| NFL: Denver Broncos vs Miami Dolphins (53189) | 92.0¢ | 0.574¢ | $6,664 | $2,292 | +0.29¢ | 0.1 |
| NFL: New England Patriots vs Buffalo Bills (53191) | 20.9¢ | 0.751¢ | $562 | $2,681 | +0.95¢ | 0.1 |
| NFL: Minnesota Vikings vs Carolina Panthers (53194) | 72.7¢ | 1.016¢ | $729 | $472 | +0.66¢ | 0.1 |
| NFL: Pittsburgh Steelers vs Houston Texans (53196) | 46.4¢ | 0.654¢ | $1,948 | $6,511 | +0.34¢ | 0.1 |
| NFL: Seattle Seahawks vs Dallas Cowboys (53200) | 68.8¢ | 0.388¢ | $2,352 | $9,599 | +0.19¢ | 0.1 |
| CS2: PGL Major Singapore S3: Nemiga vs Legacy (58758) | 57.7¢ | 0.087¢ | $4,375 | $3,293 | +0.11¢ | 9.9 |
| CS2: PGL Major Singapore S3: Ninjas in Pyjamas vs Vitality (58759) | 20.6¢ | 0.298¢ | $362 | $371 | +0.97¢ | 9.9 |
| CS2: PGL Major Singapore S3: 1win vs MOUZ (58761) | 20.7¢ | 0.366¢ | $349 | $578 | only $554 fills | 12.4 |
| CS2: PGL Major Singapore S3: Natus Vincere vs BETBOOM (58762) | 65.3¢ | 0.395¢ | $1,312 | $1,279 | +0.32¢ | 12.4 |
| CS2: PGL Major Singapore S3: Aurora vs Falcons (58763) | 39.0¢ | 0.025¢ | $2,269 | $3,256 | +0.13¢ | 14.9 |
| CS2: PGL Major Singapore S3: G2 vs Spirit (58767) | 27.1¢ | 0.256¢ | $495 | $769 | only $495 fills | 14.9 |

## By sport and market type (latest snapshot of each market)

| Market type | Books | Median hrs to start | Median spread | Median ask $ ≤1¢ | Median bid $ ≤1¢ | Median ask $ ≤3¢ | Median bid $ ≤3¢ | $1,000 fills both sides | Snapshot |
|---|---|---|---|---|---|---|---|---|---|
| NBA game | 15 | 0 | 0.656¢ | $2,615 | $2,572 | $9,030 | $6,963 | 15 of 15 | Dec 08 00:55Z |
| NFL game | 13 | -0 | 0.859¢ | $181 | $2,292 | $3,766 | $4,935 | 8 of 13 | Dec 08 01:10Z |
| English Premier League match (each 3-way outcome) | 30 | 20 | 0.141¢ | $1,272 | $2,415 | $1,682 | $2,666 | 24 of 30 | Dec 04 20:09Z |
| CS2 game | 6 | 12 | 0.277¢ | $903 | $1,024 | $1,614 | $1,069 | 3 of 6 | Dec 04 20:07Z |
| UEFA Champions League (future) | 6 | – | 0.263¢ | $153 | $263 | $382 | $383 | 0 of 6 | Dec 04 20:08Z |
| NBA champion (future) | 8 | – | 0.594¢ | $72 | $140 | $171 | $227 | 0 of 8 | Dec 08 00:25Z |
| USA National Football League (NFL) (future) | 6 | – | 0.117¢ | $55 | $108 | $59 | $108 | 1 of 6 | Dec 04 20:08Z |
| English Premier League (future) | 6 | – | 0.782¢ | $40 | $71 | $46 | $95 | 1 of 6 | Dec 04 20:08Z |

Futures and soccer outcomes are Yes/No books, so "both sides" means Yes and No. 24h volume per game (Co-Invest `volume_24h`, Dec 4 ~20:12Z): NFL median ~$661k, NBA median ~$58k.

## Against the Oct 29 baseline

| | Oct 29 (5 games, ~7–10 days out) | 2026-12-07 (15 games, latest snapshot) |
|---|---|---|
| Median spread | 0.27¢ | 0.656¢ |
| Median ask $ within 1¢ | $917 | $2,615 |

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
- **Four games now tracked into tip (ATL, DAL, DET, POR). The one pattern that holds in all four: the spread widens in the last minutes, from 0.00-0.07c at T-2h to 0.28-0.70c at T-5m. Depth near tip does not follow a pattern: ask within 1c at T-5m was $533, $2,936, $240 and $2,595, and POR went $831 (T-2h), $278 (T-30m), $2,595 (T-5m). Depth also moves within a minute near tip: of 11 snapshot pairs under 90 s apart and under 6 h to tip, 5 differ by 2x or more and 3 flip the depth gate for a $250 ticket (POR at 02:30Z: $278, then $1,423 42 s later). Further from tip, paired snapshots agree (median ratio 1.02 over 83 pairs). Both MEM@POR cards: Liquid's POR ask about 1c below the six-book consensus (60.08c vs 61.2% power / 60.5% multiplicative at T-2h), net edge +0.5c / -0.1c, NO EDGE.** Evidence: `liquid_sports_test/reports/liquidity_2026-12-05.md; edge_engine/reports/cards/2026-12-05/`. Suggested fix: The depth gate reads one book. Near tip, read it two or three times about 30 s apart and use the lowest, so a card does not pass on a momentary quote. Proposal only, not applied: it changes a gate, so it waits for Rohan. Spreads at T-5m argue against entering in the last 5 minutes.
- **PHX@HOU, the fifth game tracked into tip, held its depth: HOU's ask within 1c of mid was $4,298 at T-6h, $5,083 at T-2h, $3,082 at T-30m and $5,686 at T-5m, the deepest T-5m book so far. The spread still widened in the last minutes, 0.03c at T-2h to 0.60c at T-5m, so five of five games show the late widening; depth near tip still has no pattern (T-5m: $533, $2,936, $240, $2,595, $5,686).** Evidence: `liquid_sports_test/reports/liquidity_2026-12-06.md`. Suggested fix: Quote tighter in the last 30 minutes, when the books are deep enough to carry it; the widening, not depth, is what raises a late taker's cost.
- **Eight NBA games now tracked into tip, and the spread widened in the last minutes in all eight (T-2h to T-5m: UTA 0.15c to 1.11c, NYK 0.00c to 0.51c, CLE 0.18c to 0.55c today). Depth can also be one-sided: at MIL@UTA's T-30m, UTA's ask had $7,340 within 1c of mid while the MIL ask, the other side of the same book, had $99, so a $250 MIL ticket would average 43.38c against a 42.88c ask. A depth figure for one outcome does not describe the game.** Evidence: `liquid_sports_test/reports/liquidity_2026-12-06.md; edge_engine/reports/cards/2026-12-06/2026-12-06_MIL@UTA_T-30m_20261206T213024Z.md`. Suggested fix: Report depth for both outcomes of a game; incentivise makers to quote both sides in the last 30 minutes.
- **Ten NBA games now tracked into tip; the last-minutes spread widening held in all ten (MIN 0.00c at T-2h to 0.98c at T-5m, OKC 0.03c to 0.46c). The biggest book yet was MIN at T-30m, $12,522 within 1c of mid, which thinned to $2,135 by T-5m.** Evidence: `liquid_sports_test/reports/liquidity_2026-12-06.md`. Suggested fix: As before: quote tighter in the last 30 minutes.
- **Sunday's slate closed with SAC@DEN: spread 0.14c at T-30m to 0.76c at T-5m, so the late widening held in all 11 NBA games tracked into tip. SAC@DEN's T-30m card also fit the corrected WS2 row: DEN mid about 88.5c, between multiplicative (86.4c) and power (89.2c). Sunday's edge cards: 13 at checkpoint (MIL@UTA T-2h missed, see OFF_CHECKPOINT.md), all NO EDGE; the lower-of-two net edge ranged from -1.67c to +0.70c, and 7 of 13 also failed the depth gate.** Evidence: `liquid_sports_test/reports/liquidity_2026-12-06.md; edge_engine/reports/cards/2026-12-06/`. Suggested fix: None new.

### Corrections

- 2026-12-04T20:15:00Z: RETRACTION of the 19:50Z finding 'search returned at most 10 groups': an NFL search at 20:12Z returned 14 groups with limit 25. The NBA query returned 10 because only 10 NBA groups are indexed; the two missing games are an index gap, not a result cap.

