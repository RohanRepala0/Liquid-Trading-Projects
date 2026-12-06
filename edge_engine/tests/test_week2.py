"""Week 2 acceptance tests: stages 3-5 (signals, gates, edge cards).

Handoff section 8: a settlement mismatch fails the gate; one signal row never carries two types.
Plus the stage 4 rules: buy at the ask, depth, both devig methods, freshness, and "EDGE" only when
every gate passes. Nothing here touches the network.
"""
from __future__ import annotations

import json
from datetime import timedelta

import pytest

from edge_engine import cards, gates, signals
from edge_engine.state import MarketState, SideBench, load
from liquid_sports_test.parse_book import Book, Level

from .fakes import NOW, TIP

EID = "2026-12-04_PHI@ATL"
RULES = {"counted_play": "the full game including overtime", "official_source": "nba.com",
         "scheduled_start": "2026-12-05T00:00:00+00:00", "resolution_deadline": "2027-03-05T00:00:00+00:00"}


def book(bids, asks, outcome="0") -> Book:
    return Book(bids=[Level(p, c) for p, c in bids], asks=[Level(p, c) for p, c in asks],
                market_id="54724", outcome_id=outcome)


DEEP = 20000.0   # contracts: plenty of depth within 1c


def state(*, p_home=0.50, p_home_mult=None, bids=((49.9, DEEP),), asks=((50.1, DEEP),), home_outcome="0",
          book_age_min=1.0, bench_age_min=1.0, settlement=RULES, now=NOW, tip=TIP, **kw) -> MarketState:
    p_mult = p_home if p_home_mult is None else p_home_mult
    st = MarketState(event_id=EID, home="ATL", away="PHI", tip_utc=tip, liquid_market_id="54724",
                     home_outcome=home_outcome, now=now, book=book(bids, asks),
                     book_fetched_at=now - timedelta(minutes=book_age_min), settlement=dict(settlement), **kw)
    t = now - timedelta(minutes=bench_age_min)
    st.bench = {"home": SideBench(p_home, p_mult, 6, t, t), "away": SideBench(1 - p_home, 1 - p_mult, 6, t, t)}
    return st


def gate(a, name):
    return next(g for g in a.gates if g.gate == name)


@pytest.fixture
def postponement_ok(monkeypatch):
    monkeypatch.setattr(gates, "POSTPONEMENT_RULES_MATCH", True)


# --- handoff acceptance tests ---------------------------------------------------------------

def test_settlement_mismatch_fails_the_gate(postponement_ok):
    ok = gates.assess(state(), "home")
    assert gate(ok, "settlement").passed

    regulation = state(settlement={**RULES, "counted_play": "regulation time only"})
    a = gates.assess(regulation, "home")
    assert not gate(a, "settlement").passed and "counted play differs" in gate(a, "settlement").note
    assert not a.passed

    unknown = gates.assess(state(settlement={}), "home")
    assert not gate(unknown, "settlement").passed

    moved = state(settlement={**RULES, "scheduled_start": "2026-12-06T00:00:00+00:00"})
    assert not gate(gates.assess(moved, "home"), "settlement").passed


def test_unconfirmed_postponement_rule_fails_settlement():
    a = gates.assess(state(), "home")
    g = gate(a, "settlement")
    assert not g.passed and "postponement rule unconfirmed" in g.note


def test_one_signal_row_never_carries_two_types():
    for bad in ("plus_ev,stale_line", "plus_ev+stale_line", ["plus_ev", "stale_line"], "", None, "edge"):
        with pytest.raises(signals.MixedSignalType):
            signals.Signal(NOW, EID, "ml", "home", bad, 1.0)
    # A market where both types fire produces two rows, each with exactly one type.
    st = state(p_home=0.56, bids=((49.9, DEEP),), asks=((50.1, DEEP),))
    st.bench_then, st.bench_then_ts = 0.53, NOW - timedelta(minutes=35)
    st.venue_then_mid, st.venue_then_ts = 50.0, NOW - timedelta(minutes=36)
    fired = signals.find(st)
    assert sorted(s.type for s in fired) == ["plus_ev", "stale_line"]
    for s in fired:
        row = s.row()
        assert row["type"] in signals.SIGNAL_TYPES and "," not in row["type"] and "+" not in row["type"]
        assert s.type in row["signal_id"]


# --- stage 3 ---------------------------------------------------------------------------------

