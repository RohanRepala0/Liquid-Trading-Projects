# Handoff: Sports Edge Engine (v1)

Owner: Rohan Repala · Concept: Oct 2026 · Prepared: Fri Dec 4, 2026
Companion handoffs: `nba_usage_squeeze/HANDOFF.md` (odds feed, consensus, usage model) and `liquid_testing/LIQUID_TESTING_HANDOFF.md` (Liquid order books, paper tests)

**Start here:** read this file and both companion handoffs. This engine is the umbrella that connects them. Reuse their code where it exists (section 3); don't rebuild it. Stop and ask Rohan before anything in section 9.

---

## 1. The idea

A sports intelligence layer for Liquid's Co-Invest that knows when to say "no edge."

It runs in six stages. Every signal is logged before the game and graded afterward, and the grades feed back into the benchmark.

```
1 Ingest -> 2 Benchmark -> 3 Signals -> 4 Risk gates -> 5 Edge card
               ^                                          |
               +-------------- 6 Evaluation loop <--------+
```

| Stage | Box label | What it does |
|---|---|---|
| 1 Data ingestion | Odds, books, lineups, weather | Tags every row with source, timestamp, event ID and quality status |
| 2 Probability benchmark | No-vig consensus + own model | Strips the vig, builds a consensus benchmark, then compares an independent model to it |
| 3 Candidate signals | Ranked by signal type | Arb, +EV, stale lines, news, informed flow. Keeps the types apart: a forecast isn't an arb |
| 4 Execution and risk checks | Price, depth, fees, rules | Gates on executable price, depth, slippage, freshness, settlement match and eligibility |
| 5 Co-Invest edge card | Edge, risks, or no edge | Shows price, no-vig line, fair value, net edge, evidence and risks, or an explicit "no edge" |
| 6 Evaluation loop | Log every signal pre-outcome | Grades on CLV, calibration, Brier score and log loss; results feed back into stage 2 |

**v1 scope:** NBA only.
- **Tradeable venue:** Liquid's NBA game-winner markets.
- **Research markets:** sportsbook moneylines and player points.

---

## 2. Hard rules (non-negotiable)

1. **Read-only research engine.**
   - No orders of any kind, paper included. Paper tests live in the Liquid testing handoff, where Rohan confirms each one.
   - No deposits, withdrawals or automated trading.
2. **No FanDuel data, ever.**
   - Exclude any bookmaker ID containing `fanduel` (sportsbook and FanDuel Predicts) at three points: config, at parse time, and before storage.
   - Add a test that fails if a FanDuel row reaches any table.
   - Don't use an aggregator's precomputed consensus or fair-odds fields; they may include FanDuel.
3. **Licensed or public sources only.** No scraping of private sportsbook or Liquid endpoints.
4. **Abstain by default.** No edge card says "edge" unless every gate in stage 4 passes.
5. **Log before outcome.** Every signal, including abstains, is written with a UTC timestamp before tip. Tables are append-only.
6. **Secrets** come from environment variables. Never print or log keys.

---

## 3. What already exists (reuse it)

| Component | Where it lives | Engine stage |
|---|---|---|
| SportsGameOdds client, budget guard, FanDuel filter | `nba_usage_squeeze/HANDOFF.md` §4a, §5 | 1 |
| No-vig math, consensus, line normalization | `nba_usage_squeeze/HANDOFF.md` §6 | 2 |
| Usage-squeeze model (player points) | `nba_usage_squeeze/usage_model.py` (+ its regression numbers) | 2 (independent model) |
| Liquid order book parser, depth and walk-the-book metrics | `liquid_testing/LIQUID_TESTING_HANDOFF.md` §5 (with fixture) | 1, 4 |
| Liquid vs. consensus price comparison | `liquid_testing/LIQUID_TESTING_HANDOFF.md` WS2 | 3 (stale lines, +EV) |
| Edge card prototype | `liquid_testing/LIQUID_TESTING_HANDOFF.md` WS3 | 5 |
| CLV, Brier, calibration grading | `nba_usage_squeeze/HANDOFF.md` §8 | 6 |

If those projects already have code, import it into this package. If not, build it here once, to their specs.

