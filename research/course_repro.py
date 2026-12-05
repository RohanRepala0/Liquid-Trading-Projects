"""Reproduce the sports-modeling-course numbers that matter to edge_engine (research/sports_modeling_course_review.md).

Needs a clone of github.com/WalrusQuant/sports-modeling-course (MIT, Copyright (c) 2026 WalrusQuant)
at $COURSE_REPO (default /home/user/walrusquant/sports-modeling-course) and `pip install polars`.
Imports only course/ratings.py (pure arithmetic: math, numpy, polars) and reads the course's frozen
parquet files. Never runs the lesson notebooks. Writes research/course_vs_close.json.

Run from the repository root: python -I research/course_repro.py
"""
import math
import sys

import numpy as np
import polars as pl

import json
import os
from pathlib import Path

REPO = os.environ.get("COURSE_REPO", "/home/user/walrusquant/sports-modeling-course")
OUT = Path(__file__).resolve().parent / "course_vs_close.json"
sys.path.insert(0, REPO)
from course.ratings import run_elo, season_environment, walk_forward  # noqa: E402

D = REPO + "/data/"
games = pl.read_parquet(D + "games.parquet")
closes = pl.read_parquet(D + "draftkings_closes.parquet")
players = pl.read_parquet(D + "nba_player_games.parquet")

nba = games.filter(pl.col("league") == "NBA").sort(["game_date", "game_id"])
env = season_environment(nba)
print("NBA 2026 environment:", {k: round(v, 3) for k, v in env.items()})

EPS = 1e-3


def ll(y, p):
    p = np.clip(p, EPS, 1 - EPS)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def brier(y, p):
    return float(np.mean((p - y) ** 2))


def raw(ml):
    return 100 / (ml + 100) if ml > 0 else -ml / (-ml + 100)


def devig(h, a, method):
    ph, pa = raw(h), raw(a)
    s = ph + pa
    if method == "mult":
        return ph / s
    if method == "add":
        return ph - (s - 1) / 2
    if method == "power":
        lo, hi = 1.0, 10.0
        for _ in range(100):
            k = (lo + hi) / 2
            if ph ** k + pa ** k > 1:
                lo = k
            else:
                hi = k
        return ph ** k
    if method == "shin":
        # Shin (1993) via the standard fixed-point on z
        z = 0.0
        for _ in range(200):
            ps = [
                (math.sqrt(z * z + 4 * (1 - z) * q * q / s) - z) / (2 * (1 - z))
                for q in (ph, pa)
            ]
            z_new = sum(ps) - 1 + z  # adjust so probabilities sum to 1
            if abs(z_new - z) < 1e-12:
                break
            z = min(max(z_new, 0.0), 0.5)
        ps = [(math.sqrt(z * z + 4 * (1 - z) * q * q / s) - z) / (2 * (1 - z)) for q in (ph, pa)]
        return ps[0] / sum(ps)
    raise ValueError(method)


# ---- 1. lesson 9: walk-forward points model vs the DraftKings close --------------
wf = walk_forward(nba, prior_games=10, home_edge=env["home_edge"], sigma=env["margin_std"],
                  league_ppg=env["points_per_team"])
j = (wf.join(closes.filter(pl.col("league") == "NBA").select(
        "game_id", "draftkings_home_close_ml", "draftkings_away_close_ml", "draftkings_close_home_prob"),
        on="game_id", how="left")
       .filter(pl.col("result").is_not_null()))
print(f"\nscored NBA games: {j.height}; with numeric DK close: "
      f"{j.filter(pl.col('draftkings_home_close_ml').is_not_null()).height}")

y_all = j["result"].to_numpy()
print("all games  model LL %.4f | coin %.4f | season home rate %.4f" % (
    ll(y_all, j["p_home"].to_numpy()), ll(y_all, np.full(len(y_all), .5)),
    ll(y_all, np.full(len(y_all), y_all.mean()))))

c = j.filter(pl.col("draftkings_home_close_ml").is_not_null())
y = c["result"].to_numpy()
pm = c["p_home"].to_numpy()
H = c["draftkings_home_close_ml"].to_numpy()
A = c["draftkings_away_close_ml"].to_numpy()
pc = {m: np.array([devig(h, a, m) for h, a in zip(H, A)]) for m in ("mult", "add", "power", "shin")}
print("stored close vs our mult devig, max abs diff:",
      float(np.max(np.abs(pc["mult"] - c["draftkings_close_home_prob"].to_numpy()))))

