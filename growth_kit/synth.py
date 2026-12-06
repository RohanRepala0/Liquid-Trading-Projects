"""SIMULATED users for practising the kit. None of this is Liquid data.

The generator plants known effects, so the tests can check that each analysis finds them:
  * PROMO_UPLIFT: the true lift, in funded-within-7-days, of the deposit-match test (E1) by channel.
  * HABIT_LIFETIME_X: users active on 3+ days in their first week stay longer. Using 2+ products in week 1
    has no effect of its own: it is only correlated with being active.
  * PROMO_CONVERTER_LIFETIME_X: users the promotion moved to deposit (who would not have otherwise) leave sooner.
Every other number here is an assumption chosen to look plausible, not a benchmark.
"""
from __future__ import annotations

from datetime import datetime, timedelta

import numpy as np
import pandas as pd

START = datetime(2026, 1, 5)          # a Monday; signups run for 12 weeks
SIGNUP_DAYS = 84
OBS_END = START + timedelta(days=210)  # every cohort has 90 days after funding before this
TEST_ID = "E1_deposit_match"
TEST_FROM_DAY = 42                    # E1 runs on signups in weeks 7-12
TREAT_SHARE = 0.8
ELIGIBLE_AFTER_H = 48                 # eligible: identity check passed and no deposit 48 hours after signup
BONUS_USD = 10.0
BONUS_MIN_DEPOSIT = 50.0

CHANNELS = {  # share of signups, identity-check pass rate, share funded within 30 days of passing
    "organic": (0.35, 0.85, 0.45),
    "referral": (0.15, 0.88, 0.50),
    "paid_social": (0.25, 0.70, 0.22),
    "sports_promo": (0.15, 0.75, 0.32),
    "influencer": (0.10, 0.65, 0.18),
}
PROMO_UPLIFT = {"organic": 0.01, "referral": 0.005, "paid_social": 0.05, "sports_promo": 0.06, "influencer": 0.04}
PRODUCTS = ("perps", "sports", "spot", "coinvest")
FIRST_PRODUCT = {"default": (0.45, 0.20, 0.20, 0.15), "sports_promo": (0.25, 0.55, 0.10, 0.10)}
LIFETIME_MEAN_D = {"perps": 55, "sports": 30, "spot": 40, "coinvest": 65}
FEE_MEDIAN_USD = {"perps": 5.0, "sports": 1.5, "spot": 2.0, "coinvest": 3.0}
HABIT_LIFETIME_X = 2.2
PROMO_CONVERTER_LIFETIME_X = 0.6


