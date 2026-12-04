"""Synthetic SportsGameOdds events, Liquid outcomeMeta and books, and fake clients."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

NOW = datetime(2026, 12, 4, 21, 0, tzinfo=timezone.utc)
TIP = datetime(2026, 12, 5, 0, 0, tzinfo=timezone.utc)      # 7 pm ET, Dec 4 slate


def iso(t: datetime) -> str:
    return t.strftime("%Y-%m-%dT%H:%M:%S.000Z")


def ml_odds(books: dict[str, tuple[str, str]], updated: datetime = NOW) -> dict:
    """books: book -> (home price, away price)."""
    out = {}
    for entity in ("home", "away"):
        out[f"points-{entity}-game-ml-{entity}"] = {
            "oddID": f"points-{entity}-game-ml-{entity}", "statID": "points", "statEntityID": entity,
            "periodID": "game", "betTypeID": "ml", "sideID": entity,
            "fairOdds": "-105", "bookOdds": "-110",            # precomputed fields: must never be used
            "byBookmaker": {b: {"odds": p[0 if entity == "home" else 1], "available": True,
                                "lastUpdatedAt": iso(updated)} for b, p in books.items()}}
    return out


def pts_odds(player: str, line: float, books: dict[str, tuple[str, str]], updated: datetime = NOW) -> dict:
    out = {}
    for side in ("over", "under"):
        oid = f"points-{player}-game-ou-{side}"
        out[oid] = {"oddID": oid, "statID": "points", "statEntityID": player, "playerID": player,
                    "periodID": "game", "betTypeID": "ou", "sideID": side,
                    "byBookmaker": {b: {"odds": p[0 if side == "over" else 1], "overUnder": str(line),
                                        "available": True, "isMainLine": True, "lastUpdatedAt": iso(updated)}
                                    for b, p in books.items()}}
    return out


def sgo_event(event_id="EVT_ATL_PHI", home="PHILADELPHIA_76ERS_NBA", away="ATLANTA_HAWKS_NBA", tip=TIP,
              odds=None, players=None) -> dict:
    return {"eventID": event_id, "leagueID": "NBA",
            "teams": {"home": {"teamID": home}, "away": {"teamID": away}},
            "status": {"startsAt": iso(tip), "started": False, "ended": False, "cancelled": False},
            "odds": odds or {}, "players": players or {}}


@dataclass
class FakeUsage:
    objects_used: int = 10


@dataclass
class FakeEventsResult:
    events: list
    objects: int
    usage_before: FakeUsage = field(default_factory=FakeUsage)
    notices: list = field(default_factory=list)
    off_list_books: int = 0


class FakeSGO:
    """Returns events as given: no client-side allowlist, so the engine's own checks are tested."""

    def __init__(self, events):
        self.events_in = events
        self.params = []

    def events(self, params, max_objects=None, note=""):
        self.params.append(params)
        return FakeEventsResult(events=json.loads(json.dumps(self.events_in)), objects=len(self.events_in))


def outcome_meta(market_id=54724, a=("ATL", "Atlanta Hawks"), b=("PHI", "Philadelphia 76ers"),
                 start="20261205-0000") -> dict:
    desc = (f"competition:NBA|contestType:Match|countedPlay:the full game including overtime|"
            f"officialSource:nba.com|participantA:{a[1]}|participantB:{b[1]}|resolutionDeadline:20270305-0000|"
            f"scheduledStart:{start}|season:2026/27|shortNameA:{a[0]}|shortNameB:{b[0]}|sport:Basketball|"
            f"stage:Regular Season")
    return {"outcome": market_id, "name": "template:sportsContestWinner", "description": desc,
            "sideSpecs": [{"name": "template:{shortNameA}"}, {"name": "template:{shortNameB}"}]}


def l2_body(coin="#547240", bids=((0.48, 500, 2), (0.47, 900, 3)), asks=((0.49, 400, 1), (0.50, 800, 2))) -> str:
    lv = lambda xs: [{"px": f"{p:.5f}", "sz": f"{s:.1f}", "n": n} for p, s, n in xs]  # noqa: E731
    return json.dumps({"coin": coin, "time": int(NOW.timestamp() * 1000), "levels": [lv(bids), lv(asks)]})


class FakeHL:
    def __init__(self, outcomes, bodies=None):
        self.meta = {"outcomes": outcomes, "questions": []}
        self.bodies = bodies or {}

    def outcome_meta(self):
        return json.dumps(self.meta), NOW, NOW + timedelta(seconds=1)

    def l2book(self, coin):
        return self.bodies.get(coin, l2_body(coin)), NOW, NOW + timedelta(seconds=1)
