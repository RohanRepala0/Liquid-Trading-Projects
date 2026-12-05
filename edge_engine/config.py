"""Every threshold the engine uses, in one place (handoffs/SPORTS_EDGE_ENGINE_HANDOFF.md)."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
DB_PATH = DATA_DIR / "edge.duckdb"
REPORTS_DIR = ROOT / "reports"

# --- Hard rule 2: no FanDuel data, ever -------------------------------------------------
# Checked at three points: the request (sources/sgo.py request_books), parse time
# (sources/sgo.py flatten) and before storage (store.Store.append, which raises).
EXCLUDED_BOOK_SUBSTRINGS = ("fanduel",)      # sportsbook and FanDuel Predicts


def is_excluded_book(book) -> bool:
    b = str(book or "").strip().lower().replace(" ", "").replace("_", "").replace("-", "")
    return any(s in b for s in EXCLUDED_BOOK_SUBSTRINGS)


# --- Sources ------------------------------------------------------------------------------
LEAGUE = "NBA"
# SportsGameOdds oddIDs: game moneyline and player points over (+ includeOpposingOdds).
# Billing is per event returned, so asking for both costs the same as one.
SGO_ODD_FILTER = "points-home-game-ml-home,points-PLAYER_ID-game-ou-over"
SGO_MAX_EVENTS_PER_CALL = 15                 # a full NBA night is at most 15 games
VENUES_ALLOWED = ("liquid",)                 # stage 4 eligibility; v1 tradeable venue
LIQUID_META_MAX_AGE_H = 3.0                  # reuse a saved outcomeMeta younger than this
LIQUID_REUSE_SWEEP_MIN = 10.0                # reuse a testing-scheduler book younger than this

# --- Stage 1 quality tags -------------------------------------------------------------------
STALE_AFTER_MIN = 30.0                       # quote older than this at fetch time
SUSPECT_MOVE_C = 5.0                         # one book moved this much (no-vig cents)...
FLAT_MOVE_C = 1.0                            # ...while every other source moved less than this
QUALITY_LEVELS = ("ok", "stale", "suspect", "missing")

# --- Stage 2 benchmark ----------------------------------------------------------------------
VIG_METHOD = "power"                         # multiplicative is stored alongside
BOOK_WEIGHTS = {"pinnacle": 2.0}             # weighted median; Pinnacle 2x when it posts
DEFAULT_BOOK_WEIGHT = 1.0
MIN_BOOKS = 2
OVERROUND_RANGE = (0.98, 1.25)               # a book's pair outside this is skipped, with a note
GAME_WINNER_MODEL = None                     # v1: consensus is fair value ("benchmark only")

# --- Stage 3 signals (handoff section 4, stage 3) ---------------------------------------------
# One row per type, never merged. Arb, news and informed flow are listed so a row can name them,
# but v1 only fires +EV and stale-line (arb needs a second venue; news needs an injury feed).
SIGNAL_TYPES = ("arb", "plus_ev", "stale_line", "news", "informed_flow")
PLUS_EV_MIN_C = 2.0                          # venue ask at least this far below fair value
PLUS_EV_MIN_C_MODEL_ONLY = 4.0               # wider when fair value is a model with no market support
STALE_BENCH_MOVE_C = 1.5                     # benchmark moved at least this much...
STALE_WINDOW_MIN = 30.0                      # ...over this window...
STALE_WINDOW_SLACK_MIN = 20.0                # (the earlier benchmark may be up to 50 minutes old)
STALE_VENUE_SHARE = 0.5                      # ...while the venue moved less than half as far

# --- Stage 4 gates ----------------------------------------------------------------------------
TICKET_USD = 250.0                           # intended size for depth and slippage (testing handoff)
DEPTH_BAND_C = 1.0                           # dollars within 1c of mid...
DEPTH_MAX_SHARE = 0.25                       # ...must be at least 4x the ticket
SLIPPAGE_BAND_C = 3.0                        # levels more than 3c past mid are placeholders
FEE_RATE = 0.009                             # fraction of notional, charged on the buy
FEE_SOURCE = ("assumption: 0.90% of notional, as stated by Co-Invest `help` on 2026-12-04; "
              "not yet read from an order preview")
FRESH_MAX_MIN = 30.0
FRESH_MAX_MIN_NEWS = 5.0
NET_EDGE_MIN_C = 2.0                         # net of slippage and fees, under BOTH devig methods
NET_EDGE_MIN_C_MODEL_ONLY = 4.0
NEAR_FAIL_SHARE = 0.8                        # a passing gate within 80% of its limit is listed as a risk
# Settlement: US sportsbook moneylines count overtime, as Liquid's NBA markets do. Postponements are
# the open question: Liquid keeps a market open until its resolution deadline (tip + 90 days), while
# sportsbooks usually void a moneyline on a game that isn't played within a day or two. Until Rohan
# confirms the rules match, the gate treats them as unknown, and unknown fails (handoff: any
# mismatch or unknown rule fails).
BENCHMARK_COUNTED_PLAY = "the full game including overtime"
POSTPONEMENT_RULES_MATCH = None              # None = unknown (fails); True only on Rohan's OK

# --- Stage 5 cards ----------------------------------------------------------------------------
CARD_CHECKPOINTS_MIN = {"T-2h": 120, "T-30m": 30}
CARDS_DIR = REPORTS_DIR / "cards"
