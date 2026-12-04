"""Stage 1 event-ID mapping: one canonical key per game across every source.

event_id = '<ET date of tip>_<AWAY>@<HOME>', e.g. '2026-12-04_ATL@PHI'.
Sportsbook events (SportsGameOdds) say which team is home, so they define the
key. A Liquid market joins the sportsbook event with the same two teams and a tip
within MATCH_WINDOW. Anything that can't be mapped goes to mapping_errors; it is
never dropped silently.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta

from .sources.liquid import LiquidMarket
from .sources.sgo import SGOEvent
from .timeutil import et_date

MATCH_WINDOW = timedelta(hours=3)


def event_key(tip_utc: datetime, away: str, home: str) -> str:
    return f"{et_date(tip_utc).isoformat()}_{away}@{home}"


def map_events(sgo_events: list[SGOEvent], liquid: list[LiquidMarket], now: datetime):
    """Returns (event_map rows, mapping_errors rows, sgo key -> event_id, liquid market -> event_id)."""
    rows, errors = [], []
    sgo_ids: dict[str, str] = {}
    liq_ids: dict[str, str] = {}
    canon: dict[str, SGOEvent] = {}

    def err(source, key, reason, **details):
        errors.append({"ts": now, "source": source, "source_key": key, "reason": reason,
                       "details_json": json.dumps(details, default=str, sort_keys=True)})

    for ev in sgo_events:
        if not (ev.home and ev.away and ev.tip_utc):
            err("sgo", ev.source_key, "unknown team or tip time", home=ev.home_raw, away=ev.away_raw,
                tip=ev.tip_utc, quotes=len(ev.quotes))
            continue
        eid = event_key(ev.tip_utc, ev.away, ev.home)
        if eid in canon:
            err("sgo", ev.source_key, "two sportsbook events share one event_id", event_id=eid,
                other=canon[eid].source_key)
            continue
        canon[eid] = ev
        sgo_ids[ev.source_key] = eid
        rows.append({"ts": now, "event_id": eid, "source": "sgo", "source_key": ev.source_key,
                     "home": ev.home, "away": ev.away, "tip_utc": ev.tip_utc,
                     "et_date": et_date(ev.tip_utc), "title": f"{ev.away} @ {ev.home}",
                     "liquid_home_outcome": None})

    for m in liquid:
        if not (m.team0 and m.team1 and m.tip_utc):
            err("liquid", m.market_id, "unknown team or tip time", title=m.title)
            continue
        pair = {m.team0, m.team1}
        hits = [(eid, ev) for eid, ev in canon.items()
                if {ev.home, ev.away} == pair and abs(ev.tip_utc - m.tip_utc) <= MATCH_WINDOW]
        if len(hits) != 1:
            err("liquid", m.market_id,
                "no sportsbook event for this pair and tip" if not hits else "several sportsbook events match",
                title=m.title, tip=m.tip_utc, candidates=[h[0] for h in hits])
            continue
        eid, ev = hits[0]
        liq_ids[m.market_id] = eid
        rows.append({"ts": now, "event_id": eid, "source": "liquid", "source_key": m.market_id,
                     "home": ev.home, "away": ev.away, "tip_utc": m.tip_utc, "et_date": et_date(m.tip_utc),
                     "title": m.title, "liquid_home_outcome": "0" if m.team0 == ev.home else "1"})
    return rows, errors, sgo_ids, liq_ids
