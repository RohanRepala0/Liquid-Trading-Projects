"""Stage 1 run: fetch both sources, map events, tag quality, append to storage.

Every row carries source, fetched_at (UTC), event_id, market_key and quality.
Raw responses are written before anything is parsed.
"""
from __future__ import annotations

import json
from datetime import date, datetime, timezone

from .config import ROOT
from .events import map_events
from .quality import implied_c, tag
from .sources import liquid as liquid_src
from .sources import sgo as sgo_src
from .timeutil import et_day_bounds, utcnow

REPO = ROOT.parent


def _rel(path) -> str:
    try:
        return str(path.relative_to(REPO))
    except ValueError:
        return str(path)


def previous_sgo_prices(store) -> dict[tuple, float]:
    from .benchmark import latest_quotes
    prev = latest_quotes(store, "sgo")
    out = {}
    for r in prev.itertuples():
        c = implied_c(r.price, r.price_fmt)
        if c is not None:
            line = None if r.line is None or r.line != r.line else float(r.line)
            out[(r.event_id, r.market_key, r.book, r.side, line)] = c
    return out


def last_statuses(store) -> dict[tuple, str]:
    df = store.query("""SELECT event_id, player_id, arg_max(status_new, fetched_at) AS s
                        FROM news GROUP BY event_id, player_id""")
    return {(r.event_id, r.player_id): r.s for r in df.itertuples()}


def liquid_quote_rows(m, book, eid: str, home_outcome: str, fetched_at: datetime, raw: str) -> list[dict]:
    """Best bid and ask for each side as probabilities. Outcome 1 is outcome 0's mirror."""
    bid0 = book.bids[0].price_c if book.bids else None
    ask0 = book.asks[0].price_c if book.asks else None
    flip = lambda c: None if c is None else 100.0 - c   # noqa: E731
    o1_bid, o1_ask = flip(ask0), flip(bid0)
    home_bid, home_ask = (bid0, ask0) if home_outcome == "0" else (o1_bid, o1_ask)
    away_bid, away_ask = (o1_bid, o1_ask) if home_outcome == "0" else (bid0, ask0)
    t = datetime.fromtimestamp(book.exchange_time_ms / 1000, timezone.utc) if book.exchange_time_ms else fetched_at
    rows = []
    for side, bid, ask in (("home", home_bid, home_ask), ("away", away_bid, away_ask)):
        for fmt, c in (("prob_bid", bid), ("prob_ask", ask)):
            rows.append({"fetched_at": fetched_at, "source": "liquid", "event_id": eid, "market_key": "ml",
                         "book": "liquid", "side": side, "price": None if c is None else c / 100.0,
                         "line": None, "price_fmt": fmt, "quote_ts": t, "source_event_id": m.market_id,
                         "player_id": None, "available": c is not None, "is_main_line": True,
                         "raw_path": raw, "one_sided": bid0 is None or ask0 is None})
    return rows


def liquid_level_rows(book, eid: str | None, fetched_at: datetime, raw: str) -> list[dict]:
    rows = []
    for side, levels in (("bid", book.bids), ("ask", book.asks)):
        ns = book.orders_per_level.get(side) or []
        for i, lv in enumerate(levels):
            rows.append({"fetched_at": fetched_at, "market_id": book.market_id, "outcome_id": "0",
                         "side": side, "level": i, "price_c": lv.price_c, "contracts": lv.contracts,
                         "n_orders": ns[i] if i < len(ns) else None, "event_id": eid, "raw_path": raw})
    return rows


