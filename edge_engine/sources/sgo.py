"""Stage 1, sportsbooks: SportsGameOdds /v2/events through the usage project's client.

Reused from NBA_RFQ_2026_Models (cold_start_usage): the client (rate limit, retries,
fail-closed monthly budget guard, allowlist filter that also drops SportsGameOdds'
precomputed consensus/fair-odds fields), American-odds parsing and the player-prop
oddID parser. This module adds the engine's own FanDuel checks at request and
parse time and turns events into raw_quotes rows.
"""
from __future__ import annotations

import gzip
import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from cold_start_usage import config as usage_config
from cold_start_usage.ingest import player_stat_side
from cold_start_usage.odds_math import parse_american

from ..config import LEAGUE, RAW_DIR, SGO_MAX_EVENTS_PER_CALL, SGO_ODD_FILTER, is_excluded_book
from ..teams import tricode
from ..timeutil import iso_z, parse_ts, stamp


def request_books() -> str | None:
    """FanDuel check 1 (request): the bookmakerID list, minus anything excluded."""
    books = [b for b in (usage_config.request_bookmaker_filter() or "").split(",") if b]
    kept = [b for b in books if not is_excluded_book(b)]
    return ",".join(kept) or None


def slate_params(start: datetime, end: datetime) -> dict:
    return {"leagueID": LEAGUE, "oddsAvailable": "true", "startsAfter": iso_z(start),
            "startsBefore": iso_z(end), "oddID": SGO_ODD_FILTER, "includeOpposingOdds": "true",
            "bookmakerID": request_books()}


@dataclass
class SGOEvent:
    source_key: str
    home: str | None
    away: str | None
    home_raw: str | None
    away_raw: str | None
    tip_utc: datetime | None
    status: dict
    quotes: list[dict] = field(default_factory=list)
    players: list[dict] = field(default_factory=list)
    dropped_books: int = 0


def _float(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _price(v):
    try:
        return parse_american(v)
    except (TypeError, ValueError):
        return None


def market_of(odd_id: str, odd: dict) -> tuple[str, str, str | None] | None:
    """(market_key, side, player_id) for the two v1 research markets, else None."""
    if (odd.get("statID") == "points" and odd.get("periodID") == "game" and odd.get("betTypeID") == "ml"
            and odd.get("statEntityID") in ("home", "away") and odd.get("sideID") in ("home", "away")):
        return "ml", odd["sideID"], None
    hit = player_stat_side(odd_id, odd)
    if hit and hit[1] == "points":
        return f"pts:{hit[0]}", hit[2], hit[0]
    return None


def flatten(event: dict, fetched_at: datetime, raw_path: str | None = None) -> SGOEvent:
    """FanDuel check 2 (parse): any excluded book is dropped here and only counted."""
    teams = event.get("teams") or {}
    home_id = (teams.get("home") or {}).get("teamID")
    away_id = (teams.get("away") or {}).get("teamID")
    status = event.get("status") or {}
    out = SGOEvent(source_key=event.get("eventID"), home=tricode(home_id), away=tricode(away_id),
                   home_raw=home_id, away_raw=away_id, tip_utc=parse_ts(status.get("startsAt")),
                   status={k: status.get(k) for k in ("started", "ended", "cancelled", "finalized")})
    for odd_id, odd in (event.get("odds") or {}).items():
        m = market_of(odd_id, odd)
        if not m:
            continue
        market_key, side, player_id = m
        for book, q in (odd.get("byBookmaker") or {}).items():
            if is_excluded_book(book):
                out.dropped_books += 1
                continue
            out.quotes.append({
                "fetched_at": fetched_at, "source": "sgo", "market_key": market_key,
                "book": str(book).lower(), "side": side, "price": _price(q.get("odds")),
                "line": _float(q.get("overUnder")), "price_fmt": "american",
                "quote_ts": parse_ts(q.get("lastUpdatedAt")), "source_event_id": out.source_key,
                "player_id": player_id, "available": bool(q.get("available", False)),
                "is_main_line": q.get("isMainLine", True) is not False, "raw_path": raw_path,
            })
    for pid, p in (event.get("players") or {}).items():
        name = p.get("name") or " ".join(x for x in (p.get("firstName"), p.get("lastName")) if x)
        out.players.append({"player_id": p.get("playerID", pid), "player": name,
                            "team": tricode(p.get("teamID")), "status": p.get("status")})
    return out


def save_raw(events: list[dict], fetched_at: datetime, raw_dir: Path | None = None) -> Path:
    """Our own copy (gitignored: licensed data). Already allowlist-filtered by the client."""
    path = (raw_dir or RAW_DIR) / "sgo" / f"{stamp(fetched_at)}_events.json.gz"
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt") as f:
        json.dump({"fetched_at": iso_z(fetched_at), "data": events}, f, sort_keys=True)
    return path


def fetch(client, start: datetime, end: datetime, *, max_events: int = SGO_MAX_EVENTS_PER_CALL):
    """One /events call for NBA games starting in [start, end). Returns the client's EventsResult."""
    return client.events(slate_params(start, end), max_objects=max_events, note="edge_engine:slate")
