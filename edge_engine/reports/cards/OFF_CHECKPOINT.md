# Cards logged under the wrong checkpoint label

Until 2026-12-06 01:00Z a checkpoint run built a card for every game on the slate, whatever its time to tip, and labelled all of them with the checkpoint that triggered the run. A scheduler event that merged one game's T-30m with the next slate's T-24h also ran the T-30m checkpoint for the next slate. The cards below were logged that way. They stay here and in the `edge_cards` table (both are append-only), but they are not T-2h or T-30m cards. The grader and the dashboard export leave them out with `edge_engine.cards.at_checkpoint` (label within 15 minutes of its nominal time to tip).

| Card | Label | Minutes to tip |
|---|---|---|
| 2026-12-05_MEM@POR_T-2h_20261205T223029Z | T-2h | 270 |
| 2026-12-05_MEM@POR_T-30m_20261206T000115Z | T-30m | 179 |
| 2026-12-06_LAC@MIN_T-30m_20261206T000118Z | T-30m | 1439 |
| 2026-12-06_LAL@OKC_T-30m_20261206T000118Z | T-30m | 1439 |
| 2026-12-06_MIL@UTA_T-30m_20261206T000118Z | T-30m | 1319 |
| 2026-12-06_ORL@CLE_T-30m_20261206T000118Z | T-30m | 1379 |
| 2026-12-06_PHX@HOU_T-30m_20261206T000118Z | T-30m | 1229 |
| 2026-12-06_SAC@DEN_T-30m_20261206T000118Z | T-30m | 1559 |
| 2026-12-06_WAS@NYK_T-30m_20261206T000118Z | T-30m | 1379 |

All nine say NO EDGE. Fixed in two places: `cards.run` builds a named-checkpoint card only for games at that checkpoint, and the scheduler runs the engine only for games whose own T-2h or T-30m is the event. Tests: `test_named_checkpoint_skips_games_not_at_it` and `liquid_sports_test/tests/test_scheduler.py`.

## Missed cards

| Game | Checkpoint | Due | Why |
|---|---|---|---|
| 2026-12-06 MIL@UTA | T-2h | 20:00Z | The 20:00Z sweep was also PHX@HOU's T-30m; the scheduler ran only the first engine checkpoint in a merged sweep. Fixed in 98ab650 (`test_one_sweep_with_two_engine_checkpoints_runs_both`). The book was still snapshotted. |
