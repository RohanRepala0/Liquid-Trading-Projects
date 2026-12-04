# Sports Edge Engine v1 (NBA)

A sports intelligence layer for Liquid's Co-Invest that knows when to say "no edge". Spec: [`handoffs/SPORTS_EDGE_ENGINE_HANDOFF.md`](../handoffs/SPORTS_EDGE_ENGINE_HANDOFF.md).

**Read-only research.** Nothing in this package places, previews or confirms an order, paper included. Paper tests belong to the Liquid testing work, where Rohan confirms each one.

## Status

| Stage | Module | Status |
|---|---|---|
| 1 Ingest | `sources/sgo.py`, `sources/liquid.py`, `events.py`, `quality.py`, `ingest.py` | Week 1: done. News feed pending (see below) |
| 2 Benchmark | `benchmark.py` | Week 1: game winners and player points consensus done. Usage model not wired in yet |
| 3 Signals | | Week 2 |
| 4 Risk gates | | Week 2 (depth, slippage and settlement checks exist in `liquid_sports_test`) |
| 5 Edge cards | | Week 2 |
| 6 Evaluation | | Week 3 |

Latest output: [`reports/slate_2026-12-04_3d.md`](reports/slate_2026-12-04_3d.md).

## Run it (from the repository root)

```bash
pip install -r requirements.txt
export SPORTS_ODDS_API_KEY=...            # or put it in .env (gitignored); never printed or logged
python -m edge_engine ingest --date 2026-12-05 --days 1    # ET slate date
python -m edge_engine benchmark
python -m edge_engine report --date 2026-12-05
pytest
```

`signals`, `gates`, `cards`, `grade` and `report --week` exist as commands and exit with "not built yet" until their week.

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
- **Acceptance tests still to come** with their stages: settlement mismatch fails the gate, and one signal row never carries two types.
