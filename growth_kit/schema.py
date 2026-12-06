"""The data contract: the five tables every analysis in the kit reads.

Liquid's warehouse would supply these tables under the same names and columns; the synthetic generator writes
them for practice. All times are UTC. Money is in USD.

  users             one row per signup
  deposits          one row per deposit
  trade_days        one row per user per UTC day with at least one trade (daily totals)
  withdrawals       one row per withdrawal
  promo_assignments one row per user per test: arm chosen at random when the user became eligible
  promo_costs       one row per promotion payout (bonus, rebate)
"""
from __future__ import annotations

import duckdb

DDL = """
create table users (
    user_id     bigint primary key,
    signup_ts   timestamp not null,
    channel     varchar not null,      -- acquisition channel: organic, referral, paid_social, sports_promo, influencer
    device      varchar not null,      -- ios, android, web
    kyc_ts      timestamp              -- identity check passed; null if not (yet) passed
);
create table deposits (
    user_id     bigint not null,
    ts          timestamp not null,
    amount_usd  double not null
);
create table trade_days (
    user_id     bigint not null,
    day         date not null,
    product     varchar not null,      -- perps, spot, sports, coinvest (Co-Invest order)
    n_trades    integer not null,
    notional_usd double not null,
    fees_usd    double not null
);
create table withdrawals (
    user_id     bigint not null,
    ts          timestamp not null,
    amount_usd  double not null
);
create table promo_assignments (
    user_id     bigint not null,
    test_id     varchar not null,
    arm         varchar not null,      -- treatment or holdout
    assigned_ts timestamp not null
);
create table promo_costs (
    user_id     bigint not null,
    test_id     varchar not null,
    ts          timestamp not null,
    cost_usd    double not null
);
"""

TABLES = ("users", "deposits", "trade_days", "withdrawals", "promo_assignments", "promo_costs")


def load(con: duckdb.DuckDBPyConnection, frames: dict) -> None:
    """Create the contract tables and fill them from pandas frames with the same columns."""
    con.execute(DDL)
    for name in TABLES:
        df = frames[name]  # noqa: F841 (read by duckdb's replacement scan)
        con.execute(f"insert into {name} select * from df")
