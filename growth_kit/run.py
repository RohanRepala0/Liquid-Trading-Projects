"""Run every analysis in the kit and write a report with charts.

    python -m growth_kit.run --synthetic [--validate-runs 20]

With --synthetic it generates SIMULATED users (growth_kit/synth.py); every chart and table says so. Pointed at
Liquid's warehouse, the same functions read the tables in growth_kit/schema.py instead.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from . import experiments as E  # noqa: E402
from . import metrics as M  # noqa: E402
from . import schema, synth  # noqa: E402

OUT = Path(__file__).resolve().parent / "reports" / "synthetic"
INK, INK2, RULE, GRID = "#191919", "#666666", "#d9d9d9", "#eeeeee"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600"]   # validated categorical slots 1-4 (dataviz reference palette)
SIM = "SIMULATED DATA: not Liquid's users"


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(RULE)
    ax.tick_params(colors=INK2, labelsize=8)


def titles(fig, title, sub):
    fig.text(0.02, 0.97, title, fontsize=11, color=INK, ha="left", va="top")
    fig.text(0.02, 0.905, sub, fontsize=7.5, color=INK2, ha="left", va="top", linespacing=1.4)
    fig.text(0.98, 0.02, SIM, fontsize=7, color="#ec4647", ha="right", va="bottom")


def chart_funnel(fun: pd.DataFrame, path: Path):
    fig, ax = plt.subplots(figsize=(7.5, 3.6), dpi=200)
    y = np.arange(len(fun))[::-1]
    ax.barh(y, fun.users, height=0.55, color=SERIES[0])
    for yi, (_, r) in zip(y, fun.iterrows()):
        step = "" if pd.isna(r.share_of_previous) else f"  {r.share_of_previous:.0%} of previous stage"
        ax.text(r.users + fun.users.max() * 0.01, yi, f"{r.users:,.0f}{step}", va="center", fontsize=8, color=INK)
    ax.set_yticks(y, fun.stage, fontsize=8, color=INK)
    ax.set_xlim(0, fun.users.max() * 1.45)
    ax.xaxis.set_visible(False)
    style(ax)
    ax.spines["bottom"].set_visible(False)
    titles(fig, "Where signups drop out", "Users reaching each stage, all signups whose 60-day window has passed")
    fig.tight_layout(rect=(0, 0.04, 1, 0.86))
    fig.savefig(path, facecolor="#ffffff")
    plt.close(fig)


def chart_retention(rc: pd.DataFrame, path: Path):
    fig, ax = plt.subplots(figsize=(7.5, 3.8), dpi=200)
    order = rc[rc.wk_no == rc.wk_no.max()].sort_values("share", ascending=False)["product"].tolist()
    order = [p for p in order if p != "none"]
    names = {"perps": "Perps", "sports": "Sports", "spot": "Spot", "coinvest": "Co-Invest"}
    ends = []
    for i, p in enumerate(order):
        s = rc[rc["product"] == p]
        ax.plot(s.wk_no, s.share, color=SERIES[i], lw=2, marker="o", ms=4, markeredgecolor="#ffffff")
        ends.append((s.iloc[-1].wk_no, s.iloc[-1].share, f"{names.get(p, p)} {s.iloc[-1].share:.0%}"))
    ys = [e[1] for e in ends]                       # labels sorted high to low; push apart to a 0.045 gap
    for j in range(1, len(ys)):
        ys[j] = min(ys[j], ys[j - 1] - 0.045)
    for (x, _, text), y in zip(ends, ys):
        ax.text(x + 0.3, y, text, va="center", fontsize=8, color=INK)
    ax.set_xticks(range(1, int(rc.wk_no.max()) + 1))
    ax.set_xlim(0.5, rc.wk_no.max() + 2.4)
    ax.set_ylim(0, 1)
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_xlabel("Week after first deposit", fontsize=9, color=INK2)
    style(ax)
    titles(fig, "Share of funded users who trade in each week, by first product",
           "Users with 13 weeks of history; first product = the product of their first trade")
    fig.tight_layout(rect=(0, 0.04, 1, 0.86))
    fig.savefig(path, facecolor="#ffffff")
    plt.close(fig)


def chart_lift(seg: pd.DataFrame, overall: dict, path: Path):
    fig, ax = plt.subplots(figsize=(7.5, 3.6), dpi=200)
    rows = seg.sort_values("lift")
    labels = [c.replace("_", " ").capitalize() for c in rows.index] + ["All eligible users"]
    est = np.r_[rows.lift.values, overall["lift"]] * 100
    lo = np.r_[rows.lo.values, overall["lo"]] * 100
    hi = np.r_[rows.hi.values, overall["hi"]] * 100
    truth = [synth.PROMO_UPLIFT[c] * 100 for c in rows.index]
    w = (seg.n_treat * seg.index.map(synth.PROMO_UPLIFT)).sum() / seg.n_treat.sum() * 100
    truth.append(w)
    y = np.arange(len(labels))
    ax.axvline(0, color=INK2, lw=1)
    ax.hlines(y, lo, hi, color=SERIES[0], lw=2)
    ax.plot(est, y, "o", color=SERIES[0], ms=8, markeredgecolor="#ffffff", markeredgewidth=2, label="Estimate, 95% interval")
    ax.plot(truth, y, "D", color="#ffffff", ms=6, markeredgecolor=SERIES[1], markeredgewidth=2, label="Planted true lift")
    for yi, e in zip(y, est):
        ax.text(max(hi[yi], truth[yi]) + 0.4, yi, f"{e:+.1f} pts", va="center", fontsize=8, color=INK)
    ax.set_yticks(y, labels, fontsize=8, color=INK)
    ax.set_xlabel("Change in share funded within 7 days of signup, treatment minus holdout (percentage points)",
                  fontsize=8, color=INK2)
    ax.set_xlim(min(lo.min(), -1) - 1, max(hi.max(), max(truth)) + 5)
    ax.legend(frameon=False, fontsize=7.5, loc="upper right", labelcolor=INK)
    style(ax)
    titles(fig, "E1 deposit match: extra users funded, by acquisition channel",
           f"Eligible: identity check passed, no deposit 48h after signup. 80% offered \\$10 on a \\$50+ deposit, 20% held out"
           f"\n{overall['n_treat']:,} treatment, {overall['n_hold']:,} holdout")
    fig.tight_layout(rect=(0, 0.04, 1, 0.84))
    fig.savefig(path, facecolor="#ffffff")
    plt.close(fig)


def validate(runs: int) -> pd.DataFrame:
    """Re-run the simulation `runs` times and check the E1 readout against the planted truth."""
    rows = []
    for seed in range(1000, 1000 + runs):
        fr = synth.generate(seed=seed)
        con = duckdb.connect()
        schema.load(con, fr)
        uf = M.user_facts(con, synth.OBS_END)
        ov, seg = E.promo_readout(uf, fr["promo_assignments"], fr["promo_costs"], synth.TEST_ID)
        truth = (seg.n_treat * seg.index.map(synth.PROMO_UPLIFT)).sum() / seg.n_treat.sum()
        rows.append({"seed": seed, "estimate": ov["lift"], "lo": ov["lo"], "hi": ov["hi"], "truth": truth,
                     "covered": ov["lo"] <= truth <= ov["hi"], "significant": ov["lo"] > 0})
        con.close()
    return pd.DataFrame(rows)


def md(df: pd.DataFrame, index: bool = False) -> str:
    """A markdown table without the optional tabulate dependency."""
    if index:
        df = df.reset_index()
    cells = [[str(c) for c in df.columns]] + [["" if pd.isna(v) else str(v) for v in r] for r in df.itertuples(index=False)]
    out = ["| " + " | ".join(cells[0]) + " |", "| " + " | ".join("---" for _ in cells[0]) + " |"]
    return "\n".join(out + ["| " + " | ".join(r) + " |" for r in cells[1:]])


def pct(x):
    return f"{x:.1%}"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true", required=True,
                    help="simulate users (the only mode until Liquid's tables are connected)")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--validate-runs", type=int, default=0)
    args = ap.parse_args(argv)
    OUT.mkdir(parents=True, exist_ok=True)

    fr = synth.generate(seed=args.seed)
    con = duckdb.connect()
    schema.load(con, fr)
    uf = M.user_facts(con, synth.OBS_END)
    fun = M.funnel(uf, synth.OBS_END)
    coh = M.cohort_table(uf)
    rc = M.retention_curves(con, synth.OBS_END)
    ct = M.churn_times(con, synth.OBS_END)
    habits = E.habit_table(uf)
    overall, seg = E.promo_readout(uf, fr["promo_assignments"], fr["promo_costs"], synth.TEST_ID)
    elig = uf.merge(fr["promo_assignments"][["user_id", "arm"]], on="user_id")
    base7 = elig[elig.arm == "holdout"].funded7.mean()

    chart_funnel(fun, OUT / "funnel.png")
    chart_retention(rc, OUT / "retention_by_first_product.png")
    chart_lift(seg, overall, OUT / "e1_lift_by_channel.png")

    km = []
    for p, g in ct.groupby("first_product"):
        k = M.kaplan_meier(g.days.to_numpy(), g.event.to_numpy())
        at = lambda d: float(k[k.days <= d].survival.iloc[-1]) if (k.days <= d).any() else 1.0  # noqa: E731
        km.append({"first product": "never traded" if p == "none" else p, "funded users": len(g), "not churned at day 30": pct(at(30)),
                   "not churned at day 90": pct(at(90)), "churned and withdrew": pct(g.withdrew.mean())})

    sizes = pd.DataFrame([{"baseline": pct(p0), "smallest lift worth finding": f"+{m * 100:.0f} pts",
                           **E.n_per_arm(p0, m, treat_share=0.8)} for p0 in (round(base7, 2), 0.25) for m in (0.02, 0.03)])

    lines = [f"# Growth kit: synthetic run (seed {args.seed})", "",
             f"**{SIM}.** Generated by `growth_kit/synth.py` with planted effects, to show what each analysis "
             "produces and to check that the methods recover the truth. No number here describes Liquid.", "",
             "Rerun:", "", "```bash", f"python -m growth_kit.run --synthetic --seed {args.seed}"
             + (f" --validate-runs {args.validate_runs}" if args.validate_runs else ""), "```", "",
             "## Funnel", "", "![funnel](funnel.png)", "", md(fun.assign(
                 share_of_signups=fun.share_of_signups.map(pct),
                 share_of_previous=fun.share_of_previous.map(lambda v: "" if pd.isna(v) else pct(v))), index=False), "",
             "## Cohorts by signup week", "", md(coh.assign(cohort=coh.cohort.dt.date).round(3), index=False), "",
             "## Retention by first product", "", "![retention](retention_by_first_product.png)", "",
             md(pd.DataFrame(km), index=False), "",
             "## First-week habits and 30-day retention", "",
             "Odds ratios are adjusted for acquisition channel and for each other. Only `active_3plus_days_w1` has a "
             "planted effect; the others are correlated with it or with the first product. Treat every row as an idea "
             "to test, not a cause.", "", md(habits.round(3), index=False), "",
             "## E1 deposit match: readout", "", "![lift](e1_lift_by_channel.png)", "",
             f"- Funded within 7 days: treatment {pct(overall['treatment'])}, holdout {pct(overall['holdout'])}; "
             f"lift {overall['lift'] * 100:+.1f} pts (95% interval {overall['lo'] * 100:+.1f} to {overall['hi'] * 100:+.1f}).",
             f"- Spend ${overall['spend_usd']:,.0f}; extra funded users {overall['extra_funded']:,.0f}; "
             f"cost per extra funded user ${overall['cost_per_extra_funded']:,.0f}.",
             f"- Guardrail, 90-day fees less bonus per eligible user: {overall['net90']['lift']:+.2f} USD "
             f"(95% interval {overall['net90']['lo']:+.2f} to {overall['net90']['hi']:+.2f}).", "",
             md(seg[["treatment", "holdout", "lift", "lo", "hi", "n_treat", "n_hold", "spend_usd", "extra_per_1k_usd"]]
             .round(3), index=True), "",
             "## Test sizes (80% offered, 20% held out; 5% two-sided test, 80% power)", "", md(sizes, index=False)]
    if args.validate_runs:
        v = validate(args.validate_runs)
        v.to_csv(OUT / "e1_validation.csv", index=False)
        lines += ["", f"## Method check: {len(v)} fresh simulations", "",
                  f"- Mean estimated lift {v.estimate.mean() * 100:+.2f} pts against a mean planted lift "
                  f"{v.truth.mean() * 100:+.2f} pts; run-to-run spread (SD) {v.estimate.std() * 100:.2f} pts.",
                  f"- The 95% interval covered the planted lift in {v.covered.sum()} of {len(v)} runs; "
                  f"it excluded zero in {v.significant.sum()} of {len(v)}."]
    (OUT / "report.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