---

## 4. Stage specs

### Stage 1: Data ingestion

**Sources**

| Feed | Source | Notes |
|---|---|---|
| Sportsbook odds | SportsGameOdds `/v2/events` | NBA moneylines and player points, per book, FanDuel excluded. Free plan: 2,500 events/month, about 10-minute updates. |
| Liquid books | Co-Invest MCP (`search_prediction_markets`, `show_prediction_orderbook`) | Or Hyperliquid's public info API if the testing handoff confirms it returns the same books |
| Injuries and lineups | CourtAI connector if connected in Claude Code; otherwise the official NBA injury report | Status changes are news signals |
| Weather | Skip for NBA (indoor) | Keep the field in the schema for outdoor sports later |

**Every row carries:**
- `source`
- `fetched_at` (UTC)
- `event_id`: a canonical game key, e.g. `2026-12-05_PHI@NYK`, mapped across all sources
- `market_key`
- `quality`: one of `ok`, `stale` (older than 30 minutes), `suspect` (moved 5¢ or more while every other source stayed flat) or `missing` (fewer books than usual)

**Acceptance:** one event maps to one `event_id` across all sources. Unmapped rows go to a `mapping_errors` table; they are never dropped silently.

### Stage 2: Probability benchmark

**Consensus**
- Remove the vig per book with the power method (store multiplicative too).
- Take a weighted median across books, with Pinnacle at 2x where it posts. Require at least 2 priced books.
- For player points, normalize different lines through implied means, as in the usage handoff §6.

**Independent model**
- **Player points v1:** the usage-squeeze model.
- **Game winners v1:** no model. The consensus is the fair value, and each card says "benchmark only."
- **Game winners v2:** a rating-based model with injury adjustments, using on/off and rotation data. Ship v2 only after stage 6 shows the benchmark is calibrated.

**Output per market:** benchmark probability, number of books, model probability (if any), model minus benchmark.

The model never stands alone. A model-only gap with no market support is labeled `model_only` and needs a wider threshold in stage 3.

### Stage 3: Candidate signals

**Keep types separate:** one row per signal type, never merged. They decay differently and are graded differently. A forecast isn't an arb.

| Type | Trigger (v1 defaults, all in config) | Graded by | Status |
|---|---|---|---|
| Arb | Best prices for both sides, across venues, imply under 99% after fees | Whether it still existed at the stage 4 check, and the value locked | v1, logged only (needs accounts on both sides) |
| +EV | Venue ask is at least 2¢ below the benchmark (4¢ for `model_only`) | CLV vs. venue close and benchmark close | v1 |
| Stale line | Benchmark moved 1.5¢ or more in the last 30 minutes; venue moved less than half that | Whether the venue moved toward the benchmark within 30 minutes, plus CLV | v1 |
| News | Injury or lineup status change before the venue moved | Time until the market moved, plus CLV | v1 if injury data is connected |
| Informed flow | Large or historically sharp-wallet fills on Liquid's (on-chain) markets | Price follow-through over the next 30–60 minutes, plus CLV | v2 (needs fill-level data) |

Within each type, rank by net edge after stage 4 costs.

### Stage 4: Execution and risk checks

Every candidate must pass every gate. Record which gate failed, if any.

| Gate | Rule (default) |
|---|---|
| Executable price | Use the ask for buys and the bid for sells, never the mid |
| Depth | Intended size ≤ 25% of the dollars within 1¢ of mid |
| Slippage | Walk-the-book cost for the intended size (testing handoff §5); include it in costs |
| Fees | From Liquid's order preview or docs. If unknown, use a labeled config assumption and print it on the card. |
| Freshness | All quotes under 30 minutes old (under 5 minutes for news signals) |
| Settlement match | Same event and same rules on both sides: overtime included, postponement and void rules. Any mismatch or unknown rule fails. |
| Eligibility | Market open, not past its end time, venue on the allowed list in config |

### Stage 5: Co-Invest edge card

One card per market at T-2h and T-30m. Save it as JSON plus a short markdown render.

