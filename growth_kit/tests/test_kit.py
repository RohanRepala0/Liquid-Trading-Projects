"""The kit's methods must recover what the simulation planted. All data here is simulated."""
from __future__ import annotations

import duckdb
import numpy as np
import pandas as pd
import pytest

from growth_kit import experiments as E
from growth_kit import metrics as M
from growth_kit import schema, synth


@pytest.fixture(scope="module")
def world():
    fr = synth.generate(n_users=40_000, seed=1000)
    con = duckdb.connect()
    schema.load(con, fr)
    return fr, con, M.user_facts(con, synth.OBS_END)


def test_sample_size_matches_the_textbook_value():
    # 10% vs 15%, 50/50, 5% two-sided, 80% power: 686 per arm in standard tables (pooled-variance formula)
    assert E.n_per_arm(0.10, 0.05) == {"holdout": 686, "treatment": 686, "total": 1372}
    unequal = E.n_per_arm(0.13, 0.03, treat_share=0.8)
    assert unequal["treatment"] == pytest.approx(4 * unequal["holdout"], abs=1)


def test_promo_readout_covers_the_planted_lift(world):
    fr, _, uf = world
    overall, seg = E.promo_readout(uf, fr["promo_assignments"], fr["promo_costs"], synth.TEST_ID)
    truth = (seg.n_treat * seg.index.map(synth.PROMO_UPLIFT)).sum() / seg.n_treat.sum()
    assert overall["lo"] <= truth <= overall["hi"]
    assert overall["n_hold"] / (overall["n_hold"] + overall["n_treat"]) == pytest.approx(0.2, abs=0.02)
    # only treatment users can receive the bonus
    paid = set(fr["promo_costs"].user_id)
    arms = fr["promo_assignments"].set_index("user_id").arm
    assert (arms.loc[list(paid)] == "treatment").all()


def test_habit_model_finds_the_planted_habit(world):
    _, _, uf = world
    h = E.habit_table(uf).set_index("action")
    assert h.loc["active_3plus_days_w1", "or_lo"] > 2
    assert h.adjusted_odds_ratio.idxmax() == "active_3plus_days_w1"


def test_funnel_only_shrinks(world):
    _, _, uf = world
    f = M.funnel(uf, synth.OBS_END)
    assert (f.users.diff().dropna() <= 0).all()


def test_kaplan_meier_on_a_hand_worked_case():
    # 4 users: churn at day 2, censored at 3, churn at 5, censored at 5
    km = M.kaplan_meier(np.array([2, 3, 5, 5]), np.array([1, 0, 1, 0])).set_index("days")
    assert km.survival[2] == pytest.approx(0.75)
    assert km.survival[3] == pytest.approx(0.75)
    assert km.survival[5] == pytest.approx(0.375)


def test_funded_users_who_never_trade_churn_on_day_zero(world):
    _, con, _ = world
    ct = M.churn_times(con, synth.OBS_END)
    never = ct[ct.first_product == "none"]
    assert len(never) > 0 and (never.event == 1).all() and (never.days == 0).all()


def test_retention_counts_only_users_with_a_full_window(world):
    _, con, _ = world
    early_end = synth.START + pd.Timedelta(days=60)
    rc = M.retention_curves(con, early_end)
    assert rc.empty                                  # nobody has 13 weeks of history 60 days in