rows = [("points model (walk-forward)", pm)]
# Elo with 538-style constants: K=20, scale 400/ln10, home edge 70 Elo pts (also try the course defaults)
for k, scale, edge, label in [(20, 400 / math.log(10), 70, "Elo K20 (538-style)"),
                              (20, 200, 30, "Elo course defaults")]:
    hist, _ = run_elo(nba, k=k, scale=scale, home_edge=edge)
    elo = hist.filter(pl.col("is_home")).select("game_id", pl.col("expected").alias("p"))
    rows.append((label, c.join(elo, on="game_id", how="left")["p"].to_numpy()))
for m in ("mult", "add", "power", "shin"):
    rows.append((f"DK close, {m} devig", pc[m]))

results = []
for label, p in rows:
    results.append({"source": label, "period": "full season", "games": int(len(y)),
                    "log_loss": round(ll(y, p), 4), "brier": round(brier(y, p), 4)})
print(f"\nGames with a numeric close (n={len(y)}): lower is better")
print(f"{'source':32s} {'log loss':>9s} {'Brier':>8s}")
for label, p in rows:
    print(f"{label:32s} {ll(y, p):9.4f} {brier(y, p):8.4f}")

# second half only (ratings have matured)
half = c["game_date"].to_numpy() >= np.datetime64("2026-01-15")
print(f"\nfrom 2026-01-15 only (n={half.sum()}):")
for label, p in rows:
    results.append({"source": label, "period": "from 2026-01-15", "games": int(half.sum()),
                    "log_loss": round(ll(y[half], p[half]), 4), "brier": round(brier(y[half], p[half]), 4)})
    print(f"{label:32s} {ll(y[half], p[half]):9.4f} {brier(y[half], p[half]):8.4f}")


# ---- 2. does the model add information beyond the close? -------------------------
def logit(p):
    p = np.clip(p, EPS, 1 - EPS)
    return np.log(p / (1 - p))


def logistic_fit(X, yv, iters=50):
    X = np.column_stack([np.ones(len(yv)), X])
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ b))
        W = p * (1 - p)
        H_ = X.T @ (X * W[:, None])
        b = b + np.linalg.solve(H_, X.T @ (yv - p))
    p = 1 / (1 + np.exp(-X @ b))
    cov = np.linalg.inv(X.T @ (X * (p * (1 - p))[:, None]))
    return b, np.sqrt(np.diag(cov))


b, se = logistic_fit(np.column_stack([logit(pc["mult"]), logit(pm)]), y)
print("\nlogit(result) ~ a + b1*logit(close) + b2*logit(model)")
print("  b1 (close) %.3f ± %.3f   b2 (model) %.3f ± %.3f" % (b[1], se[1], b[2], se[2]))
extra = {"close_coef": round(float(b[1]), 3), "close_se": round(float(se[1]), 3),
         "model_coef": round(float(b[2]), 3), "model_se": round(float(se[2]), 3)}
b, se = logistic_fit(logit(pc["mult"]).reshape(-1, 1), y)
print("  close alone: slope %.3f ± %.3f (1.0 = calibrated; >1 = close too timid)" % (b[1], se[1]))

extra["close_alone_slope"], extra["close_alone_se"] = round(float(b[1]), 3), round(float(se[1]), 3)
bets = []
# ---- 3. flat-stake test: back the model where it disagrees with the close --------
print("\nBack the model's side when |model - close| >= threshold (1 unit at DK's actual close price, vig included)")


def payout(ml):
    return ml / 100 if ml > 0 else 100 / -ml


