"""Stage 2: no-vig consensus benchmark (and the independent model, when there is one).

Game winners (v1): per book, pair home and away moneylines, remove the vig with
the power method (multiplicative stored too), then take the weighted median of
the home probability (Pinnacle 2x). The consensus is the fair value: every row
says "benchmark only".

Player points: the usage project's consensus (cold_start_usage.consensus), which
normalizes different lines through implied means. Its model hookup comes later;
those rows say so.

Quotes tagged stale or suspect in stage 1 never enter a benchmark. Fewer than
MIN_BOOKS priced books means abstain, with the reason recorded.
"""
from __future__ import annotations

from datetime import datetime

import pandas as pd
from cold_start_usage.consensus import build_consensus, weighted_median
from cold_start_usage.odds_math import american_to_prob, devig, overround

from .config import BOOK_WEIGHTS, DEFAULT_BOOK_WEIGHT, MIN_BOOKS, OVERROUND_RANGE, VIG_METHOD

EXCLUDED_QUALITY = ("stale", "suspect")


def _usable(df: pd.DataFrame, notes: list[str]) -> pd.DataFrame:
    for book, grp in df[df.quality.isin(EXCLUDED_QUALITY)].groupby("book"):
        notes.append(f"{book}: {grp.quality.iloc[0]}")
    return df[~df.quality.isin(EXCLUDED_QUALITY) & df.available.fillna(False).astype(bool)
              & df.price.notna()]


def game_winner(rows: pd.DataFrame, *, event_id: str, as_of: datetime, min_books: int = MIN_BOOKS) -> list[dict]:
    """`rows`: one fetch's 'ml' quotes for one event. Returns benchmark rows for home and away."""
    notes: list[str] = []
    use = _usable(rows, notes)
    per_book = []
    for book, grp in use.groupby("book", sort=True):
        h, a = grp[grp.side == "home"], grp[grp.side == "away"]
        if h.empty or a.empty:
            notes.append(f"{book}: one side only")
            continue
        ph, pa = float(h.price.iloc[-1]), float(a.price.iloc[-1])
        if ph == 100 and pa == 100:
            notes.append(f"{book}: placeholder +100/+100")
            continue
        q = [american_to_prob(ph), american_to_prob(pa)]
        lo, hi = OVERROUND_RANGE
        if not lo <= overround(q) <= hi:
            notes.append(f"{book}: overround {overround(q):.3f} outside {lo}-{hi}")
            continue
        per_book.append((book, devig(q, VIG_METHOD)[0], devig(q, "multiplicative")[0],
                         BOOK_WEIGHTS.get(book, DEFAULT_BOOK_WEIGHT)))
    n = len(per_book)
    p = pm = None
    reason = None
    if n >= min_books:
        p = weighted_median([b[1] for b in per_book], [b[3] for b in per_book])
        pm = weighted_median([b[2] for b in per_book], [b[3] for b in per_book])
    else:
        reason = f"only {n} priced book(s), need {min_books}"
    fetched = rows.fetched_at.max() if len(rows) else None
    base = {"ts": as_of, "event_id": event_id, "market_key": "ml", "n_books": n,
            "books": ",".join(b[0] for b in per_book), "line": None, "bench_mean": None,
            "model_p": None, "model_minus_bench": None, "model_label": "benchmark only",
            "abstain_reason": reason, "notes": "; ".join(notes) or None, "inputs_fetched_at": fetched}
    return [{**base, "side": "home", "bench_p": p, "bench_p_mult": pm},
            {**base, "side": "away", "bench_p": None if p is None else 1 - p,
             "bench_p_mult": None if pm is None else 1 - pm}]


def _naive(ts):
    if ts is None or pd.isna(ts):
        return None
    return pd.Timestamp(ts).tz_convert("UTC").tz_localize(None) if pd.Timestamp(ts).tzinfo else pd.Timestamp(ts)


def player_points(rows: pd.DataFrame, *, event_id: str, as_of: datetime, min_books: int = MIN_BOOKS) -> list[dict]:
    """`rows`: one fetch's 'pts:<player>' quotes for one event. One benchmark row per player."""
    out = []
    for market_key, grp in rows.groupby("market_key", sort=True):
        notes: list[str] = []
        use = _usable(grp, notes)
        frame = pd.DataFrame({
            "book": use.book, "side": use.side, "line": use.line, "odds_american": use.price,
            "available": use.available, "is_main_line": use.is_main_line,
            "quote_ts": [_naive(t) for t in use.quote_ts], "stat": "points"})
        cons = build_consensus(frame, _naive(as_of).to_pydatetime(), event_id=event_id,
                               player_id=market_key.split(":", 1)[1], snapshot_ts=_naive(grp.fetched_at.max()),
                               method=VIG_METHOD, weights=BOOK_WEIGHTS, min_books=min_books,
                               max_age_min=float("inf"))   # stale quotes were removed above
        out.append({
            "ts": as_of, "event_id": event_id, "market_key": market_key, "side": "over",
            "bench_p": None if cons.abstain_reason else cons.p_over, "bench_p_mult": None,
            "n_books": cons.n_books, "books": cons.book_list(), "line": cons.line,
            "bench_mean": cons.mean, "model_p": None, "model_minus_bench": None,
            "model_label": "usage model not wired in yet", "abstain_reason": cons.abstain_reason,
            "notes": "; ".join(notes + cons.notes) or None, "inputs_fetched_at": grp.fetched_at.max()})
    return out


def latest_quotes(store, source: str = "sgo") -> pd.DataFrame:
    """Every event's most recent fetch of quotes from one source."""
    return store.query("""
        SELECT q.* FROM raw_quotes q
        JOIN (SELECT event_id, max(fetched_at) AS f FROM raw_quotes WHERE source = ? GROUP BY event_id) l
          ON q.event_id = l.event_id AND q.fetched_at = l.f
        WHERE q.source = ?""", [source, source])


def run(store, as_of: datetime) -> dict:
    q = latest_quotes(store, "sgo")
    rows: list[dict] = []
    for eid, grp in q.groupby("event_id", sort=True):
        ml = grp[grp.market_key == "ml"]
        if len(ml):
            rows += game_winner(ml, event_id=eid, as_of=as_of)
        pts = grp[grp.market_key.str.startswith("pts:")]
        if len(pts):
            rows += player_points(pts, event_id=eid, as_of=as_of)
    for r in rows:
        if r.get("inputs_fetched_at") is not None:
            r["inputs_fetched_at"] = pd.Timestamp(r["inputs_fetched_at"]).to_pydatetime()
    store.append("benchmarks", rows)
    ml = [r for r in rows if r["market_key"] == "ml" and r["side"] == "home"]
    pts = [r for r in rows if r["market_key"] != "ml"]
    return {"events": q.event_id.nunique(), "ml_priced": sum(r["bench_p"] is not None for r in ml),
            "ml_abstain": sum(r["bench_p"] is None for r in ml),
            "pts_priced": sum(r["bench_p"] is not None for r in pts),
            "pts_abstain": sum(r["bench_p"] is None for r in pts)}
