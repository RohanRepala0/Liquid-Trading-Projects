"""Append-only DuckDB store (handoff section 5).

Code reads with `query` and writes with `append`; nothing else touches the
connection. `query` and `execute` refuse any statement that would change or
remove a stored row, and `append` refuses any row that mentions FanDuel (the
third of the three FanDuel checks). Raw responses under data/raw/ are the source
of truth; the .duckdb file is gitignored.
"""
from __future__ import annotations

import re
from pathlib import Path

import duckdb
import pandas as pd

from .config import DB_PATH, EXCLUDED_BOOK_SUBSTRINGS


class AppendOnlyError(RuntimeError):
    """A statement tried to change or remove stored rows."""


class FanDuelLeak(RuntimeError):
    """A row mentioning FanDuel reached storage. Nothing from it was written."""


SCHEMA: dict[str, str] = {
    # Stage 1
    "raw_quotes": """fetched_at TIMESTAMPTZ, source VARCHAR, event_id VARCHAR, market_key VARCHAR,
        book VARCHAR, side VARCHAR, price DOUBLE, line DOUBLE, quality VARCHAR, price_fmt VARCHAR,
        quote_ts TIMESTAMPTZ, source_event_id VARCHAR, player_id VARCHAR, available BOOLEAN,
        is_main_line BOOLEAN, raw_path VARCHAR""",
    "liquid_books": """fetched_at TIMESTAMPTZ, market_id VARCHAR, outcome_id VARCHAR, side VARCHAR,
        level INTEGER, price_c DOUBLE, contracts DOUBLE, n_orders INTEGER, event_id VARCHAR,
        raw_path VARCHAR""",
    "news": """fetched_at TIMESTAMPTZ, event_id VARCHAR, player VARCHAR, status_old VARCHAR,
        status_new VARCHAR, source VARCHAR, player_id VARCHAR, team VARCHAR""",
    "event_map": """ts TIMESTAMPTZ, event_id VARCHAR, source VARCHAR, source_key VARCHAR, home VARCHAR,
        away VARCHAR, tip_utc TIMESTAMPTZ, et_date DATE, title VARCHAR, liquid_home_outcome VARCHAR""",
    "mapping_errors": """ts TIMESTAMPTZ, source VARCHAR, source_key VARCHAR, reason VARCHAR,
        details_json VARCHAR""",
    "fetch_log": """ts TIMESTAMPTZ, source VARCHAR, endpoint VARCHAR, params_json VARCHAR,
        objects INTEGER, books_dropped INTEGER, raw_path VARCHAR, note VARCHAR""",
    # Stage 2
    "benchmarks": """ts TIMESTAMPTZ, event_id VARCHAR, market_key VARCHAR, side VARCHAR, bench_p DOUBLE,
        bench_p_mult DOUBLE, n_books INTEGER, books VARCHAR, line DOUBLE, bench_mean DOUBLE,
        model_p DOUBLE, model_minus_bench DOUBLE, model_label VARCHAR, abstain_reason VARCHAR,
        notes VARCHAR, inputs_fetched_at TIMESTAMPTZ""",
    # Stages 3-6 (tables exist now so the schema is fixed; filled from Week 2)
    "signals": """ts TIMESTAMPTZ, signal_id VARCHAR, event_id VARCHAR, market_key VARCHAR, type VARCHAR,
        raw_edge DOUBLE, details_json VARCHAR""",
    "gate_results": """ts TIMESTAMPTZ, signal_id VARCHAR, gate VARCHAR, passed BOOLEAN, value DOUBLE,
        threshold DOUBLE""",
    "edge_cards": """ts TIMESTAMPTZ, event_id VARCHAR, market_key VARCHAR, verdict VARCHAR,
        net_edge DOUBLE, reason VARCHAR, card_json VARCHAR""",
    "results": """event_id VARCHAR, market_key VARCHAR, outcome VARCHAR, venue_close DOUBLE,
        bench_close DOUBLE""",
    "grades": """signal_id VARCHAR, clv_venue DOUBLE, clv_bench DOUBLE, brier DOUBLE, logloss DOUBLE,
        bucket VARCHAR""",
}

_FORBIDDEN = re.compile(
    r"^\s*(UPDATE|DELETE|DROP|ALTER|TRUNCATE|MERGE|REPLACE|COPY|ATTACH|DETACH|IMPORT|VACUUM|CREATE)\b"
    r"|\bINSERT\s+OR\s+REPLACE\b|\bON\s+CONFLICT\b", re.IGNORECASE | re.MULTILINE)


def _strip_sql(sql: str) -> str:
    sql = re.sub(r"--[^\n]*", " ", sql)
    sql = re.sub(r"/\*.*?\*/", " ", sql, flags=re.S)
    return re.sub(r"'(?:[^']|'')*'", "''", sql)      # string literals can't trip the check


def check_read_only(sql: str) -> None:
    body = _strip_sql(sql)
    for stmt in filter(None, (s.strip() for s in body.split(";"))):
        if _FORBIDDEN.search(stmt) or not re.match(r"^\s*(SELECT|WITH|FROM|DESCRIBE|SHOW|PRAGMA\s+table_info)\b",
                                                   stmt, re.I):
            raise AppendOnlyError(f"Tables are append-only; refused: {stmt[:60]!r}")


def mentions_excluded_book(value) -> bool:
    return isinstance(value, str) and any(s in value.lower().replace(" ", "") for s in EXCLUDED_BOOK_SUBSTRINGS)


class Store:
    def __init__(self, path: Path | str = DB_PATH):
        if str(path) != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._con = duckdb.connect(str(path))
        self._con.execute("SET TimeZone='UTC'")
        for table, cols in SCHEMA.items():
            self._con.execute(f"CREATE TABLE IF NOT EXISTS {table} ({cols})")
        self._cols = {t: [c.strip().split()[0] for c in cols.replace("\n", " ").split(",")]
                      for t, cols in SCHEMA.items()}

    def close(self):
        self._con.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def append(self, table: str, rows: list[dict]) -> int:
        if table not in SCHEMA:
            raise KeyError(f"unknown table {table!r}")
        if not rows:
            return 0
        for r in rows:
            unknown = set(r) - set(self._cols[table])
            if unknown:
                raise KeyError(f"{table}: unknown columns {sorted(unknown)}")
            bad = [k for k, v in r.items() if mentions_excluded_book(v)]
            if bad:
                raise FanDuelLeak(f"{table}: a row mentioning an excluded book reached storage "
                                  f"(column {bad[0]}); nothing written")
        cols = self._cols[table]
        self._con.executemany(
            f"INSERT INTO {table} ({', '.join(cols)}) VALUES ({', '.join('?' for _ in cols)})",
            [[r.get(c) for c in cols] for r in rows])
        return len(rows)

    def query(self, sql: str, params: list | None = None) -> pd.DataFrame:
        check_read_only(sql)
        return self._con.execute(sql, params or []).df()

    def execute(self, sql: str, params: list | None = None):
        """Read-only statements only; kept so a stray UPDATE fails loudly instead of quietly working."""
        check_read_only(sql)
        return self._con.execute(sql, params or []).fetchall()

    def count(self, table: str) -> int:
        return int(self.query(f"SELECT count(*) AS n FROM {table}").n.iloc[0])
