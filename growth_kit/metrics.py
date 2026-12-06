"""The plan's metric definitions as SQL over the data contract (growth_kit/schema.py).

Each function takes a DuckDB connection holding the contract tables and returns a DataFrame. A metric only counts
users whose window has fully passed by `obs_end`, so young cohorts are never read as having churned.
"""
from __future__ import annotations

import duckdb
import numpy as np
import pandas as pd

FIRST_FUND = """
first_fund as (select user_id, min(ts) fund_ts from deposits group by 1)
"""

USER_FACTS = f"""
with {FIRST_FUND},
first_trade as (select user_id, min(day) first_day from trade_days group by 1),
first_product as (select user_id, arg_min(product, day) product from trade_days group by 1),
w1 as (
    select t.user_id,
           count(distinct t.day) filter (where t.day < cast(f.fund_ts as date) + 7) w1_days,
           count(distinct t.product) filter (where t.day < cast(f.fund_ts as date) + 7) w1_products,
           bool_or(t.product = 'coinvest' and t.day < cast(f.fund_ts as date) + 7) w1_coinvest
    from trade_days t join first_fund f using (user_id) group by 1),
act as (
    select t.user_id,
           bool_or(t.day between cast(f.fund_ts as date) + 7 and cast(f.fund_ts as date) + 13) wk2,
           bool_or(t.day between cast(f.fund_ts as date) + 22 and cast(f.fund_ts as date) + 29) r30,
           bool_or(t.day between cast(f.fund_ts as date) + 82 and cast(f.fund_ts as date) + 89) r90,
           sum(t.fees_usd) filter (where t.day < cast(f.fund_ts as date) + 90) fees90
    from trade_days t join first_fund f using (user_id) group by 1)
select u.user_id, u.signup_ts, date_trunc('week', u.signup_ts) cohort, u.channel, u.device, u.kyc_ts,
       f.fund_ts, ft.first_day, coalesce(fp.product, 'none') first_product,
       f.fund_ts is not null and f.fund_ts <= u.signup_ts + interval 7 day funded7,
       f.fund_ts is not null and f.fund_ts <= u.signup_ts + interval 30 day funded30,
       epoch(f.fund_ts - u.signup_ts) / 86400 days_to_fund,
       ft.first_day is not null and ft.first_day <= cast(f.fund_ts + interval 48 hour as date) traded48,
       coalesce(w1.w1_days, 0) w1_days, coalesce(w1.w1_products, 0) w1_products, coalesce(w1.w1_coinvest, false) w1_coinvest,
       coalesce(act.wk2, false) wk2, coalesce(act.r30, false) r30, coalesce(act.r90, false) r90,
       coalesce(act.fees90, 0) fees90,
       f.fund_ts + interval 14 day <= $obs_end wk2_mature,
       f.fund_ts + interval 30 day <= $obs_end r30_mature,
       f.fund_ts + interval 90 day <= $obs_end r90_mature
from users u left join first_fund f using (user_id) left join first_trade ft using (user_id)
left join first_product fp using (user_id) left join w1 using (user_id) left join act using (user_id)
"""


def user_facts(con: duckdb.DuckDBPyConnection, obs_end) -> pd.DataFrame:
    """One row per user with every flag the metrics need."""
    return con.execute(USER_FACTS, {"obs_end": pd.Timestamp(obs_end).to_pydatetime()}).df()


def funnel(uf: pd.DataFrame, obs_end) -> pd.DataFrame:
    """Stage counts for users whose 30-day funding window and 30-day retention window have both passed."""
    f = uf[uf.signup_ts + pd.Timedelta(days=60) <= pd.Timestamp(obs_end)]
    stages = [("Signed up", len(f)), ("Identity check passed", f.kyc_ts.notna().sum()),
              ("Funded within 30 days", f.funded30.sum()),
              ("First trade within 48h of funding", (f.funded30 & f.traded48).sum()),
              ("Active in week 2", (f.funded30 & f.wk2).sum()),
              ("Retained at 30 days", (f.funded30 & f.r30).sum())]
    out = pd.DataFrame(stages, columns=["stage", "users"])
    out["share_of_signups"] = out.users / out.users.iloc[0]
    out["share_of_previous"] = out.users / out.users.shift(1)
    return out