def run(store, dates: list[date], *, now: datetime | None = None, use_sgo: bool = True,
        use_liquid: bool = True, sgo_client=None, hl_client=None) -> dict:
    now = now or utcnow()
    start = max(et_day_bounds(min(dates))[0], now)
    end = et_day_bounds(max(dates))[1]
    summary: dict = {"window": f"{start:%Y-%m-%d %H:%MZ} to {end:%Y-%m-%d %H:%MZ}"}
    fetch_log: list[dict] = []

    sgo_events = []
    if use_sgo and start < end:
        if sgo_client is None:
            from cold_start_usage.sgo_client import SGOClient
            sgo_client = SGOClient()
        result = sgo_src.fetch(sgo_client, start, end)
        raw = sgo_src.save_raw(result.events, now)
        sgo_events = [sgo_src.flatten(e, now, _rel(raw)) for e in result.events]
        dropped = sum(e.dropped_books for e in sgo_events)
        fetch_log.append({"ts": now, "source": "sgo", "endpoint": "/events/",
                          "params_json": json.dumps(sgo_src.slate_params(start, end), sort_keys=True),
                          "objects": result.objects, "books_dropped": dropped, "raw_path": _rel(raw),
                          "note": f"month objects used before call: {result.usage_before.objects_used}; "
                                  f"off-allowlist book ids removed by the client: {result.off_list_books}"})
        summary.update(sgo_events=len(sgo_events), sgo_objects=result.objects,
                       sgo_month_used_before=result.usage_before.objects_used,
                       excluded_books_dropped_at_parse=dropped)

    mkts, books, books_path = [], {}, None
    if use_liquid and start < end:
        from liquid_sports_test.hl_client import HLClient
        hl_client = hl_client or HLClient()
        meta, meta_path, how = liquid_src.load_meta(hl_client, now)
        mkts = liquid_src.markets(meta, start, end)
        summary.update(liquid_markets=len(mkts), outcome_meta=how)

    map_rows, map_errors, sgo_ids, liq_ids = map_events(sgo_events, mkts, now)
    home_outcome = {r["source_key"]: r["liquid_home_outcome"] for r in map_rows if r["source"] == "liquid"}

    if mkts:
        # Only mapped markets: an unmapped one has no benchmark to compare with (it is in
        # mapping_errors, and the testing scheduler still records its book).
        want = [m for m in mkts if m.market_id in liq_ids]
        books_path, books, errors = liquid_src.fetch_books(hl_client, want, now)
        fetch_log.append({"ts": now, "source": "liquid", "endpoint": "l2Book",
                          "params_json": json.dumps([m.market_id for m in want]), "objects": len(books),
                          "books_dropped": 0, "raw_path": _rel(books_path),
                          "note": f"outcomeMeta {how}: {meta_path.name}"
                                  + (f"; errors: {errors}" if errors else "")})
        summary.update(liquid_books=sum(b is not None for b in books.values()), liquid_errors=errors)

    quotes: list[dict] = []
    news: list[dict] = []
    statuses = last_statuses(store)
    for ev in sgo_events:
        eid = sgo_ids.get(ev.source_key)
        if eid is None:
            continue                      # recorded in mapping_errors with its quote count
        for q in ev.quotes:
            quotes.append({**q, "event_id": eid})
        for p in ev.players:
            if p["status"] is None:
                continue
            old = statuses.get((eid, p["player_id"]))
            if old != p["status"]:
                news.append({"fetched_at": now, "event_id": eid, "player": p["player"], "status_old": old,
                             "status_new": p["status"], "source": "sgo", "player_id": p["player_id"],
                             "team": p["team"]})
    levels: list[dict] = []
    for m in mkts:
        book = books.get(m.market_id)
        if book is None:
            continue
        raw = _rel(books_path)
        eid = liq_ids.get(m.market_id)
        levels += liquid_level_rows(book, eid, now, raw)
        if eid:
            quotes += liquid_quote_rows(m, book, eid, home_outcome[m.market_id], now, raw)

    tag(quotes, previous_sgo_prices(store))
    counts = {t: store.append(t, rows) for t, rows in (
        ("event_map", map_rows), ("mapping_errors", map_errors), ("raw_quotes", quotes),
        ("liquid_books", levels), ("news", news), ("fetch_log", fetch_log))}
    summary.update(stored=counts, mapped_events=len(set(sgo_ids.values())),
                   liquid_mapped=len(liq_ids), mapping_errors=len(map_errors))
    return summary
