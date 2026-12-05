# sports-modeling-course: what the edge engine should take from it

Review of [WalrusQuant/sports-modeling-course](https://github.com/WalrusQuant/sports-modeling-course) at commit `bcf3292` (2026-12-03), MIT licensed. The numbers below were reproduced here with `research/course_repro.py`, which writes `research/course_vs_close.json`.

**Bottom line.** The course is a clean, honest teaching repo. Its best parts for us are the grading method (lessons 8 and 9) and the evidence it gives on devig choice. Its ratings models do not beat the closing line, and they add nothing once the close is known. Keep fair value as "benchmark only" (the market consensus). Use the models as cross-checks, never as signals.

## What the repo is

- Nine [marimo](https://marimo.io) notebooks (`lessons/`), each with a plain-English guide (`guides/`). There are also two helper modules: `course/ratings.py` (Elo, walk-forward offense/defense ratings, season environment) and `course/data.py`.
- Frozen data in `data/`:
  - Regular-season scores for MLB 2026, NBA 2025-26, NFL 2025 and NHL 2026, copied from the public [sportsleader-data](https://github.com/WalrusQuant/sportsleader-data) releases, with SHA-256s in `data/snapshot.json`.
  - An NBA player game log.
  - DraftKings closing moneylines taken from ESPN's game-summary pickcenter. NBA has 974 numeric closes out of 1,231 games.

| Lesson | One line |
|---|---|
| 1. Ratings and win chance | A rating gap becomes a win chance through a logistic curve. The first rating is average scoring margin. |
| 2. Updating a rating | Elo: start at 1500, then step after each game by K × (result − expected). |
| 3. Home, rest and back-to-backs | Measures home edge and margin by days of rest from the scores. |
| 4. Bayesian updating | A Beta prior (imaginary wins and losses) pulls small-sample win rates toward 0.5. |
| 5. Margin and total | Offense and defense ratings predict a score, not just a winner. Margin and total follow from them. |
| 6. Player ratings | NBA player log: plus/minus, and how a team does with a player in or out. |
| 7. Simulating a season | Monte Carlo over the schedule turns game chances into season records. |
| 8. Checking a model | Walk forward in time. Score with log loss and Brier, and compare calibration bins against baselines. |
| 9. Grading against the closing line | Puts the model's pregame chance next to the DraftKings no-vig close on the same games. |

## Reproduced numbers (NBA 2025-26, the 974 games with a numeric close)

Log loss is clipped at 0.1%/99.9%. Lower is better.

| Source | Full season LL | Full season Brier | From 2026-01-15 LL (628 games) | Brier |
|---|---|---|---|---|
| Points model (walk-forward) | 0.6060 | 0.2085 | 0.5805 | 0.1964 |
| Elo, K=20 (538-style) | 0.6077 | 0.2100 | 0.5754 | 0.1950 |
| Elo, course defaults | 0.6071 | 0.2094 | 0.5758 | 0.1948 |
| DK close, multiplicative devig | 0.5710 | 0.1948 | 0.5223 | 0.1736 |
| DK close, additive devig | 0.5704 | 0.1948 | 0.5196 | 0.1729 |
| DK close, power devig | **0.5703** | 0.1948 | **0.5182** | **0.1726** |
| DK close, Shin devig | 0.5704 | 0.1948 | 0.5196 | 0.1729 |

- **The close beats every model.** It wins by 0.036 log loss over the full season and by 0.057 from mid-January. That gap is large: a model needs to close most of it before it could find edges against a sharp book.
- **The model adds no information beyond the close.** In a logistic regression of the result on logit(close) and logit(model), the close coefficient is 1.047 ± 0.152 and the model coefficient 0.03 ± 0.23. The close alone has slope 1.064 ± 0.082, so it is close to calibrated.
- **Backing the model where it disagrees with the close loses money.** Over 377–849 bets, the loss is 11–23% at DraftKings' price and 7–19% even at the no-vig price. This holds at every disagreement threshold from 2 to 10 points.
- **Season environment:**
  - Home teams won 55.4% of games.
  - The home edge was +1.73 points of margin.
  - The margin standard deviation was 16.4.
  - The average total was 231.2.

## What to take, by engine stage

| Engine stage | Take | Why |
|---|---|---|
| 2. Benchmark | **Keep power devig as primary.** Keep requiring +EV under both power and multiplicative. | Power scored best on the second half (0.5182 vs 0.5223 multiplicative). Over the full season the four methods are within 0.0007. Requiring both methods to agree costs little and guards against picking a method after the fact. Caveat: this is one book's two-way NBA moneyline, not our six-book median. |
| 3. Signals | **No model-based fair value.** `GAME_WINNER_MODEL` stays unset, and the 4¢ `model_only` threshold stays unused. | The information test and the back-the-model losses above. |
| 3. Signals (checks) | **Elo or the points model as a mapping-error detector.** Flag any event where the benchmark and the model disagree by more than about 25 points. | A swapped home and away, or a wrong Liquid outcome index, shows up as a huge disagreement. This catches it without making the model a signal. |
| 3. News signal | **Lesson 6's played-vs-out comparison** sizes how far a price should move when a starter is ruled out. | It gives the news signal a prior for the size of the move, once MCP injuries are wired in. It does not decide direction. The injury report does that. |
| 3. Rest | **Don't build a rest or back-to-back signal.** | Lesson 3's effect is real in the scores but already in the close, which is calibrated. |
| 6. Grading (Week 3) | **Copy lesson 8 and 9's method into `grade`:** walk-forward only; log loss with the 0.1%/99.9% clip and Brier; calibration bins; baselines of coin flip, home rate and the close. Report the gap to the close, not raw accuracy. | It is the right yardstick and already proven on this data. Our cards log the benchmark before tip, so grading is a join on results. |
| Paper props (NBA_RFQ) | **Lesson 4's Beta shrinkage** for player usage and rate estimates with few games. | Our paper tickets won 35 against an expected 45.2, a sign the prices were too confident. Shrinkage toward the league rate is the cheapest fix to test. |

## What not to take

- **A ratings model as fair value.** The numbers above rule it out for game moneylines against a sharp close.
- **Lesson 7's season simulation, for now.** It is not needed for game markets. Liquid does list champion outcomes, so it could price futures later. Adding a market type needs Rohan's OK.
- **Bulk lesson code.** We import `course/ratings.py` from a separate clone at run time, and only for research. Nothing in the engine depends on it.

## Licensing and data provenance

- **Code** is MIT, Copyright (c) 2026 WalrusQuant. We have copied no code into this repo. If we do, the file keeps the MIT notice.
- **Scores** come from public sportsleader-data releases (ESPN-derived), with the checksums recorded in the course's `data/snapshot.json`.
- **Closing lines** are DraftKings only, from ESPN's pickcenter. There is no FanDuel data in these files. The course's `draftkings_close_home_prob` uses multiplicative devig. `course_repro.py` recomputes all four methods from the raw American odds.
- **None of the course's data enters `edge_engine/data/edge.duckdb`.** It stays in `research/`.

## Adoption order

1. **Stage 6 grader** using lessons 8–9's metrics (Week 3 build).
2. **Elo mapping-error check** in stage 2, logging a warning and abstaining when tripped.
3. **Played-vs-out move sizes** for the news signal, after injuries are wired in from the sports-leader MCP.
4. **Beta shrinkage** in the NBA_RFQ prop model, tested on the 79 paper tickets before any change ships. Applying a stage 6 feedback change needs Rohan's OK.

## Rerun

```bash
git clone https://github.com/WalrusQuant/sports-modeling-course /home/user/walrusquant/sports-modeling-course
pip install polars
COURSE_REPO=/home/user/walrusquant/sports-modeling-course python -I research/course_repro.py
```
