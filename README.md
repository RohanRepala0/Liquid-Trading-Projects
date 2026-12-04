# Liquid trading projects

Research on Liquid's sports prediction markets (HIP-4 on Hyperliquid), run from Claude Code. Read-only, apart from paper tests that Rohan confirms one at a time. Nothing here moves money or trades automatically.

| Folder | What it is | Handoff |
|---|---|---|
| [`liquid_sports_test/`](liquid_sports_test/) | Liquid testing: order-book depth over time, Co-Invest tool checks, findings log | [`handoffs/LIQUID_TESTING_HANDOFF.md`](handoffs/LIQUID_TESTING_HANDOFF.md) |
| [`edge_engine/`](edge_engine/) | Sports Edge Engine v1 (NBA): ingest, benchmark, signals, risk gates, edge cards, grading | [`handoffs/SPORTS_EDGE_ENGINE_HANDOFF.md`](handoffs/SPORTS_EDGE_ENGINE_HANDOFF.md) |

The engine's third companion handoff (odds feed, consensus, usage model) lives with that code in [NBA_RFQ_2026_Models](https://github.com/RohanRepala0/NBA_RFQ_2026_Models/blob/main/HANDOFF.md).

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
