"""Stage 4: execution and risk checks. Every candidate must pass every gate; each result is recorded.

Gates, in order (handoff stage 4):
  executable_price  buy at the ask, never the mid
  depth             ticket <= DEPTH_MAX_SHARE of the dollars within DEPTH_BAND_C of mid
  slippage          walk the book for the ticket; it must fill within SLIPPAGE_BAND_C of mid
  fees              FEE_RATE of notional; a labeled assumption until an order preview confirms it
  freshness         Liquid book and benchmark inputs under FRESH_MAX_MIN old (5 for news)
  settlement        same event and same rules: counted play, event identity, postponement rule
  eligibility       before tip, market listed and before its resolution deadline, venue allowed
  net_edge          fair value minus average fill minus fee, under BOTH devig methods, >= threshold
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field

from liquid_sports_test.metrics import depth_within, market_buy, mid

from .config import (BENCHMARK_COUNTED_PLAY, DEPTH_BAND_C, DEPTH_MAX_SHARE, FEE_RATE, FEE_SOURCE,
                     FRESH_MAX_MIN, FRESH_MAX_MIN_NEWS, NEAR_FAIL_SHARE, NET_EDGE_MIN_C,
                     NET_EDGE_MIN_C_MODEL_ONLY, POSTPONEMENT_RULES_MATCH, SLIPPAGE_BAND_C, TICKET_USD,
                     VENUES_ALLOWED)
from .events import MATCH_WINDOW
from .signals import fair_values_c, is_model_only
from .state import MarketState
from .timeutil import parse_ts

GATES = ("executable_price", "depth", "slippage", "fees", "freshness", "settlement", "eligibility",
         "net_edge")


@dataclass
class GateResult:
    gate: str
    passed: bool
    value: float | None
    threshold: float | None
    note: str = ""
    near_fail: bool = False


@dataclass
class Assessment:
    event_id: str
    side: str
    team: str
    gates: list[GateResult] = field(default_factory=list)
    ask_c: float | None = None
    spread_c: float | None = None
    mid_c: float | None = None
    depth_1c_usd: float | None = None
    avg_fill_c: float | None = None
    filled_usd: float | None = None
    fee_c: float | None = None
    fair_c: dict | None = None
    net_edge_c: dict | None = None          # per devig method
    net_edge_min_c: float | None = None
    model_only: bool = False

    @property
    def passed(self) -> bool:
        return bool(self.gates) and all(g.passed for g in self.gates)

    @property
    def failed(self) -> list[GateResult]:
        return [g for g in self.gates if not g.passed]

    def to_dict(self) -> dict:
        d = asdict(self)
        d["passed"] = self.passed
        return d


def _norm(s: str | None) -> str:
    return " ".join((s or "").lower().split())


def settlement_check(st: MarketState) -> GateResult:
    rules = st.settlement or {}
    problems = []
    play = rules.get("counted_play")
    if not play:
        problems.append("Liquid's counted play is unknown (no saved outcomeMeta for this market)")
    elif _norm(play) != _norm(BENCHMARK_COUNTED_PLAY):
        problems.append(f"counted play differs: Liquid '{play}' vs sportsbooks '{BENCHMARK_COUNTED_PLAY}'")
    start = parse_ts(rules.get("scheduled_start")) if rules.get("scheduled_start") else None
    if start is None:
        problems.append("Liquid's scheduled start is unknown")
    elif abs(start - st.tip_utc) > MATCH_WINDOW:
        problems.append(f"Liquid's start {start:%H:%MZ} is more than {MATCH_WINDOW} from the sportsbook tip")
    if POSTPONEMENT_RULES_MATCH is not True:
        deadline = rules.get("resolution_deadline")
        problems.append(
            "postponement rule unconfirmed: Liquid stays open until its resolution deadline"
            + (f" ({deadline[:10]})" if deadline else "")
            + "; sportsbook moneylines usually void a game not played within a day or two")
    return GateResult("settlement", not problems, None, None, "; ".join(problems) or
                      f"same event; both count {BENCHMARK_COUNTED_PLAY}; postponement rules confirmed")


def assess(st: MarketState, side: str, *, signal_type: str | None = None,
           ticket_usd: float = TICKET_USD) -> Assessment:
    a = Assessment(st.event_id, side, st.team(side), model_only=is_model_only(st, side))
    book = st.side_book(side)
    two_sided = book is not None and bool(book.bids) and bool(book.asks)

    # executable price
    if two_sided:
        a.ask_c, a.mid_c = book.asks[0].price_c, mid(book)
        a.spread_c = book.asks[0].price_c - book.bids[0].price_c
    a.gates.append(GateResult("executable_price", a.ask_c is not None, a.ask_c, None,
                              "buy at the best ask" if a.ask_c is not None else "no two-sided Liquid book"))

    # depth
    if two_sided:
        a.depth_1c_usd = depth_within(book.asks, a.mid_c, DEPTH_BAND_C)
        share = ticket_usd / a.depth_1c_usd if a.depth_1c_usd else float("inf")
        a.gates.append(GateResult("depth", share <= DEPTH_MAX_SHARE, share, DEPTH_MAX_SHARE,
                                  f"${ticket_usd:,.0f} vs ${a.depth_1c_usd:,.0f} offered within "
                                  f"{DEPTH_BAND_C:g}¢ of mid", near_fail=share > NEAR_FAIL_SHARE * DEPTH_MAX_SHARE))
    else:
        a.gates.append(GateResult("depth", False, None, DEPTH_MAX_SHARE, "no book"))

    # slippage (walk the book)
    if two_sided:
        w = market_buy(book, ticket_usd, SLIPPAGE_BAND_C)
        a.avg_fill_c, a.filled_usd = w.avg_price_c, w.filled_usd
        over_ask = None if w.avg_price_c is None else w.avg_price_c - a.ask_c
        a.gates.append(GateResult("slippage", w.full, over_ask, SLIPPAGE_BAND_C,
                                  f"${ticket_usd:,.0f} averages {w.avg_price_c:.3f}¢" if w.full and w.avg_price_c
                                  else f"only ${w.filled_usd:,.0f} of ${ticket_usd:,.0f} fills within "
                                       f"{SLIPPAGE_BAND_C:g}¢ of mid"))
    else:
        a.gates.append(GateResult("slippage", False, None, SLIPPAGE_BAND_C, "no book"))

    # fees
    if a.avg_fill_c is not None:
        a.fee_c = FEE_RATE * a.avg_fill_c
    a.gates.append(GateResult("fees", a.fee_c is not None, a.fee_c, None, FEE_SOURCE))

    # freshness
    limit = FRESH_MAX_MIN_NEWS if signal_type == "news" else FRESH_MAX_MIN
    times = {"liquid book": st.book_fetched_at}
    b = st.bench.get(side)
    if b is not None:
        times["benchmark inputs"] = b.inputs_fetched_at or b.ts
    ages = {k: (st.now - t).total_seconds() / 60 for k, t in times.items() if t is not None}
    missing = [k for k, t in times.items() if t is None] + ([] if b else ["benchmark"])
    oldest = max(ages.values()) if ages else None
    ok = not missing and oldest is not None and oldest <= limit
    a.gates.append(GateResult("freshness", ok, oldest, limit,
                              ", ".join(f"{k} {v:.0f} min old" for k, v in ages.items())
                              + (f"; missing: {', '.join(missing)}" if missing else ""),
                              near_fail=ok and oldest > NEAR_FAIL_SHARE * limit))

    # settlement
    a.gates.append(settlement_check(st))

    # eligibility
    probs = []
    if st.now >= st.tip_utc:
        probs.append("game has started")
    if "liquid" not in VENUES_ALLOWED:
        probs.append("Liquid is not on the allowed venue list")
    if not st.settlement:
        probs.append("market not in the latest saved Liquid listing")
    deadline = parse_ts(st.settlement.get("resolution_deadline")) if st.settlement.get("resolution_deadline") else None
    if deadline is not None and st.now >= deadline:
        probs.append("past the market's resolution deadline")
    a.gates.append(GateResult("eligibility", not probs, None, None, "; ".join(probs) or
                              "before tip; market listed; venue allowed"))

    # net edge, under both devig methods
    a.fair_c = fair_values_c(st, side)
    threshold = NET_EDGE_MIN_C_MODEL_ONLY if a.model_only else NET_EDGE_MIN_C
    if a.fair_c and a.avg_fill_c is not None and a.fee_c is not None:
        a.net_edge_c = {k: v - a.avg_fill_c - a.fee_c for k, v in a.fair_c.items()
                        if k in ("power", "multiplicative")}
        a.net_edge_min_c = min(a.net_edge_c.values())
        a.gates.append(GateResult("net_edge", a.net_edge_min_c >= threshold, a.net_edge_min_c, threshold,
                                  "fair value minus average fill minus fee, the lower of the two devig methods"))
    else:
        why = "no benchmark" if not a.fair_c else "no fill price"
        a.gates.append(GateResult("net_edge", False, None, threshold, why))
    return a


def rows(signal_id: str, ts, a: Assessment) -> list[dict]:
    return [{"ts": ts, "signal_id": signal_id, "gate": g.gate, "passed": g.passed,
             "value": g.value, "threshold": g.threshold} for g in a.gates]
