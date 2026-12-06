"""Stage 5: one edge card per market at T-2h and T-30m, as JSON plus a short markdown render.

The verdict is "EDGE" only when every stage 4 gate passes on the card's side; otherwise "NO EDGE"
with the reason. Signals, gate results and cards are appended before tip (log before outcome).
"""
from __future__ import annotations

import json
from datetime import date, datetime
from pathlib import Path

from . import gates as gates_mod
from . import signals as signals_mod
from . import state as state_mod
from .config import CARDS_DIR, FEE_SOURCE, TICKET_USD
from .state import SIDES, MarketState
from .timeutil import et_date, iso_z, stamp

TEAM_NAMES = None


def _team_name(code: str) -> str:
    global TEAM_NAMES
    if TEAM_NAMES is None:
        from .teams import TEAMS
        TEAM_NAMES = TEAMS
    return TEAM_NAMES.get(code, code)


def _c(x, nd=1) -> str:
    return "n/a" if x is None else f"{x:.{nd}f}¢"


def _signed(x, nd=1) -> str:
    return "n/a" if x is None else f"{x:+.{nd}f}¢"


def reason_for(a: gates_mod.Assessment) -> str:
    failed = a.failed
    if not failed:
        return "every gate passed"
    parts = []
    for g in failed:
        if g.gate == "net_edge" and g.value is not None:
            parts.append(f"net edge {g.value:+.2f}¢ is below the {g.threshold:g}¢ threshold")
        else:
            parts.append(f"{g.gate.replace('_', ' ')}: {g.note}")
    return "; ".join(parts)


def build(st: MarketState, at: str, fired: list[signals_mod.Signal]) -> dict:
    by_side = {side: gates_mod.assess(st, side) for side in SIDES}
    # The card's side is the one with the better net edge (or the one with a signal when both lack it).
    def key(side):
        a = by_side[side]
        return (a.net_edge_min_c is not None, a.net_edge_min_c or -1e9)
    side = max(SIDES, key=key)
    a = by_side[side]
    verdict = "EDGE" if a.passed else "NO EDGE"
    b = st.bench.get(side)
    risks = [f"{g.gate.replace('_', ' ')}: {g.note}" for g in a.failed if g.gate != "net_edge"]
    risks += [f"{g.gate.replace('_', ' ')} near its limit: {g.note}" for g in a.gates if g.passed and g.near_fail]
    if a.model_only:
        risks.append("fair value is a model with no market support (model_only)")
    risks.append(f"fees: {FEE_SOURCE}")
    card = {
        "card_version": 1,
        "at": at,
        "ts": iso_z(st.now),
        "event_id": st.event_id,
        "market_key": "ml",
        "market": {"event": f"{_team_name(st.away)} at {_team_name(st.home)}", "side": side,
                   "team": st.team(side), "venue": "liquid", "liquid_market_id": st.liquid_market_id,
                   "liquid_outcome": st.outcome_of(side), "tip_utc": iso_z(st.tip_utc),
                   "minutes_to_tip": round((st.tip_utc - st.now).total_seconds() / 60)},
        "price": {"ask_c": a.ask_c, "spread_c": a.spread_c, "mid_c": a.mid_c,
                  "depth_within_1c_usd": a.depth_1c_usd, "ticket_usd": TICKET_USD,
                  "avg_fill_c": a.avg_fill_c, "fee_c": a.fee_c,
                  "book_fetched_at": iso_z(st.book_fetched_at) if st.book_fetched_at else None},
        "no_vig": None if b is None else {"power": b.p_power, "multiplicative": b.p_mult,
                                          "n_books": b.n_books, "books": b.books,
                                          "benchmark_ts": iso_z(b.ts)},
        "benchmark_abstain": st.bench_abstain,
        "fair_value": "benchmark only" if b is None or b.model_p is None else {"model": b.model_p,
                                                                               "label": b.model_label},
        "net_edge_c": a.net_edge_c, "net_edge_min_c": a.net_edge_min_c,
        "other_side": {"side": [s for s in SIDES if s != side][0],
                       "net_edge_min_c": by_side[[s for s in SIDES if s != side][0]].net_edge_min_c},
        "evidence": {"signals": [{"type": s.type, "side": s.side, "raw_edge_c": round(s.raw_edge_c, 3),
                                  "signal_id": s.signal_id, **{k: v for k, v in s.details.items()
                                                               if k in ("bench_move_home_c", "venue_move_home_c",
                                                                        "share_followed", "edge_by_method_c")}}
                                 for s in fired],
                     "news": "not connected yet (no injury feed in the engine)"},
        "gates": [gates_mod.asdict(g) for g in a.gates],
        "settlement": st.settlement,
        "risks": risks,
        "verdict": verdict,
        "reason": reason_for(a),
    }
    return card


