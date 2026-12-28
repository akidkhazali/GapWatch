# Phase 1 — historical coverage pilot

Source: Alpaca historical SIP minute bars. Price proxy: close of latest completed minute ending no more than two minutes before each cutoff (09:00 and 10:00 America/New_York). No price imputation. These are trade bars, not executable quotes.

- Jan 29–31, 2025: AAPL, MSFT, NVDA and XLK yielded 10/12 complete pairs. XLK lacked 09:00 coverage on Jan 29 and Jan 31.
- Jan 29–31 and Feb 3–4, 2025: AAPL, MSFT, NVDA, AVGO, AMD, CRM, ORCL, ADBE, CSCO, IBM, INTC, QCOM, AMAT, MU, TXN, NOW, INTU, PLTR, PANW and ANET yielded 74/100 complete stock-day pairs. XLK was complete on 1/5 days (18 scoreable stock-days); SPY and QQQ each on 5/5 (74 each). The broadened sample is still tech-heavy and not representative.

## One historical report — Jan 30, 2025

Known by 09:00 ET: Microsoft filed an [8-K](https://www.sec.gov/Archives/edgar/data/789019/000095017025010484/msft-20250129.htm) at 16:08:56 ET the previous day. The 09:00 MSFT bar closed at $422.63 and XLK at $231.96.

Outcome, added separately: At 10:00 ET MSFT was $421.72 (−0.215%), and XLK was $232.17 (+0.091%). MSFT underperformed XLK by 0.306 percentage points before costs. This is a historical reconstruction, not a live call or evidence of causation or predictive value.

## Next gate

Keep the original cutoff and staleness rule. On a fresh set of dates, measure stock and benchmark coverage and test historical quote midpoints as a separately labeled alternative. If using SPY, define the target as market-relative rather than sector-relative; do not switch benchmarks row by row. Freeze price proxy, benchmark, missing-data policy and acceptance thresholds before evaluating any predictive models.
