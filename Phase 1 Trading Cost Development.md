# Phase 1 — Trading-cost development check

Four November 2026 Liquid 100 development sessions only (Nov 23, 24, 25, 27). No December coverage or final model holdout data pulled. Reproduce with `"%LOCALAPPDATA%\GapWatch\export-venv\Scripts\python.exe" -B -m gap_costs` after running `gap_baseline`. Row results and exact selected bid/ask quotes are in `%LOCALAPPDATA%\GapWatch\gap-cost-development.json`; spread-bearing snapshots use a separate cache.

| Rule | Gross | Net: spread only | Net: spread + 2 bp/fill | Net: spread + 5 bp/fill |
|---|---:|---:|---:|---:|
| Continuation | −41.22 | −90.03 | −98.01 | −109.98 |
| Fade | +41.22 | −7.60 | −15.57 | −27.54 |

Figures are pooled stock-day means in basis points per dollar of stock notional. Gross and net use the same 394/400 rows, including one zero-cost flat-gap abstention (the earlier run excluded it). Costs include half the relative spread at entry and exit for both the stock and SPY, plus slippage at each of four fills. No impact, borrow, or fees; quotes are not guaranteed fills. Four development sessions cannot establish an edge. All 14 unit tests passed.

No backfill or Model A training started. December coverage gate remains 450/500 after all five sessions are available.