def test_plus_ev_needs_two_cents_under_both_devig_methods():
    # power says 53.5, multiplicative says 51.8: the ask of 50.1 clears power by 3.4 but mult by 1.7
    st = state(p_home=0.535, p_home_mult=0.518)
    assert signals.plus_ev(st) == []
    st = state(p_home=0.535, p_home_mult=0.525)
    (s,) = signals.plus_ev(st)
    assert s.side == "home" and s.raw_edge_c == pytest.approx(52.5 - 50.1)


def test_stale_line_fires_only_when_liquid_lags():
    st = state(p_home=0.52)
    st.bench_then, st.bench_then_ts = 0.50, NOW - timedelta(minutes=32)      # benchmark +2c
    st.venue_then_mid, st.venue_then_ts = 49.8, NOW - timedelta(minutes=33)  # Liquid +0.2c
    (s,) = signals.stale_line(st)
    assert s.type == "stale_line" and s.side == "home"
    assert s.details["share_followed"] == pytest.approx(0.1)

    st.venue_then_mid = 48.9                                                 # Liquid followed +1.1c
    assert signals.stale_line(st) == []

    st = state(p_home=0.51)                                                  # benchmark moved 1c only
    st.bench_then, st.bench_then_ts = 0.50, NOW - timedelta(minutes=32)
    st.venue_then_mid, st.venue_then_ts = 50.0, NOW - timedelta(minutes=33)
    assert signals.stale_line(st) == []


def test_stale_line_on_the_away_side_when_home_outcome_is_one():
    # Home is Liquid outcome 1, so the outcome-0 book is the away team's.
    st = state(p_home=0.48, home_outcome="1")
    st.bench_then, st.bench_then_ts = 0.50, NOW - timedelta(minutes=31)       # home fell 2c: away rose
    st.venue_then_mid, st.venue_then_ts = 50.0, NOW - timedelta(minutes=31)   # outcome-0 (away) mid unchanged
    (s,) = signals.stale_line(st)
    assert s.side == "away"


# --- stage 4 ---------------------------------------------------------------------------------

def test_executable_price_is_the_ask_not_the_mid():
    a = gates.assess(state(bids=((48.0, DEEP),), asks=((52.0, DEEP),)), "home")
    assert a.ask_c == 52.0 and a.mid_c == 50.0
    assert a.avg_fill_c == pytest.approx(52.0)
    # buying away walks the mirrored book: away ask = 100 - home bid
    b = gates.assess(state(bids=((48.0, DEEP),), asks=((52.0, DEEP),)), "away")
    assert b.ask_c == pytest.approx(52.0)


def test_depth_gate_caps_ticket_at_a_quarter_of_dollars_within_1c():
    thin = gates.assess(state(asks=((50.1, 1500.0),)), "home")     # $751 within 1c -> $250 is 33%
    assert not gate(thin, "depth").passed
    deep = gates.assess(state(asks=((50.1, 3000.0),)), "home")     # $1,503 -> 17%
    assert gate(deep, "depth").passed


def test_slippage_gate_fails_when_the_ticket_does_not_fill_within_3c():
    a = gates.assess(state(asks=((50.1, 100.0), (55.0, DEEP)),), "home")
    assert not gate(a, "slippage").passed


def test_freshness_fails_on_an_old_book_or_benchmark():
    assert not gate(gates.assess(state(book_age_min=45), "home"), "freshness").passed
    assert not gate(gates.assess(state(bench_age_min=45), "home"), "freshness").passed
    assert gate(gates.assess(state(book_age_min=10, bench_age_min=10), "home"), "freshness").passed
    # news signals need quotes under 5 minutes
    assert not gate(gates.assess(state(book_age_min=10), "home", signal_type="news"), "freshness").passed


def test_net_edge_is_the_lower_of_the_two_methods_after_fill_and_fee():
    a = gates.assess(state(p_home=0.56, p_home_mult=0.55), "home")
    fee = 0.009 * 50.1
    assert a.net_edge_c["power"] == pytest.approx(56 - 50.1 - fee)
    assert a.net_edge_min_c == pytest.approx(55 - 50.1 - fee)


def test_eligibility_fails_after_tip():
    st = state(now=TIP + timedelta(minutes=1), tip=TIP)
    assert not gate(gates.assess(st, "home"), "eligibility").passed


# --- stage 5 ---------------------------------------------------------------------------------

def test_edge_verdict_only_when_every_gate_passes(postponement_ok):
    good = state(p_home=0.56, p_home_mult=0.555)
    card = cards.build(good, "T-2h", signals.find(good))
    assert card["verdict"] == "EDGE" and card["market"]["side"] == "home"
    assert all(g["passed"] for g in card["gates"])

    thin = state(p_home=0.56, p_home_mult=0.555, asks=((50.1, 600.0),))
    card = cards.build(thin, "T-2h", signals.find(thin))
    assert card["verdict"] == "NO EDGE" and "depth" in card["reason"]


