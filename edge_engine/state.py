"""What stages 3-5 need to know about one game-winner market at one moment, read from the store.

Everything is "as of" a given time, so a card can be rebuilt later from the same tables. Only rows
written at or before `now` are used.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta

import pandas as pd

from liquid_sports_test.parse_book import Book, Level
from liquid_sports_test.snapshot import latest_saved_outcome_meta

from .config import STALE_WINDOW_MIN, STALE_WINDOW_SLACK_MIN
from .sources import liquid as liquid_src

SIDES = ("home", "away")


@dataclass
class SideBench:
    p_power: float
    p_mult: float
    n_books: int
    ts: datetime
    inputs_fetched_at: datetime | None
    model_p: float | None = None
    model_label: str | None = None
    books: str | None = None


@dataclass
class MarketState:
    event_id: str
    home: str
    away: str
    tip_utc: datetime
    liquid_market_id: str
    home_outcome: str                       # Liquid outcome id ("0" or "1") that is the home team
    now: datetime
    title: str | None = None
    book: Book | None = None                # Liquid outcome-0 book
    book_fetched_at: datetime | None = None
    bench: dict[str, SideBench] = field(default_factory=dict)
    bench_abstain: str | None = None
    # stale-line inputs: the home side's benchmark and Liquid mid about STALE_WINDOW_MIN earlier
    bench_then: float | None = None
    bench_then_ts: datetime | None = None
    venue_then_mid: float | None = None     # outcome-0 mid, cents
    venue_then_ts: datetime | None = None
    settlement: dict = field(default_factory=dict)

    def outcome_of(self, side: str) -> str:
        if side not in SIDES:
            raise ValueError(side)
        return self.home_outcome if side == "home" else ("1" if self.home_outcome == "0" else "0")

    def side_book(self, side: str) -> Book | None:
        """The book you buy `side` from: outcome 0's book, or its mirror for outcome 1."""
        if self.book is None:
            return None
        return self.book if self.outcome_of(side) == "0" else self.book.mirrored()

    def team(self, side: str) -> str:
        return self.home if side == "home" else self.away


def _utc(x) -> datetime | None:
    if x is None or (isinstance(x, float) and pd.isna(x)) or x is pd.NaT:
        return None
    t = pd.Timestamp(x)
    if pd.isna(t):
        return None
    return (t.tz_localize("UTC") if t.tzinfo is None else t.tz_convert("UTC")).to_pydatetime()


def book_from_rows(rows: pd.DataFrame, market_id: str | None = None) -> Book | None:
    if rows.empty:
        return None
    rows = rows.sort_values("level")
    bids = [Level(float(r.price_c), float(r.contracts)) for r in rows[rows.side == "bid"].itertuples()]
    asks = [Level(float(r.price_c), float(r.contracts)) for r in rows[rows.side == "ask"].itertuples()]
    outcome = str(rows.outcome_id.iloc[0]) if "outcome_id" in rows else "0"
    return Book(bids=bids, asks=asks, market_id=market_id, outcome_id=outcome, source="hl_public")


def _mid(book: Book | None) -> float | None:
    if book is None or not book.bids or not book.asks:
        return None
    return (book.bids[0].price_c + book.asks[0].price_c) / 2.0


def settlement_by_market(now: datetime) -> dict[str, dict]:
    """Liquid's published rules per market id, from the newest saved outcomeMeta (no network)."""
    saved = []
    mine = liquid_src._saved_meta_candidates()
    if mine:
        saved.append(mine[-1])
    theirs = latest_saved_outcome_meta()
    if theirs:
        saved.append(theirs[1])
    if not saved:
        return {}
    path = sorted(saved, key=lambda p: p.name)[-1]
    meta = liquid_src.read_meta(path)
    out = {}
    for m in liquid_src.markets(meta, now - timedelta(days=3), now + timedelta(days=14)):
        out[str(m.market_id)] = {
            "counted_play": m.counted_play, "official_source": m.official_source,
            "scheduled_start": m.tip_utc.isoformat() if m.tip_utc else None,
            "resolution_deadline": m.resolution_deadline.isoformat() if m.resolution_deadline else None,
            "meta_file": path.name,
        }
    return out


