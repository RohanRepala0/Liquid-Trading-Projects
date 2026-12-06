"""Test design and readout: sample size, lift with a confidence interval, lift by segment, and a logistic model.

Standard library and numpy only, so the kit runs anywhere the rest of the repo does.
"""
from __future__ import annotations

from math import sqrt
from statistics import NormalDist

import numpy as np
import pandas as pd

Z = NormalDist()


def n_per_arm(p0: float, mde: float, alpha: float = 0.05, power: float = 0.8, treat_share: float = 0.5) -> dict:
    """Users needed to detect an absolute lift `mde` over baseline rate `p0` (two-sided test of two proportions).

    `treat_share` is the share of eligible users sent the promotion; the rest are the holdout.
    """
    k = treat_share / (1 - treat_share)               # treatment users per holdout user
    p1 = p0 + mde
    pbar = (p0 + k * p1) / (1 + k)
    za, zb = Z.inv_cdf(1 - alpha / 2), Z.inv_cdf(power)
    n_hold = (za * sqrt(pbar * (1 - pbar) * (1 + 1 / k)) + zb * sqrt(p0 * (1 - p0) + p1 * (1 - p1) / k)) ** 2 / mde ** 2
    n_hold = int(np.ceil(n_hold))
    n_treat = int(np.ceil(k * n_hold))
    return {"holdout": n_hold, "treatment": n_treat, "total": n_hold + n_treat}


def lift(treat: np.ndarray, hold: np.ndarray, alpha: float = 0.05) -> dict:
    """Difference in mean outcome, treatment minus holdout, with a normal-approximation interval."""
    t, h = np.asarray(treat, float), np.asarray(hold, float)
    d = t.mean() - h.mean()
    se = sqrt(t.var(ddof=1) / len(t) + h.var(ddof=1) / len(h))
    z = Z.inv_cdf(1 - alpha / 2)
    return {"treatment": t.mean(), "holdout": h.mean(), "lift": d, "lo": d - z * se, "hi": d + z * se,
            "p_value": 2 * (1 - Z.cdf(abs(d) / se)) if se > 0 else float("nan"), "n_treat": len(t), "n_hold": len(h)}


def promo_readout(uf: pd.DataFrame, assign: pd.DataFrame, costs: pd.DataFrame, test_id: str,
                  segment: str = "channel") -> tuple[dict, pd.DataFrame]:
    """Overall and per-segment lift in funded-within-7-days, cost per extra funded user, and the revenue guardrail.

    Every assigned user is counted in their arm whether or not they saw or claimed the promotion.
    """
    a = assign[assign.test_id == test_id][["user_id", "arm"]].merge(uf, on="user_id")
    c = costs[costs.test_id == test_id].groupby("user_id").cost_usd.sum()
    a["cost"] = a.user_id.map(c).fillna(0.0)
    a["net90"] = a.fees90 - a.cost
    t, h = a[a.arm == "treatment"], a[a.arm == "holdout"]
    overall = lift(t.funded7, h.funded7)
    extra = overall["lift"] * len(t)
    overall.update({"spend_usd": t.cost.sum(), "extra_funded": extra,
                    "cost_per_extra_funded": t.cost.sum() / extra if extra > 0 else float("inf"),
                    "net90": lift(t.net90, h.net90)})
    rows = []
    for seg, g in a.groupby(segment):
        gt, gh = g[g.arm == "treatment"], g[g.arm == "holdout"]
        r = lift(gt.funded7, gh.funded7)
        ex = r["lift"] * len(gt)
        r.update({segment: seg, "spend_usd": gt.cost.sum(), "extra_funded": ex,
                  "extra_per_1k_usd": 1000 * ex / gt.cost.sum() if gt.cost.sum() > 0 else float("nan")})
        rows.append(r)
    return overall, pd.DataFrame(rows).set_index(segment).sort_values("lift", ascending=False)


def logistic(X: pd.DataFrame, y: np.ndarray, iters: int = 50, ridge: float = 1e-6) -> pd.DataFrame:
    """Logistic regression by Newton's method. Returns coefficient, standard error and odds ratio per column."""
    Xm = np.column_stack([np.ones(len(X)), X.to_numpy(float)])
    y = np.asarray(y, float)
    b = np.zeros(Xm.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-Xm @ b))
        w = p * (1 - p)
        H = Xm.T @ (Xm * w[:, None]) + ridge * np.eye(len(b))
        step = np.linalg.solve(H, Xm.T @ (y - p) - ridge * b)
        b += step
        if np.abs(step).max() < 1e-8:
            break
    se = np.sqrt(np.diag(np.linalg.inv(H)))
    return pd.DataFrame({"coef": b, "se": se, "odds_ratio": np.exp(b)}, index=["intercept", *X.columns])


def predict(model: pd.DataFrame, X: pd.DataFrame) -> np.ndarray:
    z = model.coef["intercept"] + X.to_numpy(float) @ model.coef[list(X.columns)].to_numpy()
    return 1 / (1 + np.exp(-z))


def habit_features(uf: pd.DataFrame) -> pd.DataFrame:
    """First-week actions and channel dummies for funded users whose 30-day window has passed."""
    f = uf[uf.fund_ts.notna() & uf.r30_mature].copy()
    X = pd.DataFrame({"active_3plus_days_w1": f.w1_days >= 3, "two_plus_products_w1": f.w1_products >= 2,
                      "used_coinvest_w1": f.w1_coinvest, "first_trade_within_48h": f.traded48}, index=f.index)
    chans = sorted(f.channel.unique())
    for c in chans[1:]:
        X[f"channel_{c}"] = f.channel == c
    return X.astype(float), f


def habit_table(uf: pd.DataFrame) -> pd.DataFrame:
    """Raw and channel-adjusted association of each first-week action with 30-day retention."""
    X, f = habit_features(uf)
    model = logistic(X, f.r30.to_numpy())
    rows = []
    for col in [c for c in X.columns if not c.startswith("channel_")]:
        did = X[col] == 1
        rows.append({"action": col, "share_who_did_it": did.mean(), "r30_if_did": f.r30[did].mean(),
                     "r30_if_not": f.r30[~did].mean(), "adjusted_odds_ratio": model.odds_ratio[col],
                     "or_lo": np.exp(model.coef[col] - 1.96 * model.se[col]),
                     "or_hi": np.exp(model.coef[col] + 1.96 * model.se[col])})
    return pd.DataFrame(rows).sort_values("adjusted_odds_ratio", ascending=False)
