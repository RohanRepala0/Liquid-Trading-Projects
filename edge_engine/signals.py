"""Stage 3: candidate signals. One row per signal type, never merged (handoff stage 3).

v1 fires two types on Liquid's game-winner markets:

- plus_ev: Liquid's best ask for a side is at least PLUS_EV_MIN_C below fair value under BOTH devig
  methods (4c when fair value is a model with no market support).
- stale_line: the benchmark moved STALE_BENCH_MOVE_C or more over the last STALE_WINDOW_MIN minutes
  and Liquid's mid moved less than STALE_VENUE_SHARE of that, in the same direction. The signal is on
  the side whose fair value rose.

A signal is only a candidate. Stage 4 decides whether it survives costs and rules.
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime

from .config import (PLUS_EV_MIN_C, PLUS_EV_MIN_C_MODEL_ONLY, SIGNAL_TYPES, STALE_BENCH_MOVE_C,
                     STALE_VENUE_SHARE)
from .state import SIDES, MarketState
from .timeutil import iso_z


class MixedSignalType(ValueError):
    """A signal row must carry exactly one type from SIGNAL_TYPES."""


@dataclass(frozen=True)
class Signal:
    ts: datetime
    event_id: str
    market_key: str
    side: str
    type: str
    raw_edge_c: float               # fair value minus Liquid's best ask for `side`, cents
    details: dict = field(default_factory=dict)

    def __post_init__(self):
        if not isinstance(self.type, str) or self.type not in SIGNAL_TYPES:
            raise MixedSignalType(f"signal type must be one of {SIGNAL_TYPES}, got {self.type!r}")
        if self.side not in SIDES:
            raise ValueError(f"side must be one of {SIDES}, got {self.side!r}")

    @property
    def signal_id(self) -> str:
        return f"{self.event_id}|{self.market_key}|{self.side}|{self.type}|{iso_z(self.ts)}"

    def row(self) -> dict:
        details = {"side": self.side, **self.details}
        return {"ts": self.ts, "signal_id": self.signal_id, "event_id": self.event_id,
                "market_key": self.market_key, "type": self.type, "raw_edge": self.raw_edge_c,
                "details_json": json.dumps(details, default=str, sort_keys=True)}


def fair_values_c(st: MarketState, side: str) -> dict[str, float] | None:
    """Fair value for `side` in cents under each devig method (and the model, when there is one)."""
    b = st.bench.get(side)
    if b is None:
        return None
    out = {"power": 100.0 * b.p_power, "multiplicative": 100.0 * b.p_mult}
    if b.model_p is not None:
        out["model"] = 100.0 * b.model_p
    return out


def is_model_only(st: MarketState, side: str) -> bool:
    """Fair value from a model with no market benchmark behind it (never true in v1)."""
    b = st.bench.get(side)
    return b is not None and b.model_p is not None and b.n_books < 2


def best_ask_c(st: MarketState, side: str) -> float | None:
    book = st.side_book(side)
    if book is None or not book.asks or not book.bids:
        return None
    return book.asks[0].price_c


def venue_mid_c(st: MarketState, side: str = "home") -> float | None:
    book = st.side_book(side)
    if book is None or not book.asks or not book.bids:
        return None
    return (book.bids[0].price_c + book.asks[0].price_c) / 2.0


def plus_ev(st: MarketState) -> list[Signal]:
    out = []
    for side in SIDES:
        fair, ask = fair_values_c(st, side), best_ask_c(st, side)
        if fair is None or ask is None:
            continue
        model_only = is_model_only(st, side)
        threshold = PLUS_EV_MIN_C_MODEL_ONLY if model_only else PLUS_EV_MIN_C
        edges = {k: v - ask for k, v in fair.items() if k in ("power", "multiplicative")}
        raw = min(edges.values())                      # must clear both devig methods
        if raw >= threshold:
            out.append(Signal(st.now, st.event_id, "ml", side, "plus_ev", raw, {
                "ask_c": ask, "fair_c": fair, "edge_by_method_c": edges, "threshold_c": threshold,
                "model_only": model_only, "n_books": st.bench[side].n_books}))
    return out


def stale_line(st: MarketState) -> list[Signal]:
    """Benchmark moved, Liquid didn't follow. Needs a benchmark ~30 minutes old and Liquid's mid then."""
    home = st.bench.get("home")
    if home is None or st.bench_then is None or st.venue_then_mid is None:
        return []
    bench_move = 100.0 * (home.p_power - st.bench_then)        # home side, cents
    if abs(bench_move) < STALE_BENCH_MOVE_C:
        return []
    now_mid = venue_mid_c(st, "home")
    if now_mid is None:
        return []
    then_mid_home = st.venue_then_mid if st.outcome_of("home") == "0" else 100.0 - st.venue_then_mid
    venue_move = now_mid - then_mid_home
    followed = venue_move * (1 if bench_move > 0 else -1)     # signed in the benchmark's direction
    if followed >= STALE_VENUE_SHARE * abs(bench_move):
        return []
    side = "home" if bench_move > 0 else "away"
    fair, ask = fair_values_c(st, side), best_ask_c(st, side)
    if fair is None or ask is None:
        return []
    raw = min(fair["power"], fair["multiplicative"]) - ask
    return [Signal(st.now, st.event_id, "ml", side, "stale_line", raw, {
        "bench_move_home_c": bench_move, "venue_move_home_c": venue_move,
        "share_followed": followed / abs(bench_move),
        "bench_then_ts": iso_z(st.bench_then_ts), "venue_then_ts": iso_z(st.venue_then_ts),
        "ask_c": ask, "fair_c": fair})]


def find(st: MarketState) -> list[Signal]:
    return plus_ev(st) + stale_line(st)


def as_dict(sig: Signal) -> dict:
    d = asdict(sig)
    d["signal_id"] = sig.signal_id
    return d