def cohort_table(uf: pd.DataFrame) -> pd.DataFrame:
    """The headline metrics by signup week."""
    g = uf.groupby("cohort")
    funded = uf[uf.fund_ts.notna()]
    gf = funded.groupby("cohort")
    return pd.DataFrame({
        "signups": g.size(),
        "funded7": g.funded7.mean(),
        "median_days_to_fund": gf.days_to_fund.median(),
        "traded48": gf.traded48.mean(),
        "wk2_active": funded[funded.wk2_mature].groupby("cohort").wk2.mean(),
        "r30": funded[funded.r30_mature].groupby("cohort").r30.mean(),
        "r90": funded[funded.r90_mature].groupby("cohort").r90.mean(),
    }).reset_index()


def retention_curves(con: duckdb.DuckDBPyConnection, obs_end, weeks: int = 13) -> pd.DataFrame:
    """Share of funded users active in each week after funding, by first product (mature users only)."""
    return con.execute(f"""
        with {FIRST_FUND},
        fp as (select user_id, arg_min(product, day) product from trade_days group by 1),
        base as (select f.user_id, f.fund_ts, coalesce(fp.product, 'none') product from first_fund f
                 left join fp using (user_id) where f.fund_ts + interval ({weeks} * 7) day <= $obs_end),
        wk as (select distinct b.user_id, (t.day - cast(b.fund_ts as date)) // 7 + 1 wk_no
               from base b join trade_days t using (user_id)
               where t.day >= cast(b.fund_ts as date) and t.day < cast(b.fund_ts as date) + {weeks} * 7),
        grid as (select product, w wk_no, count(*) n from base, range(1, {weeks} + 1) r(w) group by all),
        counts as (select g.product, g.wk_no, g.n, count(wk.user_id) act
                   from grid g left join base b on b.product = g.product
                   left join wk on wk.user_id = b.user_id and wk.wk_no = g.wk_no
                   group by g.product, g.wk_no, g.n)
        select product, wk_no, n as "users", act as "active", act / n as "share" from counts order by 1, 2""", {"obs_end": pd.Timestamp(obs_end).to_pydatetime()}).df()


def churn_times(con: duckdb.DuckDBPyConnection, obs_end, gap_days: int = 30) -> pd.DataFrame:
    """Days from funding to churn, where churn is the start of the first 30-day gap with no trade.

    A user whose last trade is within `gap_days` of obs_end has not churned yet: censored (event = 0).
    A funded user who never trades churns on day 0 once `gap_days` have passed.
    `withdrew` marks churned users whose deposits less withdrawals are under $10 (real data: use the balance).
    """
    return con.execute(f"""
        with {FIRST_FUND},
        tdays as (select t.user_id, t.day, lead(t.day) over (partition by t.user_id order by t.day) next_day
                 from trade_days t),
        gap as (select user_id, min(day) churn_day from tdays
                where coalesce(next_day, cast($obs_end as date) + 10000) - day > {gap_days}
                  and day + {gap_days} <= cast($obs_end as date) group by 1),
        bal as (select user_id, sum(amount_usd) dep from deposits group by 1),
        wd as (select user_id, sum(amount_usd) wd from withdrawals group by 1),
        fp as (select user_id, arg_min(product, day) product from trade_days group by 1)
        select f.user_id, coalesce(fp.product, 'none') first_product,
               case when g.churn_day is not null then g.churn_day - cast(f.fund_ts as date)
                    when fp.user_id is null and f.fund_ts + interval {gap_days} day <= $obs_end then 0
                    else cast($obs_end as date) - cast(f.fund_ts as date) end as "days",
               (g.churn_day is not null or (fp.user_id is null and f.fund_ts + interval {gap_days} day <= $obs_end))::int as "event",
               (g.churn_day is not null or fp.user_id is null) and bal.dep - coalesce(wd.wd, 0) < 10 as withdrew
        from first_fund f left join gap g using (user_id) left join fp using (user_id)
        left join bal using (user_id) left join wd using (user_id)""",
                       {"obs_end": pd.Timestamp(obs_end).to_pydatetime()}).df()


def kaplan_meier(days: np.ndarray, event: np.ndarray) -> pd.DataFrame:
    """Share still not churned at each day, allowing for users who have not been watched long enough."""
    df = pd.DataFrame({"days": days, "event": event}).groupby("days").agg(d=("event", "sum"), n=("event", "size"))
    df = df.sort_index()
    at_risk = df.n[::-1].cumsum()[::-1]
    surv = (1 - df.d / at_risk).cumprod()
    return pd.DataFrame({"days": df.index, "at_risk": at_risk.values, "survival": surv.values})
