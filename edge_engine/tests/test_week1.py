"""Week 1 acceptance tests (handoff section 8): stages 1-2."""
from __future__ import annotations

from datetime import date, timedelta

import pandas as pd
import pytest
from cold_start_usage.odds_math import devig, american_to_prob, no_vig_two_way

from edge_engine import benchmark, config, ingest
from edge_engine.events import map_events
from edge_engine.quality import tag
from edge_engine.sources import liquid as liquid_src
from edge_engine.sources import sgo as sgo_src
from edge_engine.store import SCHEMA, AppendOnlyError, FanDuelLeak

from .fakes import NOW, TIP, FakeHL, FakeSGO, ml_odds, outcome_meta, pts_odds, sgo_event

SLATE = date(2026, 12, 4)


@pytest.fixture(autouse=True)
def isolated_raw(tmp_path, monkeypatch):
    monkeypatch.setattr(sgo_src, "RAW_DIR", tmp_path / "raw")
    monkeypatch.setattr(liquid_src, "RAW_DIR", tmp_path / "raw")
    monkeypatch.setattr(liquid_src, "latest_saved_outcome_meta", lambda: None)
    monkeypatch.setattr(liquid_src, "TESTING_RAW_DIR", tmp_path / "testing_raw")
    monkeypatch.setattr(sgo_src.usage_config, "request_bookmaker_filter",
                        lambda path=None: "betmgm,draftkings,fanduel,FanDuel_Predicts,caesars")


def full_event(extra_books=None):
    books = {"draftkings": ("-150", "+130"), "betmgm": ("-145", "+125"), "caesars": ("-155", "+135")}
    books.update(extra_books or {})
    odds = {**ml_odds(books),
            **pts_odds("JOEL_EMBIID_1_NBA", 27.5, {b: ("-115", "-105") for b in books})}
    players = {"JOEL_EMBIID_1_NBA": {"playerID": "JOEL_EMBIID_1_NBA", "name": "Joel Embiid",
                                     "teamID": "PHILADELPHIA_76ERS_NBA", "status": "questionable"}}
    return sgo_event(odds=odds, players=players)


def run_ingest(store, events, outcomes=None):
    return ingest.run(store, [SLATE], now=NOW, sgo_client=FakeSGO(events),
                      hl_client=FakeHL(outcomes if outcomes is not None else [outcome_meta()]))


# --- No-vig math ----------------------------------------------------------------------
def test_minus110_both_ways_is_fifty_fifty():
    for method in ("power", "multiplicative"):
        a, b = no_vig_two_way(-110, -110, method)
        assert a == pytest.approx(0.5) and b == pytest.approx(0.5)


def test_power_devig_sums_to_one_and_differs_from_multiplicative():
    q = [american_to_prob(-300), american_to_prob(+240)]
    p, m = devig(q, "power"), devig(q, "multiplicative")
    assert sum(p) == pytest.approx(1) and sum(m) == pytest.approx(1)
    assert p[0] > m[0]          # power shifts margin toward the longshot


# --- FanDuel exclusion (hard rule 2) --------------------------------------------------------
def test_request_never_asks_for_fanduel():
    assert "fanduel" not in (sgo_src.request_books() or "").lower()
    assert sgo_src.request_books() == "betmgm,draftkings,caesars"


@pytest.mark.parametrize("book", ["fanduel", "FanDuel", "fanduel_predicts", "FanDuel Predicts", "fanduelpredicts"])
def test_is_excluded_book(book):
    assert config.is_excluded_book(book)


