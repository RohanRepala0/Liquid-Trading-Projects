"""Stage 1 quality tag on every quote row: ok, stale, suspect or missing.

- stale:   the quote is older than STALE_AFTER_MIN at fetch time
- suspect: this book moved SUSPECT_MOVE_C or more since its previous quote while
           every other book on the same market moved less than FLAT_MOVE_C
- missing: the market has fewer books than usual (the median for that market
           type across this fetch)
One tag per row; precedence suspect > stale > missing > ok.
"""
from __future__ import annotations

from collections import defaultdict
from statistics import median

from cold_start_usage.odds_math import american_to_prob

from .config import FLAT_MOVE_C, STALE_AFTER_MIN, SUSPECT_MOVE_C


def implied_c(price, fmt: str) -> float | None:
    if price is None:
        return None
    if fmt == "american":
        try:
            return 100.0 * american_to_prob(price)
        except ValueError:
            return None
    return 100.0 * float(price)


def market_type(market_key: str) -> str:
    return market_key.split(":", 1)[0]


def tag(rows: list[dict], previous: dict[tuple, float] | None = None) -> list[dict]:
    """Set row['quality'] in place. `previous`: (event_id, market_key, book, side, line) -> implied cents."""
    previous = previous or {}
    # missing: books per (event, market) vs the median for that market type
    books = defaultdict(set)
    for r in rows:
        if r["source"] == "sgo":
            books[(r["event_id"], r["market_key"])].add(r["book"])
    by_type = defaultdict(list)
    for (eid, mk), bs in books.items():
        by_type[market_type(mk)].append(len(bs))
    usual = {t: median(v) for t, v in by_type.items()}
    # suspect: moves since the previous fetch
    moves = defaultdict(dict)
    for r in rows:
        if r["source"] != "sgo":
            continue
        key = (r["event_id"], r["market_key"], r["book"], r["side"], r["line"])
        now_c = implied_c(r["price"], r["price_fmt"])
        if key in previous and now_c is not None:
            moves[(r["event_id"], r["market_key"], r["side"])][r["book"]] = now_c - previous[key]
    suspects = set()
    for (eid, mk, side), by_book in moves.items():
        for book, mv in by_book.items():
            others = [abs(m) for b, m in by_book.items() if b != book]
            if abs(mv) >= SUSPECT_MOVE_C and others and max(others) < FLAT_MOVE_C:
                suspects.add((eid, mk, book))
    for r in rows:
        q = "ok"
        if r["source"] == "sgo":
            if len(books[(r["event_id"], r["market_key"])]) < usual.get(market_type(r["market_key"]), 0):
                q = "missing"
            if r.get("quote_ts") is not None and \
                    (r["fetched_at"] - r["quote_ts"]).total_seconds() / 60 > STALE_AFTER_MIN:
                q = "stale"
            if (r["event_id"], r["market_key"], r["book"]) in suspects:
                q = "suspect"
        elif r.get("one_sided"):
            q = "missing"
        r["quality"] = q
        r.pop("one_sided", None)
    return rows
