"""Export the dashboard's datasets as JSON files ({rows, meta}) into dashboard/out/ (gitignored).

python tools/export_dashboard_data.py [--ledger ../NBA_RFQ_2026_Models/bets/ledger.csv]

Inputs, all read-only:
  edge_engine/data/edge.duckdb           benchmarks, Liquid quotes, event map, edge cards
  liquid_sports_test/data/liquid.duckdb  WS1 book metrics (depth and slippage by hours to tip)
  research/course_vs_close.json          the sports-modeling-course reproduction
  the paper ledger (bets/ledger.csv in NBA_RFQ_2026_Models): paper tickets only, no real fills

The paper ledger export stays out of git: this repository is public.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from edge_engine.cards import at_checkpoint  # noqa: E402

OUT = ROOT / "dashboard" / "out"
ENGINE_DB = ROOT / "edge_engine" / "data" / "edge.duckdb"
WS1_DB = ROOT / "liquid_sports_test" / "data" / "liquid.duckdb"
COURSE = ROOT / "research" / "course_vs_close.json"
DEFAULT_LEDGER = ROOT.parent / "NBA_RFQ_2026_Models" / "bets" / "ledger.csv"
PAIR_MAX_MIN = 15          # a Liquid quote pairs with a benchmark only if fetched within 15 minutes of it


def clean(v):
    if v is None:
        return None
    if isinstance(v, float):
        return None if math.isnan(v) or math.isinf(v) else round(v, 4)
    if isinstance(v, (pd.Timestamp, datetime)):
        t = pd.Timestamp(v)
        t = t.tz_localize("UTC") if t.tzinfo is None else t.tz_convert("UTC")
        return t.strftime("%Y-%m-%dT%H:%M:%SZ")
    if hasattr(v, "item"):
        return clean(v.item())
    return v


def records(df: pd.DataFrame) -> list[dict]:
    return [{k: clean(v) for k, v in r.items()} for r in df.to_dict("records")]


def write(name: str, rows: list[dict], inputs: str) -> Path:
    meta = [{"label": "export_dashboard_data.py", "value": Path(__file__).read_text(), "type": "code",
             "lang": "python"},
            {"label": "Input", "value": inputs},
            {"label": "Exported at", "value": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}]
    path = OUT / f"{name}.json"
    path.write_text(json.dumps({"rows": rows, "meta": meta}, indent=None, separators=(",", ":")))
    return path


def paper_tickets(ledger: Path) -> list[dict]:
    l = pd.read_csv(ledger)
    if l.apply(lambda c: c.astype(str).str.lower().str.contains("fanduel")).any().any():
        raise SystemExit("ledger mentions FanDuel: refusing to export")
    df = pd.DataFrame({
        "ticket": range(1, len(l) + 1),
        "date": l.date_et, "game": l.game, "venue": l.venue, "player": l.player, "stat": l.stat,
        "contract": l.contract, "side": l.side,
        "entry_c": (100 * l.cost).round(2), "our_prob": l.p_blend.round(4), "market_prob": l.p_market.round(4),
        "stake_usd": l.suggested_stake_usd, "pnl_usd": l.pnl_suggested_usd,
        "won": (l.outcome == "won").astype(int), "clv_c": (100 * l.clv).round(2),
        "real_fill": l.filled_contracts.fillna(0).gt(0).astype(int)})
    return records(df)


def liquid_vs_consensus(con) -> list[dict]:
    df = con.execute(f"""
        with tips as (select event_id, any_value(tip_utc) tip from event_map where source = 'sgo' group by 1),
        b as (select ts, event_id, bench_p, bench_p_mult, n_books, inputs_fetched_at from benchmarks
              where market_key = 'ml' and side = 'home' and bench_p is not null),
        l as (select fetched_at, event_id, min(price) bid, max(price) ask from raw_quotes
              where source = 'liquid' and market_key = 'ml' and side = 'home' group by 1, 2)
        select b.event_id, b.ts, l.fetched_at liquid_at, tips.tip, b.n_books,
               100 * b.bench_p consensus_power_c, 100 * b.bench_p_mult consensus_mult_c,
               100 * l.bid liquid_bid_c, 100 * l.ask liquid_ask_c, 50 * (l.bid + l.ask) liquid_mid_c,
               b.inputs_fetched_at
        from b asof join l on b.event_id = l.event_id and b.ts >= l.fetched_at
        join tips on tips.event_id = b.event_id
        order by b.event_id, b.ts""").df()
    fresh = ((df.ts - df.liquid_at).dt.total_seconds() <= PAIR_MAX_MIN * 60) & \
            ((df.ts - df.inputs_fetched_at).dt.total_seconds() <= PAIR_MAX_MIN * 60)
    df = df[fresh].copy()
    df["minutes_to_tip"] = ((df.tip - df.ts).dt.total_seconds() / 60).round()
    df["gap_power_c"] = df.liquid_mid_c - df.consensus_power_c
    df["gap_mult_c"] = df.liquid_mid_c - df.consensus_mult_c
    df["home"] = df.event_id.str.split("@").str[1]
    df["game"] = df.event_id.str.split("_").str[1].str.replace("@", " at ")
    df["key"] = df.event_id + " " + df.ts.dt.strftime("%H:%MZ")
    cols = ["key", "event_id", "game", "home", "ts", "minutes_to_tip", "n_books", "consensus_power_c",
            "consensus_mult_c", "liquid_bid_c", "liquid_ask_c", "liquid_mid_c", "gap_power_c", "gap_mult_c"]
    return records(df[cols])


def edge_cards(con) -> list[dict]:
    df = con.execute("select ts, event_id, verdict, net_edge, reason, card_json from edge_cards order by ts").df()
    rows = []
    for r in df.itertuples():
        c = json.loads(r.card_json)
        if not at_checkpoint(c.get("at", "now"), c["market"].get("minutes_to_tip", 0)):
            continue                     # logged under the wrong label (see reports/cards/OFF_CHECKPOINT.md)
        failed = [g["gate"] for g in c.get("gates", []) if not g.get("passed")]
        rows.append({"card": f"{r.event_id} {c.get('at')} {clean(r.ts)}", "ts": clean(r.ts), "event_id": r.event_id,
                     "at": c.get("at"), "team": c["market"]["team"], "side": c["market"]["side"],
                     "minutes_to_tip": c["market"].get("minutes_to_tip"), "verdict": r.verdict,
                     "net_edge_c": clean(r.net_edge), "ask_c": clean(c["price"].get("ask_c")),
                     "depth_1c_usd": clean(c["price"].get("depth_within_1c_usd")),
                     "failed_gates": ", ".join(failed), "reason": r.reason})
    return rows


def liquid_depth() -> list[dict]:
    con = duckdb.connect(str(WS1_DB), read_only=True)
    try:
        df = con.execute("""
            select m.ts, m.market_id, any_value(k.title) title, any_value(k.competition) competition,
                   any_value(k.kind) kind, m.hours_to_tip, m.spread, m.ask_1c, m.slip_1000, m.fill_1000
            from book_metrics m join markets k on k.market_id = m.market_id and k.outcome_id = m.outcome_id
            where m.outcome_id = '0' and m.ask_1c is not null and m.hours_to_tip > 0
              and (k.kind = 'nba_game' or (k.kind = 'other_sport' and k.competition = 'NFL'))
            group by all order by m.ts""").df()
    finally:
        con.close()
    df["league"] = df.competition.where(df.kind != "nba_game", "NBA")
    df["snapshot"] = df.market_id.astype(str) + " " + pd.to_datetime(df.ts, utc=True).dt.strftime("%m-%d %H:%MZ")
    cols = ["snapshot", "ts", "market_id", "title", "league", "hours_to_tip", "spread", "ask_1c", "slip_1000",
            "fill_1000"]
    return records(df[cols])


def course() -> list[dict]:
    d = json.loads(COURSE.read_text())
    return [{"row": f"{s['source']} | {s['period']}", **s} for s in d["scores"]]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger", type=Path, default=DEFAULT_LEDGER)
    args = ap.parse_args(argv)
    OUT.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(ENGINE_DB), read_only=True)
    try:
        out = {
            "liquid_vs_consensus": write("liquid_vs_consensus", liquid_vs_consensus(con),
                                         "edge_engine/data/edge.duckdb: benchmarks (home, ml) joined to Liquid's "
                                         f"quote fetched within {PAIR_MAX_MIN} minutes"),
            "edge_cards": write("edge_cards", edge_cards(con), "edge_engine/data/edge.duckdb: edge_cards, leaving out cards whose label does not match their minutes to tip"),
        }
    finally:
        con.close()
    out["liquid_depth"] = write("liquid_depth", liquid_depth(),
                                "liquid_sports_test/data/liquid.duckdb: book_metrics (outcome 0) and markets")
    out["paper_tickets"] = write("paper_tickets", paper_tickets(args.ledger),
                                 f"{args.ledger.name} from NBA_RFQ_2026_Models/bets: paper tickets at suggested sizes")
    out["course_vs_close"] = write("course_vs_close", course(), "research/course_vs_close.json")
    for k, p in out.items():
        n = len(json.loads(p.read_text())["rows"])
        print(f"{k:22s} {n:4d} rows  {p.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
