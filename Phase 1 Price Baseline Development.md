# Phase 1 — Price-only baseline development run

Liquid 100, November 23–27, 2026 (four trading sessions). December 14–18 was not used. Run `gap_baseline.py` using the existing export virtual environment. It writes row-level results to `%LOCALAPPDATA%\GapWatch\gap-baseline-development.json`.

The signal is the sign of the move from the previous session’s split-normalized daily close to the strictly pre-open midpoint. The outcome is the midpoint return to 10:00 ET minus SPY’s midpoint return over the same window. Continuation follows the gap; fade takes the opposite direction. Premarket volume is collected as an input for later experiments, not used in these two rules.

| Session | Scored | Continuation (bp) | Fade (bp) |
|---|---:|---:|---:|
| Nov 23 | 100/100 | -98.92 | +98.92 |
| Nov 24 | 98/100 | +59.53 | -59.53 |
| Nov 25 | 99/100 | -56.05 | +56.05 |
| Nov 27 | 96/100 | -69.09 | +69.09 |
| All | 393/400 | -41.32 | +41.32 |

Six rows lacked complete quotes and one had a flat gap. All 400 rows had positive reported premarket volume. No split transitions were observed in this live sample; a synthetic 2-for-1 split is covered by a unit test. Verify the normalization against a real known split before scaling. These are gross signed SPY-relative midpoint returns, not realized strategy P&L; four development sessions do not establish an edge. No model was fitted. Twelve automated tests passed.
