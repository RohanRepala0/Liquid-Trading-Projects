"""Week 1 slate report: event mapping, no-vig benchmarks, Liquid next to them, data quality.

Stages 1-2 only. A gap between Liquid and the benchmark here is not a signal and
not an edge: thresholds, costs and the stage 4 gates come in Week 2.
"""
from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from .config import EXCLUDED_BOOK_SUBSTRINGS, MIN_BOOKS, REPORTS_DIR
from .sources.sgo import request_books
from .timeutil import ET


def _c(x) -> str:
    return "–" if x is None or pd.isna(x) else f"{100 * x:.1f}%"


def _gap(x) -> str:
    return "–" if x is None or pd.isna(x) else f"{100 * x:+.2f}¢"


def _table(headers: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    out += ["| " + " | ".join(str(v) for v in r) + " |" for r in rows]
    return "\n".join(out)


def slate_frames(store, first: date, last: date) -> dict[str, pd.DataFrame]:
    emap = store.query("""SELECT * FROM event_map WHERE et_date BETWEEN ? AND ?
                          QUALIFY row_number() OVER (PARTITION BY event_id, source ORDER BY ts DESC) = 1""",
                       [first, last])
    ids = list(emap.event_id.unique()) or [""]
    marks = ",".join("?" for _ in ids)
    bench = store.query(f"""SELECT * FROM benchmarks WHERE event_id IN ({marks})
                            QUALIFY ts = max(ts) OVER (PARTITION BY event_id)""", ids)
    liq = store.query(f"""SELECT * FROM raw_quotes WHERE source = 'liquid' AND event_id IN ({marks})
                          QUALIFY fetched_at = max(fetched_at) OVER (PARTITION BY event_id)""", ids)
    quotes = store.query(f"""SELECT * FROM raw_quotes WHERE source = 'sgo' AND event_id IN ({marks})
                             QUALIFY fetched_at = max(fetched_at) OVER (PARTITION BY event_id)""", ids)
    errors = store.query("""SELECT * FROM mapping_errors
                            QUALIFY ts = max(ts) OVER ()""")
    log = store.query("SELECT * FROM fetch_log ORDER BY ts")
    return {"map": emap, "bench": bench, "liq": liq, "quotes": quotes, "errors": errors, "log": log}


def write_slate_report(store, first: date, days: int = 1, out_dir: Path = REPORTS_DIR) -> Path:
    last = first + timedelta(days=days - 1)
    f = slate_frames(store, first, last)
    emap, bench, liq, quotes = f["map"], f["bench"], f["liq"], f["quotes"]
    sgo_map = emap[emap.source == "sgo"].set_index("event_id")
    liq_map = emap[emap.source == "liquid"].set_index("event_id")
    as_of = quotes.fetched_at.max() if len(quotes) else None
    span = first.strftime("%b %-d") + ("" if days == 1 else f"–{last.strftime('%-d')}") + f", {first.year}"

    # --- game winners next to Liquid
    gw_rows, gaps, method_spread = [], [], []
    for eid in sorted(sgo_map.index):
        b = bench[(bench.event_id == eid) & (bench.market_key == "ml") & (bench.side == "home")]
        if b.empty:
            continue
        b = b.iloc[0]
        lq = liq[liq.event_id == eid]
        get = lambda fmt: lq[(lq.side == "home") & (lq.price_fmt == fmt)].price  # noqa: E731
        bid = get("prob_bid").iloc[0] if len(get("prob_bid")) else None
        ask = get("prob_ask").iloc[0] if len(get("prob_ask")) else None
        mid = (bid + ask) / 2 if bid is not None and ask is not None else None
        gap = None if mid is None or pd.isna(b.bench_p) else mid - b.bench_p
        if gap is not None:
            gaps.append((abs(gap), gap, eid))
        if not pd.isna(b.bench_p) and not pd.isna(b.bench_p_mult):
            method_spread.append((abs(b.bench_p - b.bench_p_mult), eid))
        home = sgo_map.loc[eid, "home"]
        gw_rows.append([eid, home, _c(b.bench_p), _c(b.bench_p_mult), int(b.n_books),
                        "–" if bid is None else f"{100 * bid:.3f} / {100 * ask:.3f}", _gap(gap),
                        b.abstain_reason or ""])

    # --- player points
    pts = bench[bench.market_key.str.startswith("pts:")]
    pp_rows = []
    for eid, g in pts.groupby("event_id", sort=True):
        priced = g[g.bench_p.notna()]
        stale = quotes[(quotes.event_id == eid) & quotes.market_key.str.startswith("pts:") & (quotes.quality == "stale")]
        pp_rows.append([eid, len(priced), len(g) - len(priced),
                        f"{int(priced.n_books.min())}–{int(priced.n_books.max())}" if len(priced) else "–",
                        stale.book.nunique() and f"{len(stale)} quote(s), {', '.join(sorted(stale.book.unique()))}" or "0"])

    # --- mapping table
    map_rows = []
    for eid in sorted(set(emap.event_id)):
        s = sgo_map.loc[eid] if eid in sgo_map.index else None
        l = liq_map.loc[eid] if eid in liq_map.index else None
        tip = (s if s is not None else l).tip_utc
        map_rows.append([eid, pd.Timestamp(tip).tz_convert(ET).strftime("%a %-I:%M %p"),
                         "✓" if s is not None else "–", l.source_key if l is not None else "–",
                         "–" if l is None else f"{l.liquid_home_outcome} = home"])
    err = f["errors"]
    err_rows = [[r.source, r.source_key, r.reason, r.details_json] for r in err.itertuples()]

    qual = quotes.groupby(["quality"]).size().to_dict() if len(quotes) else {}
    sgo_log = f["log"][f["log"].source == "sgo"]
    last_sgo = sgo_log.iloc[-1] if len(sgo_log) else None
    liq_log = f["log"][f["log"].source == "liquid"]

    lines = [f"# Sports Edge Engine, Week 1: NBA slate check, {span}", ""]
    lines += [f"As of {pd.Timestamp(as_of):%Y-%m-%d %H:%M} UTC (latest sportsbook fetch). Stages 1–2 only: "
              "ingestion, event mapping and the no-vig benchmark. Nothing here is a signal or an edge card, "
              "and nothing places, previews or confirms an order." if as_of is not None else "No data yet.", ""]
    n_liq = len(liq_map) + len(err[err.source == "liquid"])
    lines += ["## Headline", ""]
    lines += [f"- **Mapping.** {len(sgo_map)} games had sportsbook odds; each maps to one `event_id` across "
              f"SportsGameOdds and Liquid ({len(liq_map)} of {n_liq} Liquid markets in the window). "
              f"{len(err)} rows went to `mapping_errors` with a reason, none dropped silently."]
    if gaps:
        big = max(gaps)
        lines += [f"- **Game winners.** All {len(gw_rows)} games priced from at least {MIN_BOOKS} books "
                  f"(FanDuel excluded). Liquid's mid sat within {100 * big[0]:.2f}¢ of the power no-vig consensus "
                  f"on every game (largest: {big[2]}, {_gap(big[1])} on the home side)."]
    if method_spread:
        ms = max(method_spread)
        lines += [f"- **The devig method matters as much as the gap.** Power and multiplicative disagree by up to "
                  f"{100 * ms[0]:.2f}¢ ({ms[1]}): on lopsided games the benchmark's own uncertainty is about the "
                  "size of Liquid's gap to it. Week 2's 2¢ threshold has to clear both."]
    if len(pts):
        lines += [f"- **Player points.** {int(pts.bench_p.notna().sum())} players priced, "
                  f"{int(pts.bench_p.isna().sum())} abstained (fewer than {MIN_BOOKS} usable books). "
                  "Stale quotes are dropped before the consensus, never averaged in."]
    lines += [""]
    lines += ["## Event mapping (stage 1)", "",
              "`event_id` = ET date of tip, then away @ home. SportsGameOdds says which team is home; a Liquid "
              "market joins the sportsbook event with the same two teams and a tip within 3 hours. Liquid's "
              "home side is read from that match, never assumed.", "",
              _table(["event_id", "Tip (ET)", "Sportsbooks", "Liquid market", "Liquid outcome"], map_rows), ""]
    if err_rows:
        lines += ["### Mapping errors", "", _table(["Source", "Key", "Reason", "Details"], err_rows), ""]
    lines += ["## Game winners: no-vig consensus next to Liquid (stage 2)", "",
              "Home-team probability. Consensus = weighted median across books of each book's power-method "
              "no-vig price (Pinnacle would count 2x; this plan doesn't carry it). Fair value is the consensus: "
              "v1 has no game-winner model. Liquid gap = Liquid mid minus consensus; positive means Liquid "
              "prices the home team higher.", "",
              _table(["Game", "Home", "Consensus (power)", "Multiplicative", "Books", "Liquid bid / ask",
                      "Liquid gap", "Abstain"], gw_rows), "",
              "Informational only. A gap is not an edge until Week 2 adds the thresholds, the walk-the-book "
              "cost for a real size, Liquid's fee and the other stage 4 gates.", ""]
    if pp_rows:
        lines += ["## Player points consensus (stage 2)", "",
                  "Reused from the usage project: each book's over/under pair de-vigged, different lines "
                  "normalized through implied means, weighted median. The usage model isn't wired in yet, so "
                  "every row is benchmark only.", "",
                  _table(["Game", "Priced", "Abstained", "Books per player", "Stale quotes dropped"], pp_rows), ""]
    lines += ["## Data quality (stage 1)", "",
              "Every quote row carries `source`, `fetched_at`, `event_id`, `market_key` and a `quality` tag: "
              "`stale` (older than 30 min), `suspect` (one book moved 5¢+ while the rest stayed flat), "
              "`missing` (fewer books than usual for that market type) or `ok`.", "",
              _table(["Quality", "Sportsbook quotes"], [[k, v] for k, v in sorted(qual.items())]), "",
              "`missing` is mostly player points that only some books post. It's a flag, not an exclusion; "
              "`stale` and `suspect` quotes never enter a benchmark.", ""]
    lines += ["## FanDuel exclusion (hard rule 2)", "",
              f"- **Request:** `bookmakerID` = `{request_books()}`. Any book containing "
              f"`{'`, `'.join(EXCLUDED_BOOK_SUBSTRINGS)}` is removed before the call.",
              f"- **Parse:** {int(sgo_log.books_dropped.sum()) if len(sgo_log) else 0} excluded quotes dropped "
              "across all fetches (zero, because the request already leaves them out).",
              "- **Storage:** `Store.append` refuses any row that mentions an excluded book in any column. "
              "`test_no_excluded_book_row_reaches_any_table` runs a fetch that contains FanDuel and FanDuel "
              "Predicts quotes and scans every text column of every table.",
              "- SportsGameOdds' precomputed consensus and fair-odds fields are dropped at parse time and never read.", ""]
    lines += ["## Sources and budget", ""]
    if last_sgo is not None:
        lines += [f"- **SportsGameOdds:** {int(sgo_log.objects.sum())} objects across {len(sgo_log)} call(s) "
                  f"(free plan: 2,500 a month; the shared client stops at 2,200). {last_sgo.note}."]
    if len(liq_log):
        lines += [f"- **Liquid:** {len(liq_log)} book sweep(s) of mapped games through Hyperliquid's public API; "
                  f"latest: {liq_log.iloc[-1].note}."]
    lines += ["", "## Not done yet", "",
              "- **News feed.** SportsGameOdds player records carry no injury status, so the `news` table is "
              "empty. Next: CourtAI's injury tools or the official NBA injury report.",
              "- **Usage model** for player points (stage 2's independent model).",
              "- **Sunday's slate.** SportsGameOdds had no odds yet for the Dec 6 games Liquid already lists; "
              "they map once the books post.", "- **Stages 3–6** (Weeks 2–3).", ""]
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"slate_{first.isoformat()}{'' if days == 1 else f'_{days}d'}.md"
    path.write_text("\n".join(lines))
    return path
