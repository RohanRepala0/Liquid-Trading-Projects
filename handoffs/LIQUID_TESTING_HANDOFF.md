# Handoff: Testing Liquid's Sports Prediction Markets (Paper Mode)

Owner: Rohan Repala · Prepared: Fri Dec 4, 2026 · Companion folder: `nba_usage_squeeze/` (SportsGameOdds setup in its `HANDOFF.md`)

**Start here:** read this whole file. Do section 3 (setup), then Workstream 1. Stop and ask Rohan before anything in section 9.

---

## 1. Goal

Test the "Co-Invest Sports Desk" ideas against the real Liquid app and collect evidence Rohan can show Liquid's team. Everything runs in **paper mode** or as read-only data pulls.

Questions to answer, with data:

1. How deep are Liquid's NBA books, and when does depth arrive before tip-off?
2. Does Liquid's price track the sportsbook consensus (FanDuel excluded)? How big are the gaps, and when?
3. Can an "edge card" find real gaps, and does it say "no edge" most of the time?
4. Does paper mode fill orders realistically against the visible book?
5. What does the order preview show, and what does it leave out (settlement rules, slippage, margin impact)?
6. Which common sports questions can Co-Invest's tools answer from their own data?

---

## 2. Hard rules (non-negotiable)

1. **Paper mode only.**
   - Before any order tool, call the paper-trading status tool. If paper mode is off, turn it on and confirm it's on.
   - Every order **preview** must show `executionMode: "paper"`. If any preview shows `live`, stop and tell Rohan. Do not confirm.
   - Never pass `executionMode: "live"`.
2. **Rohan confirms every order, even paper ones.** Preview first (`confirmed` omitted or false). Show Rohan the market, side, size and price, then wait for an explicit "yes" before calling again with `confirmed: true`. Copy the `executionMode` from the preview unchanged.
3. **No money movement, ever.** Don't call any deposit, withdraw, Earn, on-ramp, payment-link, deposit-address or transfer tool.
4. **No automation.** Don't turn on automated trading or connect Co-Invest Computer (`coinvest-computer.liquid.trade`). It can send live orders within limits.
5. **No FanDuel data.** Exclude any bookmaker ID containing `fanduel`, including FanDuel Predicts. Don't use SportsGameOdds' precomputed consensus or fair-odds fields, since they may include FanDuel. Build consensus from per-book prices only.
6. **No scraping of Liquid's private endpoints.** Use the Co-Invest MCP tools and public, documented APIs only.
7. **Be gentle.** At most 1 tool call every 2 seconds in loops. Back off and retry once on errors, then stop and report.
8. **Secrets** come from environment variables (`.env` in `.gitignore`). Never print or log keys.
9. **Log before outcome.** Snapshots, edge cards and signals get a UTC timestamp and are written before tip. Tables are append-only.

---

## 3. Setup

### 3a. Connect Co-Invest (standard server, not Computer)

Liquid's Co-Invest server is `https://coinvest.liquid.trade/mcp` ([docs](https://www.liquid.trade/coinvest-docs)).

```bash
claude mcp add --transport http coinvest https://coinvest.liquid.trade/mcp
```

Then run `/mcp` in Claude Code and sign in to Rohan's Liquid account when prompted.

If HTTP transport fails, Liquid's docs give a stdio bridge:

```json
{ "mcpServers": { "liquid-co-invest": { "command": "npx", "args": ["mcp-remote", "https://coinvest.liquid.trade/mcp"] } } }
```

### 3b. Discover the tools, don't assume them

List the Co-Invest tools and save their names and descriptions to `docs/tool_inventory.md`. Earlier sessions saw these, but confirm each:

- **Prediction markets:** `search_prediction_markets`, `show_prediction_orderbook`, `execute_prediction_order` (preview, then confirm), `view_prediction_positions`, `view_prediction_orders`, `cancel_prediction_order`, `close_prediction_position`
- **Paper mode:** `paper_trading_status`, `enable_paper_trading`, `reset_paper_account`
- **Account (read-only):** `get_portfolio`, `get_transaction_history`
- **Context:** `get_news`, `leaderboard_data`, `upcoming_earnings`, `search_markets`

Notes from earlier use:
- Market IDs are numeric strings with no `hip4:` prefix.
- Two-team games list both sides: `outcome_id` 0 is the first team, 1 the second.
- To bet against a side, **buy** the other outcome. `sell` only reduces a position you already hold.

### 3c. Optional data sources

