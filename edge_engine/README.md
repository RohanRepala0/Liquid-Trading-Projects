# Sports Edge Engine v1 (NBA)

A sports intelligence layer for Liquid's Co-Invest that knows when to say "no edge". Spec: [`handoffs/SPORTS_EDGE_ENGINE_HANDOFF.md`](../handoffs/SPORTS_EDGE_ENGINE_HANDOFF.md).

**Read-only research.** Nothing in this package places, previews or confirms an order, paper included. Paper tests belong to the Liquid testing work, where Rohan confirms each one.

## Status

| Stage | Module | Status |
|---|---|---|
| 1 Ingest | `sources/sgo.py`, `sources/liquid.py`, `events.py`, `quality.py`, `ingest.py` | Week 1: done. News feed pending (see below) |
| 2 Benchmark | `benchmark.py` | Week 1: game winners and player points consensus done. Usage model not wired in yet |
| 3 Signals | `signals.py` (inputs from `state.py`) | Week 2: +EV and stale-line done, one type per row. Arb, news and informed flow not fired yet |
| 4 Risk gates | `gates.py` | Week 2: all eight gates done; every result is logged with its value and threshold |
| 5 Edge cards | `cards.py` | Week 2: one card per market as JSON plus markdown under `reports/cards/<ET date>/`, logged before tip |
| 6 Evaluation | | Week 3 |

Latest output: [`reports/slate_2026-12-04_3d.md`](reports/slate_2026-12-04_3d.md).

## Run it (from the repository root)

```bash
pip install -r requirements.txt
export SPORTS_ODDS_API_KEY=...            # or put it in .env (gitignored); never printed or logged
python -m edge_engine ingest --date 2026-12-05 --days 1    # ET slate date
python -m edge_engine benchmark
python -m edge_engine cards --at T-2h --date 2026-12-05  # stages 3-5 on the stored data
python -m edge_engine checkpoint --date 2026-12-05 --at T-30m   # ingest + benchmark + cards
python -m edge_engine report --date 2026-12-05
pytest
```

The WS1 snapshot scheduler (`python -m liquid_sports_test.cli run`) calls `checkpoint` right after its T-2h and T-30m sweeps, so cards are logged before every tip without anyone running them. `grade` and `report --week` are stage 6 (Week 3) and exit with "not built yet".

### Stage 3-5 rules, as built

| | Rule |
|---|---|
| +EV | Liquid's best ask is at least 2¢ below fair value under **both** devig methods (4¢ if `model_only`) |
| Stale line | Benchmark moved at least 1.5¢ over 30 minutes (the earlier benchmark may be up to 50 minutes old) and Liquid's mid followed less than half of it; the signal is on the side whose fair value rose |
| Executable price | The ask, never the mid. Buying the outcome-1 team walks the mirrored outcome-0 book |
| Depth | $250 ticket at most 25% of the dollars within 1¢ of mid |
| Slippage | Walk the book; the ticket must fill within 3¢ of mid. The average fill is the cost basis |
| Fees | 0.90% of notional, **a labeled assumption** from Co-Invest `help` until an order preview confirms it; printed on every card |
| Freshness | Liquid book and benchmark inputs under 30 minutes old (5 for news) |
| Settlement | Liquid's counted play must equal the sportsbooks' ("the full game including overtime"), its scheduled start within 3 hours of the sportsbook tip, and the postponement rules must be confirmed. **They are not yet**, so this gate fails on every card: see below |
| Eligibility | Before tip, market in the latest Liquid listing and before its resolution deadline, venue allowed |
| Net edge | Fair value minus average fill minus fee, the lower of the two devig methods, at least 2¢ (4¢ `model_only`) |
| Verdict | "EDGE" only when every gate passes on the card's side; otherwise "NO EDGE" plus every failed gate |

**The postponement question (Rohan's call).** Liquid keeps an NBA market open until its resolution deadline, 90 days after tip. US sportsbooks usually void a moneyline on a game not played within a day or two. The handoff says any unknown or mismatched rule fails the settlement gate, so `POSTPONEMENT_RULES_MATCH = None` in `config.py` and no card can say "EDGE" until that is set to `True`. NBA postponements are rare, so the practical risk is small, but the switch is a judgment for Rohan, not the code.

## What it reuses

| Piece | From |
|---|---|
| SportsGameOdds client: rate limit, retries, fail-closed monthly budget guard, book allowlist, removal of precomputed consensus fields | `cold_start_usage.sgo_client` (NBA_RFQ_2026_Models, pinned in `requirements.txt`) |
| Power / multiplicative devig, weighted median, player-points consensus through implied means | `cold_start_usage.odds_math`, `cold_start_usage.consensus` |
| Player-prop oddID parsing, SGO teamID to tricode | `cold_start_usage.ingest`, `cold_start_usage.config` |
| Hyperliquid client, outcomeMeta parsing, book parser and validator | `liquid_sports_test` (this repo) |

## How the hard rules are enforced

| Rule | Where |
|---|---|
| No orders | No order code exists here; the package never imports Co-Invest |
| No FanDuel, three checks | Request: `sources/sgo.py request_books`. Parse: `sources/sgo.py flatten`. Storage: `store.Store.append` raises `FanDuelLeak` on any row mentioning it. Test: `test_no_excluded_book_row_reaches_any_table` |
| No aggregator consensus | SGO's `fairOdds` / `bookOdds` fields are dropped by the reused client and never read |
| Public or licensed sources | SportsGameOdds (licensed API key), Hyperliquid's documented public info endpoint |
| Abstain by default | Fewer than 2 usable books gives `bench_p` NULL plus `abstain_reason` |
| Log before outcome, append-only | `Store.query` / `Store.execute` refuse UPDATE, DELETE, DROP, ALTER, TRUNCATE, INSERT OR REPLACE and the rest; tested |
| Secrets | The key comes from the environment through the reused client, which never puts it in a URL, log or repr |

## Decisions worth knowing

- **`event_id`** is the ET date of tip plus `AWAY@HOME`, e.g. `2026-12-04_PHI@ATL`. SportsGameOdds says which team is home, so sportsbook events define the key. A Liquid market joins on the same two teams and a tip within 3 hours, and its home outcome is read from that match. On Dec 4-5 all 4 matched games had outcome 0 = home, but the code never assumes it.
- **Quality tags.** `stale` and `suspect` quotes never enter a benchmark. `missing` (fewer books than usual) is a flag only.
- **Liquid books** are fetched only for games that mapped, and a book the testing scheduler fetched in the last 10 minutes is reused. Hyperliquid answered HTTP 429 to this session's shared outbound IP several times on Dec 4.
- **SportsGameOdds raw responses** are kept locally (`data/raw/sgo/`, gitignored) because they are licensed data. Liquid's public books are committed under `data/raw/liquid/`.

## Not done yet

- **News.** SportsGameOdds player records carry no injury status, so `news` stays empty. Next source: CourtAI's injury tools (when run inside Claude Code) or the official NBA injury report.
- **Usage model** as stage 2's independent model for player points, and its v0 regression test.
- **News signals.** The sports-leader MCP (installed for sessions in this repo) gives ESPN injuries and lineups through `get_game_preview`; wiring that into `news` is next.
- **Arb and informed flow** (need a second venue, and fill-level data).
- **Fees from an order preview** (testing handoff WS5) to replace the 0.90% assumption.