def generate(n_users: int = 40_000, seed: int = 7) -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    ch_names = list(CHANNELS)
    ch = rng.choice(ch_names, n_users, p=[CHANNELS[c][0] for c in ch_names])
    signup_day = rng.uniform(0, SIGNUP_DAYS, n_users)
    signup = np.array([START + timedelta(days=float(d)) for d in signup_day], dtype="datetime64[us]")
    device = rng.choice(["ios", "android", "web"], n_users, p=[0.5, 0.3, 0.2])

    kyc_ok = rng.random(n_users) < np.array([CHANNELS[c][1] for c in ch])
    kyc_h = rng.exponential(6, n_users)
    kyc_ts = np.where(kyc_ok, signup + (kyc_h * 3600e6).astype("timedelta64[us]"), np.datetime64("NaT"))

    # Natural time to first deposit, in hours after the identity check; inf = no deposit within 30 days.
    trend = 0.005 * (signup_day // 7)                       # cohorts slowly improve
    p_fund = np.array([CHANNELS[c][2] for c in ch]) + trend
    funds = kyc_ok & (rng.random(n_users) < p_fund)
    fast = rng.random(n_users) < 0.55
    fund_h = np.where(fast, rng.exponential(4, n_users), rng.exponential(120, n_users))
    fund_h = np.where(funds & (fund_h <= 30 * 24), fund_h, np.inf)
    hours_from_signup = kyc_h + fund_h                      # inf when not funded

    # E1: random assignment of eligible users in the test weeks, then the planted lift.
    in_test = (signup_day >= TEST_FROM_DAY) & kyc_ok & (kyc_h <= ELIGIBLE_AFTER_H) & (hours_from_signup > ELIGIBLE_AFTER_H)
    treat = in_test & (rng.random(n_users) < TREAT_SHARE)
    converted_by_promo = np.zeros(n_users, bool)
    for c in ch_names:
        elig_c = in_test & (ch == c)
        not_by_7 = (hours_from_signup[elig_c] > 7 * 24).mean() if elig_c.any() else 1.0
        q = PROMO_UPLIFT[c] / max(not_by_7, 1e-9)
        pick = treat & (ch == c) & (hours_from_signup > 7 * 24) & (rng.random(n_users) < q)
        converted_by_promo |= pick
    hours_from_signup = np.where(converted_by_promo, rng.uniform(ELIGIBLE_AFTER_H, 7 * 24, n_users), hours_from_signup)
    funded = np.isfinite(hours_from_signup)

    users = pd.DataFrame({"user_id": np.arange(1, n_users + 1), "signup_ts": signup, "channel": ch,
                          "device": device, "kyc_ts": pd.to_datetime(kyc_ts)})

    dep_rows, trade_rows, wd_rows, cost_rows = [], [], [], []
    obs_end_day = pd.Timestamp(OBS_END).normalize()
    for i in np.flatnonzero(funded):
        uid = i + 1
        f_ts = pd.Timestamp(signup[i]) + pd.Timedelta(hours=float(hours_from_signup[i]))
        promo_user = converted_by_promo[i]
        amount = float(rng.lognormal(np.log(60 if promo_user else 150), 0.8))
        if treat[i] and amount < BONUS_MIN_DEPOSIT and f_ts <= pd.Timestamp(signup[i]) + pd.Timedelta(days=7):
            amount = BONUS_MIN_DEPOSIT + float(rng.uniform(0, 20))  # deposits topped up to claim the bonus
        dep_rows.append((uid, f_ts, amount))
        if treat[i] and f_ts <= pd.Timestamp(signup[i]) + pd.Timedelta(days=7):
            cost_rows.append((uid, TEST_ID, f_ts, BONUS_USD))

        weights = FIRST_PRODUCT["sports_promo" if ch[i] == "sports_promo" else "default"]
        first = PRODUCTS[rng.choice(4, p=weights)]
        p_act = rng.beta(2, 4)                               # share of days active in week 1
        week1_days = rng.random(7) < p_act
        week1_days[0] = True                                 # first trade on the funding day ...
        if rng.random() < 0.18:
            week1_days[0] = False                            # ... except for those who deposit and wait
            week1_days[1:] = week1_days[1:] & (rng.random(6) < 0.5)
        habit = week1_days.sum() >= 3
        life = rng.exponential(LIFETIME_MEAN_D[first]) * (HABIT_LIFETIME_X if habit else 1.0)
        if promo_user:
            life *= PROMO_CONVERTER_LIFETIME_X
        life = max(life, 7.0) if habit else life
        day0 = f_ts.normalize()
        n_days = int(min((obs_end_day - day0).days, np.ceil(life)))
        p_after = p_act * 0.7
        multi = rng.random() < 0.25 + 0.5 * p_act              # trying a second product goes with being active
        other = PRODUCTS[rng.choice([j for j in range(4) if PRODUCTS[j] != first])]
        last_trade = None
        for d in range(n_days):
            active = week1_days[d] if d < 7 else rng.random() < p_after
            if not active:
                continue
            prod = other if (multi and rng.random() < 0.3) else first
            n_tr = int(rng.integers(1, 6))
            fees = float(rng.lognormal(np.log(FEE_MEDIAN_USD[prod]), 0.9)) * n_tr / 2
            trade_rows.append((uid, (day0 + pd.Timedelta(days=d)).date(), prod, n_tr, fees * 1000, fees))
            last_trade = day0 + pd.Timedelta(days=d)
        if rng.random() < 0.6:                               # most leavers take their money with them
            wd_ts = (last_trade or day0) + pd.Timedelta(days=float(rng.uniform(1, 20)))
            if wd_ts < pd.Timestamp(OBS_END) and n_days < (obs_end_day - day0).days:
                wd_rows.append((uid, wd_ts, amount - float(rng.uniform(0, 5))))

    assign = pd.DataFrame({"user_id": np.flatnonzero(in_test) + 1, "test_id": TEST_ID,
                           "arm": np.where(treat[in_test], "treatment", "holdout"),
                           "assigned_ts": pd.to_datetime(signup[in_test]) + pd.Timedelta(hours=ELIGIBLE_AFTER_H)})
    return {
        "users": users,
        "deposits": pd.DataFrame(dep_rows, columns=["user_id", "ts", "amount_usd"]),
        "trade_days": pd.DataFrame(trade_rows, columns=["user_id", "day", "product", "n_trades", "notional_usd", "fees_usd"]),
        "withdrawals": pd.DataFrame(wd_rows, columns=["user_id", "ts", "amount_usd"]),
        "promo_assignments": assign,
        "promo_costs": pd.DataFrame(cost_rows, columns=["user_id", "test_id", "ts", "cost_usd"]),
    }