def test_no_edge_without_confirmed_postponement_rules():
    good = state(p_home=0.56, p_home_mult=0.555)
    card = cards.build(good, "T-2h", signals.find(good))
    assert card["verdict"] == "NO EDGE" and "postponement" in card["reason"]
    assert "NO EDGE" in cards.render(card)


def _seed(store, *, tip=TIP, book_at=NOW - timedelta(minutes=2), bench_at=NOW - timedelta(minutes=1)):
    store.append("event_map", [
        {"ts": NOW - timedelta(hours=1), "event_id": EID, "source": "sgo", "source_key": "EVT", "home": "ATL",
         "away": "PHI", "tip_utc": tip, "et_date": "2026-12-04", "title": None, "liquid_home_outcome": None},
        {"ts": NOW - timedelta(hours=1), "event_id": EID, "source": "liquid", "source_key": "54724",
         "home": "ATL", "away": "PHI", "tip_utc": tip, "et_date": "2026-12-04", "title": "PHI vs ATL",
         "liquid_home_outcome": "0"}])
    store.append("benchmarks", [
        {"ts": bench_at, "event_id": EID, "market_key": "ml", "side": side, "bench_p": p, "bench_p_mult": p,
         "n_books": 6, "books": "a,b,c,d,e,f", "model_label": "benchmark only", "inputs_fetched_at": bench_at}
        for side, p in (("home", 0.56), ("away", 0.44))])
    store.append("liquid_books", [
        {"fetched_at": book_at, "market_id": "54724", "outcome_id": "0", "side": side, "level": 0,
         "price_c": price, "contracts": DEEP, "n_orders": 1, "event_id": EID, "raw_path": "x"}
        for side, price in (("bid", 49.9), ("ask", 50.1))])


def test_cards_run_logs_signals_gates_and_cards_before_tip(store, tmp_path, postponement_ok):
    t2 = TIP - timedelta(hours=2)
    _seed(store, book_at=t2 - timedelta(minutes=2), bench_at=t2 - timedelta(minutes=1))
    out = cards.run(store, t2, at="T-2h", out_dir=tmp_path, settlement={"54724": RULES})
    assert out["markets"] == 1 and out["cards"][0]["verdict"] == "EDGE"
    assert store.count("signals") == 1 and store.count("edge_cards") == 1
    assert store.count("gate_results") == len(gates.GATES)
    types = store.query("select type from signals")["type"].tolist()
    assert types == ["plus_ev"]
    card = json.loads(store.query("select card_json from edge_cards")["card_json"][0])
    assert card["at"] == "T-2h" and card["no_vig"]["n_books"] == 6
    written = list(tmp_path.rglob("*"))
    assert any(p.suffix == ".json" for p in written) and any(p.suffix == ".md" for p in written)


def test_no_card_after_tip(store, tmp_path):
    _seed(store)
    out = cards.run(store, TIP + timedelta(minutes=5), at="T-2h", out_dir=tmp_path, settlement={"54724": RULES})
    assert out["markets"] == 0 and store.count("edge_cards") == 0


def test_state_reads_only_rows_written_by_now(store):
    _seed(store, book_at=NOW + timedelta(minutes=5))           # a book from the future is ignored
    (st,) = load(store, NOW, settlement={"54724": RULES})
    assert st.book is None
    assert not gates.assess(st, "home").passed


def test_named_checkpoint_skips_games_not_at_it(store, tmp_path):
    """2026-12-06 00:01Z: Sunday's T-24h merged with BOS@DET's T-30m and logged 'T-30m' cards for
    games 18 h away. A named checkpoint now builds cards only for games at it; `now` is unfiltered."""
    _seed(store)                                                  # NOW is 180 min before TIP
    for at in ("T-30m", "T-2h"):
        out = cards.run(store, NOW, at=at, out_dir=tmp_path, settlement={"54724": RULES})
        assert out["markets"] == 0
    assert store.count("edge_cards") == 0 and not list(tmp_path.rglob("*.json"))
    out = cards.run(store, NOW, at="now", out_dir=tmp_path, settlement={"54724": RULES})
    assert out["markets"] == 1
    assert cards.at_checkpoint("T-30m", 29) and cards.at_checkpoint("T-2h", 118)
    assert not cards.at_checkpoint("T-30m", 1080) and not cards.at_checkpoint("T-2h", 270)