- **SportsGameOdds** (licensed sportsbook odds; free Amateur plan): see `nba_usage_squeeze/HANDOFF.md` §4a.
  - Key in `SPORTS_ODDS_API_KEY`. The key pasted in chat on Oct 15 should be regenerated if possible.
  - Limits: 2,500 events per month, 10 requests per minute, about 10-minute updates. Budget carefully.
- **Hyperliquid's public info API:** Liquid's prediction markets run on Hyperliquid's HIP-4 outcome markets. Check whether the same books are readable from Hyperliquid's documented public info endpoint.
  - If yes, match one book against the Co-Invest response, and use the public API for scheduled polling (no sign-in needed).
  - If not, poll through Co-Invest.
- **Injury and rotation data:** if Rohan has an NBA injury/rotation connector (such as CourtAI) in Claude Code, use it for the edge card's "news" field. Otherwise leave that field empty.

### 3d. Environment

Python 3.11, `duckdb`, `pandas`, `pytest`. Project layout in section 6.

---

## 4. Workstreams

### WS1: Liquidity audit over time (start here)

**Inventory**
- `search_prediction_markets` with `category: "sports"`, `query: "NBA"`, `limit: 25`.
- Repeat by team name until every NBA game in the next 72 hours is found.
- Save: market ID, both outcome IDs and names, price, end time, any volume field.
- **Don't reuse old market IDs.** The Oct 29 games are settled.

**Snapshots**
- `show_prediction_orderbook` with `depth: 20` for outcome 0 of each game.
- Pull outcome 1 once per game to check whether it mirrors outcome 0. If it does, outcome 0 is enough.
- Snapshot each game at about T-24h, T-6h, T-2h, T-30m and T-5m (the "close").
- Save the raw response text to `data/raw/` before parsing.
- Also snapshot the season-long champion market and one non-NBA sports market per day, for comparison.

**Metrics** (definitions in section 5): mid, spread, dollars within 1¢ and 3¢ of mid on each side, and cost to market-buy $250, $500, $1,000 and $2,500.

**Output**
- `reports/liquidity_<date>.md`: per-game table, plus median spread and depth by hours-to-tip.
- `charts/depth_vs_time.png`: median $ within 1¢ vs. hours to tip.

**The finding to look for:** does depth arrive near tip, or stay thin? Compare with the Oct 29 baseline (section 10).

### WS2: Liquid price vs. sportsbook consensus

- For the same games and times, pull NBA moneylines from SportsGameOdds (FanDuel excluded). Remove the vig per book with the power method (store multiplicative too), then take the median across books. Require at least 2 priced books.
- Gap = Liquid mid − consensus no-vig probability, in cents. Report by hours-to-tip and at the close.
- **Check settlement rules match.**
  - Sportsbook NBA moneylines include overtime.
  - Find Liquid's resolution rule for each market in the tool output. If the tools don't expose it, log that as a finding.
- SportsGameOdds also carries Polymarket and Kalshi prices. If Liquid's markets track one of them, note how closely.

**The finding to look for:** do Liquid prices lag the sportsbooks, and by how much?

### WS3: Edge card prototype

For each game at T-2h and T-30m, write an edge card (JSON plus a short markdown render):

| Field | Source |
|---|---|
| Liquid price, spread, $ within 1¢ | WS1 |
| Consensus no-vig probability, number of books | WS2 |
| Costs | Half the spread, plus slippage for a $250 ticket, plus fees. Read fees from an order preview; don't assume them. |
| Net edge | (consensus − Liquid ask) − costs, for the side being bought; check both sides |
| News | Injury/lineup notes if a data source is available, else blank |
| Settlement | Liquid's rule text, or "not exposed by tools" |
| Verdict | "Edge" only if net edge ≥ 2¢, ≥ 2 books, and quotes under 30 minutes old. Otherwise "no edge" plus the reason. |

**Grading** after each game:
- CLV against Liquid's T-5m mid and against the consensus close
- Result, and Brier score of the consensus vs. Liquid's price

**Report:** what share of cards said "no edge" (expect most), and whether "edge" cards beat the close.

### WS4: Paper execution tests (each order confirmed by Rohan)

Run each test once. Record the preview text, the fill, and what the book showed just before.

| # | Test | What to record |
|---|---|---|
| 1 | $50 market buy on a liquid game | Fill price vs. predicted walk of the book |
| 2 | $2,500 market buy on a thin game | Does paper fill at the mid (ignores depth) or walk the book? This decides whether paper results can be trusted. |
| 3 | $100 limit buy 2¢ below the bid, then cancel | Order shows in open orders; cancel works |
| 4 | $100 buy, then close before tip | Close price, fees, P&L shown |
| 5 | $100 buy held to settlement | Settlement timing and how P&L appears in the portfolio and history |
| 6 | Preview only: `sell` on an outcome not held | Expect rejection; record the message |
| 7 | Preview only: order on a market past its end time | Expect rejection; record the message |