def load(store, now: datetime, *, event_ids: list[str] | None = None,
         settlement: dict[str, dict] | None = None) -> list[MarketState]:
    """One MarketState per game that is mapped on both sides and has not tipped yet."""
    q = """select * from event_map where ts <= ?
           qualify row_number() over (partition by event_id, source order by ts desc) = 1"""
    em = store.query(q, [now])
    if em.empty:
        return []
    sgo = em[em.source == "sgo"].set_index("event_id")
    liq = em[em.source == "liquid"].set_index("event_id")
    ids = [e for e in sgo.index if e in liq.index and (event_ids is None or e in event_ids)]
    if settlement is None:
        settlement = settlement_by_market(now)

    bench = store.query("""select * from benchmarks where market_key = 'ml' and ts <= ?
        qualify row_number() over (partition by event_id, side order by ts desc) = 1""", [now])
    lo = now - timedelta(minutes=STALE_WINDOW_MIN + STALE_WINDOW_SLACK_MIN)
    hi = now - timedelta(minutes=STALE_WINDOW_MIN)
    then = store.query("""select * from benchmarks where market_key = 'ml' and side = 'home'
        and bench_p is not null and ts between ? and ?
        qualify row_number() over (partition by event_id order by ts desc) = 1""", [lo, hi])
    books = store.query("""select * from liquid_books where fetched_at <= ? and event_id is not null
        and fetched_at = (select max(b2.fetched_at) from liquid_books b2
                          where b2.event_id = liquid_books.event_id and b2.fetched_at <= ?)""", [now, now])

    out = []
    for eid in ids:
        s, l = sgo.loc[eid], liq.loc[eid]
        tip = _utc(s.tip_utc)
        if tip is None or tip <= now:
            continue                                    # log before outcome: no cards after tip
        st = MarketState(event_id=eid, home=s.home, away=s.away, tip_utc=tip,
                         liquid_market_id=str(l.source_key), home_outcome=str(l.liquid_home_outcome),
                         now=now, title=l.title, settlement=settlement.get(str(l.source_key), {}))
        b = bench[bench.event_id == eid]
        for side in SIDES:
            r = b[b.side == side]
            if r.empty:
                continue
            r = r.iloc[0]
            if pd.isna(r.bench_p):
                st.bench_abstain = r.abstain_reason or "no benchmark"
                continue
            st.bench[side] = SideBench(
                p_power=float(r.bench_p), p_mult=float(r.bench_p_mult), n_books=int(r.n_books),
                ts=_utc(r.ts), inputs_fetched_at=_utc(r.inputs_fetched_at),
                model_p=None if pd.isna(r.model_p) else float(r.model_p),
                model_label=r.model_label, books=r.books)
        bk = books[books.event_id == eid]
        if not bk.empty:
            st.book = book_from_rows(bk, st.liquid_market_id)
            st.book_fetched_at = _utc(bk.fetched_at.iloc[0])
        t = then[then.event_id == eid]
        if not t.empty:
            st.bench_then, st.bench_then_ts = float(t.bench_p.iloc[0]), _utc(t.ts.iloc[0])
            # Liquid's mid at that time: the newest book at or before it, no more than 15 minutes older
            vb = store.query("""select * from liquid_books where event_id = ? and fetched_at <= ?
                and fetched_at >= ? and fetched_at = (select max(fetched_at) from liquid_books
                where event_id = ? and fetched_at <= ?)""",
                             [eid, st.bench_then_ts, st.bench_then_ts - timedelta(minutes=15),
                              eid, st.bench_then_ts])
            if not vb.empty:
                st.venue_then_mid = _mid(book_from_rows(vb))
                st.venue_then_ts = _utc(vb.fetched_at.iloc[0])
        out.append(st)
    return sorted(out, key=lambda m: (m.tip_utc, m.event_id))