| Field | Content |
|---|---|
| Market | Event, side, venue |
| Price | Executable price, spread, dollars within 1¢ |
| No-vig line | Benchmark probability and number of books |
| Fair value | Model probability, or "benchmark only" |
| Net edge | Fair value minus executable price, minus costs |
| Evidence | Signal types that fired, with their numbers; news items with timestamps |
| Risks | Failed or near-failing gates, settlement notes, model-only flag |
| Verdict | "Edge" only if every gate passes; otherwise "No edge," plus the reason |

**Example "no edge" render:**

```
76ers vs Knicks (76ers) on Liquid
Ask 53.3¢ · spread 0.27¢ · $1,746 within 1¢
No-vig consensus 53.6% (4 books) · Fair value: benchmark only
Net edge after costs: +0.1¢
Verdict: NO EDGE (net edge below 2¢ threshold)
```

### Stage 6: Evaluation loop

**Log** every signal and every card, including abstains, before the outcome.

**Grade** after each game, separately for each signal type:
- CLV against the venue's T-5m close and the benchmark close
- Hit rate against the price paid
- Calibration in 10-point buckets
- Brier score and log loss, compared against the benchmark as the baseline

**Feedback** runs weekly. Rohan approves each change first.
- Reweight books by how close their lines land to the close.
- Recalibrate the model once 200+ graded predictions exist.
- Tune thresholds per signal type.
- Retire any signal type with negative average CLV after 100+ signals.

**Weekly report:** signal counts by type, share of "no edge" cards, CLV by type, calibration table, and changes proposed for stage 2.

---

## 5. Storage (DuckDB, append-only)

| Table | Key columns |
|---|---|
| `raw_quotes` | `fetched_at, source, event_id, market_key, book, side, price, line, quality` |
| `liquid_books` | `fetched_at, market_id, outcome_id, side, level, price_c, contracts` |
| `news` | `fetched_at, event_id, player, status_old, status_new, source` |
| `benchmarks` | `ts, event_id, market_key, bench_p, n_books, model_p, model_minus_bench` |
| `signals` | `ts, event_id, market_key, type, raw_edge, details_json` |
| `gate_results` | `ts, signal_id, gate, passed, value, threshold` |
| `edge_cards` | `ts, event_id, market_key, verdict, net_edge, reason, card_json` |
| `results` | `event_id, market_key, outcome, venue_close, bench_close` |
| `grades` | `signal_id, clv_venue, clv_bench, brier, logloss, bucket` |

---

## 6. Commands

```
python -m edge_engine ingest --date 2026-12-05
python -m edge_engine benchmark
python -m edge_engine signals
python -m edge_engine gates
python -m edge_engine cards --at T-2h
python -m edge_engine grade --date 2026-12-05
python -m edge_engine report --week
```

---

## 7. Milestones

| When | Milestone |
|---|---|
| Week 1 | Stages 1–2. Event-ID mapping across sources, FanDuel exclusion test, consensus on a full NBA slate |
| Week 2 | Stages 3–5. +EV and stale-line signals, all gates, first edge cards logged before tip |
| Week 3 | Stage 6. First graded week, weekly report, proposed feedback changes for Rohan to approve |

Run the Liquid testing handoff first or alongside: its depth audit and fee findings set the stage 4 defaults.

---

## 8. Acceptance tests (`pytest`)

- FanDuel exclusion: no FanDuel rows in any table
- No-vig math: -110/-110 gives 0.50/0.50
- Book parser and metrics pass the 76ers vs Knicks fixture in the testing handoff §5
- Usage model reproduces its v0 regression numbers
- A settlement mismatch fails the gate
- One signal row never carries two types
- Fewer than 2 books means abstain, with the reason recorded
- Tables are append-only: an update attempt raises an error

---

## 9. Ask Rohan before

- Any order, including paper
- Spending money or upgrading a data plan
- Adding a venue, sport or data source not listed here
- Applying any stage 6 feedback change
- Sharing reports outside this project

---

## 10. Origin

From Rohan's concept diagram "Sports Edge Engine — a sports intelligence layer that knows when to say 'no edge'" (`CoInvest_Sports_Intel_Layer.html`, Oct 2026). Section 1 reproduces the diagram's six stages and their annotations; sections 2–9 add the build detail.