Keep every paper order ≤ $250, except test 2.

### WS5: Guardrail and preview audit (previews only, no confirms)

For one game, preview a $100 order and a $25,000 order. Record exactly what each preview shows:

- [ ] Execution mode (paper/live) clearly labeled
- [ ] Price, contracts, cost, max payout, fees
- [ ] Resolution rules (overtime, postponement, source)
- [ ] Any slippage estimate or warning when size exceeds visible depth
- [ ] Any warning or rejection for the $25,000 order
- [ ] Any mention of effect on margin or perp liquidation

Optional margin test: ask Rohan whether to create a small paper perp position.
- If yes, use the paper-only `suggest_order` tool. It returns a review link; Rohan places the order in the Liquid app himself.
- Then preview a sports order and record whether it mentions the perp's liquidation price.

Also record which ranking metrics `leaderboard_data` offers, and whether any are sports-specific or CLV-like.

Output: `reports/guardrail_audit.md`. Each gap gets a one-line suggested fix.

### WS6: What Co-Invest can answer for sports

Run these prompts using only Co-Invest tools. Grade each one: **answered from tools**, **needed outside data**, or **not answerable**.

1. Show me tonight's NBA prediction markets.
2. What's the resolution rule for the 76ers game, and does overtime count?
3. The underdog is at 42¢. What probability does that imply?
4. How much can I buy within 1¢ of the current price?
5. Is Liquid's price better or worse than the sportsbooks?
6. Who's injured tonight, and how does it change the price?
7. How have I done on sports trades? Am I beating the close?
8. Which traders are best at NBA markets?

Output: `reports/coinvest_sports_gaps.md`. This becomes the "what the Sports Desk would add" list.

---

## 5. Metric definitions and regression test

Prices are in cents per $1 contract (the tool shows them as `%`). Dollar size of a level = price/100 × contracts.

- **Mid** = (best bid + best ask) / 2. **Spread** = best ask − best bid.
- **Depth within c cents** = sum of level dollars with |price − mid| ≤ c.
- **Placeholder filter:** books end in far-off resting orders (asks at 94–99.7¢, bids at 0.03–6¢). Depth and fills count only levels within 3¢ of mid.
- **Market-buy cost for $X:** walk asks from best. Stop at any level more than 3¢ above mid. At each level, take min(remaining $, level $), adding dollars to cost and dollars/price to contracts.
  - Slippage = (cost / contracts × 100) − mid, in cents.
  - If less than $X fills within 3¢, report "only $Y fills".

**Regression fixture.** The raw 76ers vs Knicks book from Oct 29, 2026 (`show_prediction_orderbook`, market 17603, depth 20). Save it as `tests/fixtures/phi_nyk_20261029.txt`:

```
Outcome 0: bids 53.001% x 165, 53.00% x 50, 52.968% x 1,000, 52.784% x 94, 52.783% x 540, 52.731% x 284, 52.73% x 474, 52.70% x 76, 52.522% x 333, 52.514% x 499, 52.202% x 7, 52.201% x 183, 52.087% x 104, 51.986% x 22, 51.787% x 1,000, 51.16% x 60, 50.43% x 50, 6.236% x 81, 4.235% x 66, 4.234% x 119; asks 53.266% x 44, 53.267% x 120, 53.30% x 76, 53.514% x 322, 53.515% x 1,107, 53.516% x 613, 53.57% x 538, 53.65% x 108, 53.70% x 104, 54.014% x 207, 54.096% x 22, 54.205% x 194, 54.425% x 438, 55.01% x 60, 55.58% x 50, 55.60% x 285, 94.765% x 96, 95.765% x 66, 95.766% x 119, 99.667% x 1,505
```

The parser and metrics must reproduce these (±0.01). They were re-verified on Dec 4:

| Metric | Expected |
|---|---|
| Levels parsed | 20 bids, 20 asks (handle commas in sizes) |
| Mid / spread | 53.13¢ / 0.27¢ |
| Ask $ within 1¢ / 3¢ | 1,746 / 2,309 |
| Bid $ within 3¢ | 2,594 |
| $250 / $500 / $1,000 market buy | +0.26¢ / +0.32¢ / +0.35¢ |
| $2,500 market buy | Only $2,309 fills within 3¢ |

The tool's text format may change. The parser must fail loudly on input it can't read, never silently return zero depth.

---

## 6. Project layout and storage