for thr in (0.02, 0.04, 0.06, 0.08, 0.10):
    pnl, n, fair_pnl = 0.0, 0, 0.0
    for p_m, p_c, yy, h, a in zip(pm, pc["mult"], y, H, A):
        if abs(p_m - p_c) < thr:
            continue
        n += 1
        if p_m > p_c:   # back home
            pnl += payout(h) if yy == 1 else -1
            fair_pnl += (1 / p_c - 1) if yy == 1 else -1
        else:           # back away
            pnl += payout(a) if yy == 0 else -1
            fair_pnl += (1 / (1 - p_c) - 1) if yy == 0 else -1
    if n:
        print(f"  threshold {thr:.2f}: {n:4d} bets, ROI at DK price {pnl / n:+.3f}, ROI at no-vig price {fair_pnl / n:+.3f}")
        bets.append({"min_disagreement": thr, "bets": n, "roi_at_dk_price": round(pnl / n, 4),
                     "roi_at_no_vig_price": round(fair_pnl / n, 4)})

# ---- 4. calibration of the close by bin -----------------------------------------
print("\nDK close (mult) calibration, 10 bins:")
bins = np.linspace(0, 1, 11)
idx = np.digitize(pc["mult"], bins) - 1
for i in range(10):
    m = idx == i
    if m.sum() >= 15:
        print(f"  {bins[i]:.1f}-{bins[i+1]:.1f}: n={m.sum():4d} price {pc['mult'][m].mean():.3f} won {y[m].mean():.3f}")

# ---- 5. lesson 3: rest and back-to-backs (NBA) -----------------------------------
long = pl.concat([
    nba.select("game_id", "game_date", pl.col("home_team_abbr").alias("team"), pl.lit(True).alias("home"),
               (pl.col("home_score") - pl.col("away_score")).alias("margin")),
    nba.select("game_id", "game_date", pl.col("away_team_abbr").alias("team"), pl.lit(False).alias("home"),
               (pl.col("away_score") - pl.col("home_score")).alias("margin")),
]).sort(["team", "game_date", "game_id"])
long = long.with_columns((pl.col("game_date") - pl.col("game_date").shift(1).over("team")).dt.total_days().alias("rest"))
g = (nba.join(long.filter(pl.col("home")).select("game_id", pl.col("rest").alias("hr")), on="game_id")
        .join(long.filter(~pl.col("home")).select("game_id", pl.col("rest").alias("ar")), on="game_id")
        .filter(pl.col("hr").is_not_null() & pl.col("ar").is_not_null())
        .with_columns((pl.col("home_score") - pl.col("away_score")).alias("m"),
                      (pl.col("home_score") > pl.col("away_score")).cast(pl.Float64).alias("w"),
                      (pl.col("hr") <= 1).alias("hb2b"), (pl.col("ar") <= 1).alias("ab2b")))
print("\nNBA home edge: margin %.2f pts, home win rate %.3f" % (env["home_edge"], env["home_win_rate"]))
print(g.group_by("hb2b", "ab2b").agg(pl.len().alias("n"), pl.col("m").mean().round(2).alias("home_margin"),
                                    pl.col("w").mean().round(3).alias("home_win")).sort("hb2b", "ab2b"))

# does the close already price rest? residual of result vs close by b2b split
cr = c.join(g.select("game_id", "hb2b", "ab2b"), on="game_id", how="inner")
pcr = np.array([devig(h, a, "mult") for h, a in zip(cr["draftkings_home_close_ml"], cr["draftkings_away_close_ml"])])
cr = cr.with_columns(pl.Series("pc", pcr))
print("close already prices rest? (actual home win minus close price)")
print(cr.group_by("hb2b", "ab2b").agg(pl.len().alias("n"), (pl.col("result") - pl.col("pc")).mean().round(3).alias("won_minus_close"))
        .sort("hb2b", "ab2b"))

# ---- 6. lesson 6: played vs out (top absences) ------------------------------------
p = players.filter(pl.col("league") == "NBA")
print("\nDNP reasons:", p.filter(pl.col("did_not_play"))["dnp_reason"].value_counts().sort("count", descending=True).head(8).to_dicts())

OUT.write_text(json.dumps({"league": "NBA", "season": "2025-26", "scored_games": int(j.height),
                           "games_with_close": int(len(y)), "environment": {k: round(v, 4) for k, v in env.items()},
                           "scores": results, "information_test": extra, "back_the_model": bets,
                           "course_commit": os.popen(f"git -C {REPO} rev-parse --short HEAD").read().strip()},
                          indent=1))
print("wrote", OUT)