def test_no_excluded_book_row_reaches_any_table(store):
    # (the name avoids the word: pytest's temp folder carries it, and storage would rightly refuse that path)
    ev = full_event({"fanduel": ("-150", "+130"), "fanduelpredicts": ("-148", "+128")})
    out = run_ingest(store, [ev])
    benchmark.run(store, NOW)
    assert out["excluded_books_dropped_at_parse"] == 8          # 2 books x (2 ml + 2 pts) sides
    for table, cols in SCHEMA.items():
        text_cols = [c.strip().split()[0] for c in cols.replace("\n", " ").split(",") if "VARCHAR" in c]
        for col in text_cols:
            hits = store.query(f"SELECT count(*) AS n FROM {table} WHERE lower({col}) LIKE '%fanduel%'").n.iloc[0]
            assert hits == 0, f"FanDuel reached {table}.{col}"
    assert store.count("raw_quotes") > 0 and store.count("benchmarks") > 0


def test_storage_refuses_a_fanduel_row(store):
    with pytest.raises(FanDuelLeak):
        store.append("raw_quotes", [{"source": "sgo", "book": "draftkings"}, {"source": "sgo", "book": "FanDuel"}])
    with pytest.raises(FanDuelLeak):
        store.append("signals", [{"signal_id": "x", "details_json": '{"best_book": "fanduel_predicts"}'}])
    assert store.count("raw_quotes") == 0 and store.count("signals") == 0


def test_precomputed_consensus_fields_are_never_read(store):
    run_ingest(store, [full_event()])
    q = store.query("SELECT DISTINCT book FROM raw_quotes WHERE source = 'sgo'")
    assert set(q.book) == {"draftkings", "betmgm", "caesars"}


# --- Append-only ---------------------------------------------------------------------------
@pytest.mark.parametrize("sql", [
    "UPDATE raw_quotes SET price = 1",
    "DELETE FROM benchmarks",
    "DROP TABLE news",
    "ALTER TABLE news ADD COLUMN x INT",
    "TRUNCATE signals",
    "INSERT OR REPLACE INTO news VALUES (NULL)",
    "SELECT 1; DELETE FROM news",
    "  -- comment\n update grades set brier = 0",
])
def test_tables_are_append_only(store, sql):
    with pytest.raises(AppendOnlyError):
        store.execute(sql)
    with pytest.raises(AppendOnlyError):
        store.query(sql)


def test_reads_still_work(store):
    assert store.query("SELECT 'update' AS w").w.iloc[0] == "update"


# --- Event-ID mapping ----------------------------------------------------------------------
def test_one_event_maps_to_one_event_id_across_sources(store):
    out = run_ingest(store, [full_event()])
    m = store.query("SELECT * FROM event_map ORDER BY source")
    assert list(m.event_id.unique()) == ["2026-12-04_ATL@PHI"]       # ET date of tip, away @ home
    assert set(m.source) == {"liquid", "sgo"}
    liq = m[m.source == "liquid"].iloc[0]
    assert liq.source_key == "54724"
    assert liq.liquid_home_outcome == "1"          # ATL is participantA but PHI is home: never assumed
    assert out["mapping_errors"] == 0


def test_unmapped_rows_go_to_mapping_errors(store):
    stray = outcome_meta(market_id=59999, a=("BOS", "Boston Celtics"), b=("MIA", "Miami Heat"))
    bad_team = sgo_event(event_id="EVT_BAD", home="SEATTLE_SUPERSONICS_NBA",
                         odds=ml_odds({"draftkings": ("-110", "-110"), "betmgm": ("-110", "-110")}))
    run_ingest(store, [full_event(), bad_team], outcomes=[outcome_meta(), stray])
    e = store.query("SELECT source, source_key, reason FROM mapping_errors ORDER BY source")
    assert list(e.source_key) == ["59999", "EVT_BAD"]
    assert "no sportsbook event" in e.reason.iloc[0] and "unknown team" in e.reason.iloc[1]


def test_tip_more_than_three_hours_apart_does_not_map():
    ev = sgo_src.flatten(full_event(), NOW)
    far = liquid_src.LiquidMarket("1", "ATL", "PHI", "ATL", "PHI", TIP + timedelta(hours=26), "t", None, None)
    rows, errors, _, liq = map_events([ev], [far], NOW)
    assert liq == {} and len(errors) == 1


