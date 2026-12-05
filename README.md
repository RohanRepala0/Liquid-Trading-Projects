# Liquid trading projects

Research on Liquid's sports prediction markets (HIP-4 on Hyperliquid), run from Claude Code. Read-only, apart from paper tests that Rohan confirms one at a time. Nothing here moves money or trades automatically.

| Folder | What it is | Handoff |
|---|---|---|
| [`liquid_sports_test/`](liquid_sports_test/) | Liquid testing: order-book depth over time, Co-Invest tool checks, findings log | [`handoffs/LIQUID_TESTING_HANDOFF.md`](handoffs/LIQUID_TESTING_HANDOFF.md) |
| [`edge_engine/`](edge_engine/) | Sports Edge Engine v1 (NBA): ingest, benchmark, signals, risk gates, edge cards, grading | [`handoffs/SPORTS_EDGE_ENGINE_HANDOFF.md`](handoffs/SPORTS_EDGE_ENGINE_HANDOFF.md) |

The engine's third companion handoff (odds feed, consensus, usage model) lives with that code in [NBA_RFQ_2026_Models](https://github.com/RohanRepala0/NBA_RFQ_2026_Models/blob/main/HANDOFF.md).

| Also here | What it is |
|---|---|
| [`research/`](research/) | [Review of WalrusQuant/sports-modeling-course](research/sports_modeling_course_review.md) and the script that reproduces its numbers against DraftKings' close |
| [`tools/export_dashboard_data.py`](tools/export_dashboard_data.py) | Exports the dashboard's datasets (Liquid vs consensus, depth, edge cards, paper tickets, course results) to `dashboard/out/`, which is gitignored so the paper ledger stays out of this public repo |

## Sports-leader MCP (installed for sessions in this repo)

[`WalrusQuant/sports-leader-mcp`](https://github.com/WalrusQuant/sports-leader-mcp) (MIT) is a keyless MCP server: ESPN schedules, injuries, lineups, rosters and player logs, Kalshi and Polymarket prices, and a historical Parquet export. `.mcp.json` starts it through `tools/sports-leader-mcp.sh`, which pins the reviewed commit (`2b7b9b3`) and builds it on first start (about 10 seconds). New sessions in this repo load it; a session that is already running does not.

**FanDuel guard.** ESPN's odds feed includes FanDuel (provider 37), so `.claude/settings.json` denies the five tools that return sportsbook lines or a cross-book consensus: `get_game_odds`, `get_slate`, `get_scoreboard`, `get_game_summary` and `get_futures`. Use `get_game_preview` (injuries, lineups, Kalshi and Polymarket US prices; it says "No sportsbook lines"), `get_market_odds`, `get_injuries` and `get_team_injuries` instead. The `espn://.../odds` resource is not blocked by those rules: don't read it.

Kalshi and Polymarket prices are shown for reference only. Adding them to the engine as venues needs Rohan's OK (engine handoff, section 9).

## Rules that apply everywhere

- No FanDuel data: any bookmaker ID containing `fanduel` (sportsbook and FanDuel Predicts) is dropped, and tests fail if one reaches storage.
- Public or licensed sources only. No private endpoints.
- Every signal and card is logged before the game, and tables are append-only.
- Keys come from environment variables (`.env` is gitignored) and are never printed.

## Setup

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
pytest
```
