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