# --- Quality tags ------------------------------------------------------------------------
def _q(book, price, *, side="home", age_min=0, eid="E", mk="ml"):
    return {"source": "sgo", "event_id": eid, "market_key": mk, "book": book, "side": side, "price": price,
            "line": None, "price_fmt": "american", "fetched_at": NOW, "quote_ts": NOW - timedelta(minutes=age_min)}


def test_quality_stale_suspect_missing_ok():
    rows = [_q("draftkings", "-150"), _q("betmgm", "-150", age_min=45), _q("caesars", "-150"),
            _q("bovada", "-200"),
            _q("draftkings", "-150", eid="F"), _q("betmgm", "-150", eid="F"), _q("caesars", "-150", eid="F"),
            _q("bovada", "-150", eid="F"),
            _q("draftkings", "-150", eid="G")]
    prev = {("E", "ml", b, "home", None): 100 * american_to_prob(-150) for b in ("draftkings", "betmgm", "caesars", "bovada")}
    tag(rows, prev)
    q = {(r["event_id"], r["book"]): r["quality"] for r in rows}
    assert q[("E", "betmgm")] == "stale"
    assert q[("E", "bovada")] == "suspect"            # moved 6.7c while the rest stayed flat
    assert q[("E", "draftkings")] == "ok"
    assert q[("G", "draftkings")] == "missing"        # 1 book where 4 is usual


# --- Benchmark (stage 2) -------------------------------------------------------------------
def _ml_frame(books: dict, quality=None):
    rows = []
    for b, (h, a) in books.items():
        for side, p in (("home", h), ("away", a)):
            rows.append({"book": b, "side": side, "price": float(p), "available": True,
                         "quality": (quality or {}).get(b, "ok"), "fetched_at": pd.Timestamp(NOW)})
    return pd.DataFrame(rows)


def test_fewer_than_two_books_abstains_with_reason():
    rows = benchmark.game_winner(_ml_frame({"draftkings": (-150, 130)}), event_id="E", as_of=NOW)
    assert rows[0]["bench_p"] is None
    assert rows[0]["abstain_reason"] == "only 1 priced book(s), need 2"


def test_two_books_price_and_say_benchmark_only():
    rows = benchmark.game_winner(_ml_frame({"draftkings": (-110, -110), "betmgm": (-110, -110)}),
                                 event_id="E", as_of=NOW)
    assert rows[0]["bench_p"] == pytest.approx(0.5) and rows[1]["bench_p"] == pytest.approx(0.5)
    assert rows[0]["model_label"] == "benchmark only" and rows[0]["abstain_reason"] is None


def test_pinnacle_counts_twice(monkeypatch):
    books = {"pinnacle": (-200, 170), "draftkings": (-110, -110), "betmgm": (-105, -115)}
    p = benchmark.game_winner(_ml_frame(books), event_id="E", as_of=NOW)[0]["bench_p"]
    pin = devig([american_to_prob(-200), american_to_prob(170)], "power")[0]
    # Equal weights would give the middle book (0.5). With Pinnacle at 2x the weights split
    # 2 / 2 between the two highest values, so the weighted median is their midpoint.
    assert p == pytest.approx((0.5 + pin) / 2)
    monkeypatch.setattr(benchmark, "BOOK_WEIGHTS", {})
    assert benchmark.game_winner(_ml_frame(books), event_id="E", as_of=NOW)[0]["bench_p"] == pytest.approx(0.5)


def test_stale_and_suspect_quotes_never_enter_the_benchmark():
    books = {"draftkings": (-110, -110), "betmgm": (-300, 240), "caesars": (-110, -110)}
    rows = benchmark.game_winner(_ml_frame(books, {"betmgm": "stale"}), event_id="E", as_of=NOW)
    assert rows[0]["n_books"] == 2 and rows[0]["bench_p"] == pytest.approx(0.5)
    assert "betmgm: stale" in rows[0]["notes"]