def render(card: dict) -> str:
    m, p, nv = card["market"], card["price"], card["no_vig"]
    lines = [f"**{m['event']} ({m['team']}) on Liquid** · {card['at']} · {m['minutes_to_tip']} min to tip"]
    lines.append(f"Ask {_c(p['ask_c'], 2)} · spread {_c(p['spread_c'], 2)} · "
                 + ("n/a" if p["depth_within_1c_usd"] is None else f"${p['depth_within_1c_usd']:,.0f}")
                 + f" within 1¢ · ${p['ticket_usd']:,.0f} fills at {_c(p['avg_fill_c'], 2)} + fee {_c(p['fee_c'], 2)}")
    if nv:
        lines.append(f"No-vig consensus {100 * nv['power']:.1f}% (power) / {100 * nv['multiplicative']:.1f}% "
                     f"(multiplicative), {nv['n_books']} books · Fair value: "
                     + (card["fair_value"] if isinstance(card["fair_value"], str) else "model"))
    else:
        lines.append(f"No benchmark: {card.get('benchmark_abstain') or 'none'}")
    ne = card["net_edge_c"] or {}
    lines.append("Net edge after costs: " + (" / ".join(f"{_signed(v, 2)} ({k})" for k, v in ne.items()) or "n/a"))
    sig = card["evidence"]["signals"]
    lines.append("Signals: " + (", ".join(f"{s['type']} on {s['side']} ({_signed(s['raw_edge_c'], 2)} before costs)"
                                          for s in sig) or "none fired"))
    lines.append(f"Verdict: **{card['verdict']}** ({card['reason']})")
    return "  \n".join(lines)


def out_path(card: dict, out_dir: Path = CARDS_DIR) -> Path:
    d = et_date(datetime.fromisoformat(card["market"]["tip_utc"].replace("Z", "+00:00")))
    ts = datetime.fromisoformat(card["ts"].replace("Z", "+00:00"))
    return out_dir / d.isoformat() / f"{card['event_id']}_{card['at']}_{stamp(ts)}"


# A card labelled with a named checkpoint is built only for games that are at that checkpoint, so a
# slate-wide run (or a scheduler event that merges one game's T-30m with another's T-24h) cannot log a
# "T-30m" card for a game that is hours away. `now` and any other label are not filtered.
CHECKPOINT_MIN = {"T-2h": 120, "T-30m": 30}
CHECKPOINT_TOLERANCE_MIN = 15


def at_checkpoint(at: str, minutes_to_tip: float) -> bool:
    nominal = CHECKPOINT_MIN.get(at)
    return nominal is None or abs(minutes_to_tip - nominal) <= CHECKPOINT_TOLERANCE_MIN


def run(store, now: datetime, *, at: str = "now", day: date | None = None, event_ids: list[str] | None = None,
        persist_signals: bool = True, persist_gates: bool = True, persist_cards: bool = True,
        out_dir: Path = CARDS_DIR, settlement: dict | None = None) -> dict:
    states = state_mod.load(store, now, event_ids=event_ids, settlement=settlement)
    if day is not None:
        states = [s for s in states if et_date(s.tip_utc) == day]
    states = [s for s in states if at_checkpoint(at, (s.tip_utc - now).total_seconds() / 60)]
    summary = {"at": at, "now": iso_z(now), "markets": len(states), "signals": [], "cards": []}
    sig_rows, gate_rows, card_rows = [], [], []
    for st in states:
        fired = signals_mod.find(st)
        for s in fired:
            sig_rows.append(s.row())
            a = gates_mod.assess(st, s.side, signal_type=s.type)
            gate_rows.extend(gates_mod.rows(s.signal_id, now, a))
            summary["signals"].append({"signal_id": s.signal_id, "raw_edge_c": round(s.raw_edge_c, 3),
                                       "survived": a.passed, "failed": [g.gate for g in a.failed]})
        card = build(st, at, fired)
        card_rows.append({"ts": now, "event_id": st.event_id, "market_key": "ml", "verdict": card["verdict"],
                          "net_edge": card["net_edge_min_c"], "reason": card["reason"],
                          "card_json": json.dumps(card, default=str, sort_keys=True)})
        if persist_cards:
            base = out_path(card, out_dir)
            base.parent.mkdir(parents=True, exist_ok=True)
            base.with_suffix(".json").write_text(json.dumps(card, indent=1, default=str))
            base.with_suffix(".md").write_text(render(card) + "\n")
            card["files"] = [str(base.with_suffix(".json")), str(base.with_suffix(".md"))]
        summary["cards"].append({"event_id": st.event_id, "side": card["market"]["side"],
                                 "verdict": card["verdict"], "net_edge_min_c": card["net_edge_min_c"],
                                 "reason": card["reason"], "render": render(card)})
    if persist_signals and sig_rows:
        store.append("signals", sig_rows)
    if persist_gates and gate_rows:
        store.append("gate_results", gate_rows)
    if persist_cards and card_rows:
        store.append("edge_cards", card_rows)
    return summary
