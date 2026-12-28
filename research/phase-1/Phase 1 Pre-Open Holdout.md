# Phase 1 — 9:30 pre-open coverage holdout

Live Alpaca SIP quotes; fixed 20-stock universe from `coverage_pilot.py`; XLK sector benchmark. Compare 09:00 and strictly pre-09:30 midpoints against 10:00 ET, with the same two-minute freshness limit and positive, non-crossed quotes with positive sizes. No auction prints or missing-price imputation.

| Cohort | Sessions | XLK complete days | 09:00–10:00 joined pairs | Pre-09:30–10:00 joined pairs |
|---|---:|---:|---:|---:|
| Before 23/5: Nov 30–Dec 4, 2026 | 5 | 5 | 94/100 | 100/100 |
| After 23/5: Dec 7–11, 2026 | 5 | 5 | 90/100 | 99/100 |

The 90% coverage gate passed in both cohorts. Use the latest eligible quote strictly before 09:30 for the primary snapshot, 09:00 for context, and the stock midpoint return minus XLK midpoint return at 10:00 for the target. Retain missing rows but leave their targets blank. These midpoints are not executable fills. Five sessions per cohort cannot establish a regime effect or predictive value.

The local prototype dataset under `%LOCALAPPDATA%\GapWatch` has 200 keyed rows in `backtest-inputs.csv` and `backtest-outcomes.csv`, with 199 labeled outcomes. The inputs currently include prices only. `holdout-0930-pre.json` and `holdout-0930-post.json` preserve selected quote observations. Add point-in-time previous regular-session closes, split handling and pre-open volume to a longer backfill before scoring the gap continuation/fade baselines or fitting Model A. Keep the eventual model holdout separate from dates used to make research decisions.