```
liquid_sports_test/
  .env                  # SPORTS_ODDS_API_KEY (gitignored)
  config.py             # thresholds, FanDuel exclusion, schedule offsets, rate limit
  parse_book.py         # tool text -> levels
  metrics.py            # mid, spread, depth, walk
  consensus.py          # no-vig per book, median, min-books rule
  edge_card.py
  grade.py              # CLV, Brier, calibration
  report.py
  data/raw/             # raw tool responses, timestamped
  data/liquid.duckdb
  reports/  charts/  docs/
  tests/fixtures/
```

DuckDB tables (append-only):

| Table | Columns |
|---|---|
| `markets` | `ts, market_id, outcome_id, name, sport, ends_at` |
| `book_levels` | `ts, market_id, outcome_id, side, level, price_c, contracts` |
| `book_metrics` | `ts, market_id, hours_to_tip, mid, spread, ask_1c, ask_3c, bid_3c, slip_250, slip_500, slip_1000, slip_2500, fill_2500` |
| `consensus` | `ts, game_key, book, prob_novig_power, prob_novig_mult` |
| `edge_cards` | `ts, market_id, side, liquid_ask, consensus_p, costs, net_edge, verdict, reason` |
| `paper_orders` | `ts, test_id, market_id, preview_text, confirmed_by_rohan, fill_price, fees, result` |
| `findings` | `ts, workstream, finding, evidence_path, suggested_fix` |

---

## 7. Deliverables

1. `reports/liquidity_<date>.md`, daily, plus `charts/depth_vs_time.png`
2. `reports/price_vs_books.md` (WS2)
3. `reports/edge_card_examples.md`: three real cards, at least one "no edge"
4. `reports/paper_execution.md` (WS4)
5. `reports/guardrail_audit.md` (WS5)
6. `reports/coinvest_sports_gaps.md` (WS6)
7. **`reports/summary_for_liquid.md`**: one page, the top 5 findings. Each has a number, the evidence file, and a suggested fix.
   - Neutral tone: it's a product review, not a complaint.
   - Rohan may share it with Liquid's team. Nothing in it should come from FanDuel or other non-public sources.

---

## 8. Schedule

| When | Milestone |
|---|---|
| Day 1 (Fri Dec 4) | Setup, tool inventory, parser and metrics passing the fixture test, first full inventory and snapshot |
| Days 2–3 | Scheduled snapshots across a full slate; WS2 consensus; first edge cards |
| Day 3 | WS5 preview audit and WS6 prompt grading (no confirms needed) |
| Days 3–5 | WS4 paper tests, with Rohan confirming each |
| Day 7 | Grade all edge cards; write `summary_for_liquid.md` |

For scheduled snapshots, prefer the public Hyperliquid route if it works (§3c). Otherwise run Claude Code non-interactively at the snapshot times, or ask Rohan to trigger runs.

---

## 9. Ask Rohan before

- Any order confirm (paper included)
- Turning paper mode off, or any action that could touch real funds
- Turning on automated trading or connecting Co-Invest Computer
- Spending money (data plan upgrades) or adding data sources not listed here
- Sharing any report outside this folder

---

## 10. Baseline and references

**Oct 29, 2026 baseline audit** (games scheduled Nov 5–8; the outcome-0 side shown):

| Game | Price | Spread | Ask $ within 1¢ | $500 buy | $1,000 buy |
|---|---|---|---|---|---|
| Celtics vs Bulls (5 levels only) | 86.0¢ | 0.39¢ | $2,656 | +0.20¢ | +0.23¢ |
| 76ers vs Knicks | 53.1¢ | 0.27¢ | $1,746 | +0.32¢ | +0.35¢ |
| Warriors vs Lakers | 45.6¢ | 0.40¢ | $917 | +0.29¢ | +0.51¢ |
| Rockets vs Thunder | 51.9¢ | 0.08¢ | $594 | +0.21¢ | only $727 fills |
| Jazz vs Trail Blazers | 23.4¢ | 0.17¢ | $364 | only $414 fills | only $414 fills |

Takeaways: pricing was tight (median spread 0.27¢), but size was thin (median ask $917 within 1¢). The season-long champion market quoted a 0.01¢ spread.

**References**
- [Co-Invest docs](https://www.liquid.trade/coinvest-docs)
- [Liquid prediction markets](https://app.liquid.trade/predict)
- [Liquid: How to use Co-Invest for prediction markets](https://www.liquid.trade/learn/how-to-use-co-invest-to-trade-prediction-markets)
- [SportsGameOdds docs](https://sportsgameodds.com/docs/llms.txt)
- [Totalis combos on HIP-4](https://github.com/totalistrading/docs/pull/117) (context for any combo testing later; out of scope here)