def test_player_points_consensus_and_abstain(store):
    run_ingest(store, [full_event()])
    benchmark.run(store, NOW)
    b = store.query("SELECT * FROM benchmarks WHERE market_key LIKE 'pts:%'")
    assert len(b) == 1 and b.n_books.iloc[0] == 3 and b.line.iloc[0] == 27.5
    assert 0.5 < b.bench_p.iloc[0] < 0.55              # -115/-105 at 27.5: a little over 50%
    one = sgo_event(odds=pts_odds("X_1_NBA", 10.5, {"draftkings": ("-110", "-110")}))
    run_ingest(store, [one])
    benchmark.run(store, NOW + timedelta(minutes=1))
    last = store.query("SELECT * FROM benchmarks WHERE market_key = 'pts:X_1_NBA'")
    assert last.bench_p.isna().all() and "only 1" in last.abstain_reason.iloc[0]


# --- Liquid side resolution ----------------------------------------------------------------
def test_liquid_quotes_follow_the_home_team(store):
    run_ingest(store, [full_event()])
    q = store.query("SELECT side, price_fmt, price FROM raw_quotes WHERE source = 'liquid' ORDER BY side, price_fmt")
    got = {(r.side, r.price_fmt): round(r.price, 4) for r in q.itertuples()}
    # outcome 0 is ATL (away): bid 48, ask 49. PHI (home, outcome 1) mirrors: bid 51, ask 52.
    assert got == {("away", "prob_ask"): 0.49, ("away", "prob_bid"): 0.48,
                   ("home", "prob_ask"): 0.52, ("home", "prob_bid"): 0.51}


def test_news_rows_on_status_change_only(store):
    run_ingest(store, [full_event()])
    run_ingest(store, [full_event()])
    ev = full_event()
    ev["players"]["JOEL_EMBIID_1_NBA"]["status"] = "out"
    run_ingest(store, [ev])
    n = store.query("SELECT status_old, status_new FROM news ORDER BY fetched_at")
    assert list(zip(n.status_old.fillna("-"), n.status_new)) == [("-", "questionable"), ("questionable", "out")]


def test_a_fresh_scheduler_book_is_reused_not_refetched(store, tmp_path):
    import json as _json
    from .fakes import l2_body
    sweep = tmp_path / "testing_raw" / "hl" / "20261204T205800Z_sweep_grid.jsonl"
    sweep.parent.mkdir(parents=True)
    body = l2_body(bids=((0.40, 100, 1),), asks=((0.41, 100, 1),))
    sweep.write_text(_json.dumps({"kind": "sweep_meta"}) + "\n" + _json.dumps(
        {"kind": "l2Book", "coin": "#547240", "market_id": "54724", "outcome_id": "0",
         "received_at": "2026-12-04T20:58:30Z", "body": body}) + "\n")

    class NoCalls(FakeHL):
        def l2book(self, coin):
            raise AssertionError("should have reused the sweep")

    ingest.run(store, [SLATE], now=NOW, sgo_client=FakeSGO([full_event()]), hl_client=NoCalls([outcome_meta()]))
    q = store.query("SELECT price FROM raw_quotes WHERE source = 'liquid' AND side = 'away' AND price_fmt = 'prob_ask'")
    assert q.price.iloc[0] == pytest.approx(0.41)


def test_unmapped_liquid_markets_are_not_fetched(store):
    calls = []

    class Counting(FakeHL):
        def l2book(self, coin):
            calls.append(coin)
            return super().l2book(coin)

    stray = outcome_meta(market_id=59999, a=("BOS", "Boston Celtics"), b=("MIA", "Miami Heat"))
    ingest.run(store, [SLATE], now=NOW, sgo_client=FakeSGO([full_event()]), hl_client=Counting([outcome_meta(), stray]))
    assert calls == ["#547240"]
