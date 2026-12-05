"""Stage 1, Liquid: NBA game-winner books from Hyperliquid's public info API.

Reused from liquid_sports_test: the rate-limited client, outcomeMeta parsing, the
order-book parser and validator. The testing work confirmed these are the same
books Co-Invest serves, that outcome 1 mirrors outcome 0 exactly, and that
outcomeMeta carries each contest's settlement rule.
"""
from __future__ import annotations

import gzip
import json
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

from liquid_sports_test.hl_client import HLClient, HLError
from liquid_sports_test.inventory import nba_games
from liquid_sports_test.parse_book import Book, BookParseError, hl_coin, parse_hl_l2book
from liquid_sports_test.snapshot import latest_saved_outcome_meta

from liquid_sports_test.config import RAW_DIR as TESTING_RAW_DIR

from ..config import LIQUID_META_MAX_AGE_H, LIQUID_REUSE_SWEEP_MIN, RAW_DIR
from ..teams import tricode
from ..timeutil import iso_z, parse_ts, stamp


@dataclass
class LiquidMarket:
    market_id: str
    team0: str | None          # outcome 0 (participantA)
    team1: str | None          # outcome 1 (participantB)
    name0: str
    name1: str
    tip_utc: datetime | None
    title: str
    counted_play: str | None
    official_source: str | None
    resolution_deadline: datetime | None = None


def _meta_time(path: Path) -> datetime | None:
    try:
        return datetime.strptime(path.name[:16], "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def _saved_meta_candidates() -> list[Path]:
    return sorted(list((RAW_DIR / "liquid").glob("*_outcomeMeta.json.gz")), key=lambda p: p.name)


def read_meta(path: Path) -> dict:
    """A saved outcomeMeta body (gzipped JSON, either the engine's or the testing scheduler's)."""
    with gzip.open(path, "rt") as f:
        return json.loads(f.read())


def load_meta(client: HLClient, now: datetime) -> tuple[dict, Path, str]:
    """Newest saved outcomeMeta (engine's or the testing scheduler's) if young enough, else fetch.
    outcomeMeta is a heavy request that gets rate-limited; on failure fall back to the saved copy."""
    saved = []
    mine = _saved_meta_candidates()
    if mine:
        saved.append(mine[-1])
    theirs = latest_saved_outcome_meta()
    if theirs:
        saved.append(theirs[1])
    saved = sorted(saved, key=lambda p: p.name)
    newest = saved[-1] if saved else None
    if newest is not None and (t := _meta_time(newest)) and now - t < timedelta(hours=LIQUID_META_MAX_AGE_H):
        with gzip.open(newest, "rt") as f:
            return json.loads(f.read()), newest, "saved"
    try:
        body, _, received = client.outcome_meta()
    except HLError:
        if newest is None:
            raise
        with gzip.open(newest, "rt") as f:
            return json.loads(f.read()), newest, "saved (refresh rate-limited)"
    path = RAW_DIR / "liquid" / f"{stamp(received)}_outcomeMeta.json.gz"
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt") as f:
        f.write(body)
    return json.loads(body), path, "fetched"


def markets(meta: dict, start: datetime, end: datetime) -> list[LiquidMarket]:
    by_id: dict[str, dict] = {}
    for s in nba_games(meta):
        by_id.setdefault(s.market_id, {})[s.outcome_id] = s
    out = []
    for mid, sides in by_id.items():
        s0, s1 = sides.get("0"), sides.get("1")
        if s0 is None or s1 is None:
            continue
        tip = parse_ts(s0.tip_utc) if isinstance(s0.tip_utc, str) else s0.tip_utc
        if tip is None or not (start <= tip < end):
            continue
        out.append(LiquidMarket(market_id=mid, team0=tricode(s0.name), team1=tricode(s1.name),
                                name0=s0.name, name1=s1.name, tip_utc=tip, title=s0.title,
                                counted_play=s0.counted_play, official_source=s0.official_source,
                                resolution_deadline=s0.ends_at))
    return sorted(out, key=lambda m: (m.tip_utc, int(m.market_id)))


def recent_sweep_bodies(now: datetime, max_age_min: float = LIQUID_REUSE_SWEEP_MIN) -> dict[str, tuple[str, str, str]]:
    """coin -> (body, received_at, sweep file) from the testing scheduler's sweeps of the last few
    minutes, so the engine doesn't ask Hyperliquid again for a book it already has."""
    out: dict[str, tuple[str, str, str]] = {}
    for path in sorted((TESTING_RAW_DIR / "hl").glob("*_sweep_*.jsonl")):
        t = _meta_time(path)
        if t is None or now - t > timedelta(minutes=max_age_min) or t > now:
            continue
        for line in path.read_text().splitlines():
            rec = json.loads(line)
            if rec.get("kind") == "l2Book" and str(rec.get("outcome_id", "0")) == "0":
                received = parse_ts(rec.get("received_at"))
                if received and now - received <= timedelta(minutes=max_age_min):
                    out[rec["coin"]] = (rec["body"], rec["received_at"], path.name)
    return out


def fetch_books(client: HLClient, mkts: list[LiquidMarket], now: datetime,
                raw_dir: Path | None = None) -> tuple[Path, dict[str, Book | None], list[str]]:
    """Outcome 0's book for each market (outcome 1 is its exact mirror). Raw first, then parse.
    A book the testing scheduler fetched in the last few minutes is reused, not fetched again."""
    path = (raw_dir or RAW_DIR) / "liquid" / f"{stamp(now)}_books.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    books: dict[str, Book | None] = {}
    errors: list[str] = []
    reuse = recent_sweep_bodies(now)
    with path.open("w") as f:
        for m in mkts:
            coin = hl_coin(m.market_id, 0)
            if coin in reuse:
                body, received_at, sweep_file = reuse[coin]
                f.write(json.dumps({"kind": "l2Book", "coin": coin, "market_id": m.market_id,
                                    "received_at": received_at, "reused_from": sweep_file, "body": body}) + "\n")
            else:
                try:
                    body, requested, received = client.l2book(coin)
                except HLError as exc:
                    errors.append(f"{coin}: {exc}")
                    f.write(json.dumps({"kind": "error", "coin": coin, "error": str(exc)}) + "\n")
                    break       # retry rule: stop the sweep and report
                f.write(json.dumps({"kind": "l2Book", "coin": coin, "market_id": m.market_id,
                                    "requested_at": iso_z(requested), "received_at": iso_z(received),
                                    "body": body}) + "\n")
            try:
                books[m.market_id] = parse_hl_l2book(body, m.market_id, "0")
            except BookParseError as exc:
                errors.append(f"{coin}: parse: {exc}")
                books[m.market_id] = None
    return path, books, errors
