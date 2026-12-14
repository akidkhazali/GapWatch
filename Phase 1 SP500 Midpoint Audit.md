# Phase 1 — S&P 500 midpoint audit

**Verdict: neither cohort cleared the 90% gate.** Do not rebuild the full archive yet. Verify persistent ticker gaps, then predefine a smaller liquidity-based universe and validate it on untouched dates.

Live Alpaca historical SIP quotes, 10 NYSE sessions, 503 session-effective members per session using the existing archive membership source (late-2026 membership is provisional). Use the latest positive, non-crossed bid/ask with positive sizes within two minutes of the cutoff. The 09:30 snapshot is strictly pre-open; 10:00 is the outcome snapshot. SPY is the market benchmark. 09:00 is context only. Missing quotes are not imputed. Midpoints are not executable fills.

| Cohort (2026) | Stock pairs | SPY complete | Joined pairs | Gate |
|---|---:|---:|---:|---|
| Before 23/5, Nov 16–20 | 2,256 / 2,515 | 5 / 5 | 89.7% | Fail |
| After 23/5, Dec 7–11 | 2,174 / 2,515 | 5 / 5 | 86.4% | Fail |

| Cohort | Missing at 09:00 | Missing strictly before 09:30 | Missing at 10:00 |
|---|---:|---:|---:|
| Before | 1,501 | 258 | 6 |
| After | 1,478 | 340 | 11 |

The pre-open stock quote dominates missingness; SPY did not invalidate any session. PSKY was missing at both required cutoffs on all 10 dates; verify ticker history and feed coverage rather than silently dropping it. Even removing all ten PSKY rows would not make either cohort pass. The 09:00-to-10:00 SPY-joined comparison was 1,014/2,515 before and 1,036/2,515 after. This is a coverage audit, not evidence of predictive value or that 23/5 caused the difference. Post-change dates are limited to one week and may overlap the prior spot check.

Reproduce from the repository in Command Prompt using `"%LOCALAPPDATA%\GapWatch\export-venv\Scripts\python.exe" -B -m audit_midpoints`. Selected quote observations are cached locally by session and universe. `%LOCALAPPDATA%\GapWatch\sp500-midpoint-audit.json` contains per-session counts and names missing at the two required cutoffs.
