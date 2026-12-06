# Growth kit: activation and retention for Liquid

Analyses and test readouts for turning registered, unfunded users into funded ones and for keeping funded users
trading. It goes with the plan doc "Liquid Growth: Activation and Retention Test Plan".

**Until Liquid's tables are connected, the kit runs only on SIMULATED users.** Every chart and table it writes says so.

```bash
python -m growth_kit.run --synthetic --validate-runs 20
```

Output: `growth_kit/reports/synthetic/` (report.md, three charts, e1_validation.csv).

| File | What it holds |
| --- | --- |
| `schema.py` | The data contract: six tables (users, deposits, trade_days, withdrawals, promo_assignments, promo_costs) |
| `metrics.py` | The plan's metric definitions as DuckDB SQL: user facts, funnel, cohorts, retention curves, churn times, Kaplan-Meier |
| `experiments.py` | Sample size, lift with 95% intervals, promotion readout by segment, logistic model for first-week habits |
| `synth.py` | The simulator, with planted effects the tests check the methods recover |
| `run.py` | Runs everything and writes the report and charts |

Standard library, numpy, pandas, DuckDB and matplotlib only. To run on real data, load Liquid's tables in the
shape of `schema.py` into a DuckDB connection and call the same functions; user ids should be hashed, with no
names or emails.
