# Phase 1 — Baseline and Model A evaluation protocol

Locked December 14, 2026 ET, before inspecting outcomes on the periods below. This protocol is not a result.

## Coverage gate

Use the saved December 14 Liquid 100 roster as-is for all five December 14–18 sessions. Require at least 450 of 500 stock-days with eligible stock and SPY snapshots. Do not count unfinished sessions or incomplete pulls as missing quotes. Run the final audit after 10:30 ET on December 18, subject to provider availability. If the gate fails, report missingness by ticker and cutoff before changing the universe or starting the backfill. This week is excluded from model development and testing.

## Chronological split

| Use | NYSE sessions, inclusive (2026) | Count |
|---|---|---:|
| Ridge fit | Jan 5–Jun 30 | 122 |
| Hyperparameter selection | Jul 1–Aug 31 | 43 |
| Final comparison | Sep 1–Oct 30 | 43 |

The periods exclude the November development sample and earlier quote-coverage audits. The final comparison is entirely before 23/5 and cannot establish performance afterward. Use the session-effective weekly top 100 by trailing 20-session median premarket dollar volume, with the existing tie-break and no-trade policy. Do not swap in current membership. Verify historical membership and ticker mappings before treating results as final.

## Signals and scoring

Keep the strictly pre-09:30 SIP midpoint, 10:00 midpoint, two-minute freshness, and SPY-relative return. Gap = pre-open midpoint divided by the split-normalized previous regular-session close minus one. Continuation takes the sign of the gap; fade takes its opposite. Use gap and log(1 + premarket share volume) as the first ridge inputs. Fit the scaler on training rows only. Select ridge alpha from 0.01, 0.1, 1, 10, 100 by lowest validation MSE (ties favor the larger alpha); refit scaler and ridge on training plus validation, then open the test outcomes once. Ridge takes the sign of its predicted relative return. Compare on identical complete stock-days, keeping zero signals as zero-return abstentions, and report missing rows separately. Report equal-weight session means and their average, plus a confidence interval resampling blocks of five consecutive sessions where possible; do not treat stock-days as independent.

## Cost assumptions

Report gross signed relative midpoint returns and net estimates. For each nonzero signal, assume equal-dollar stock and opposite SPY legs. Per leg, estimate round-trip spread cost as half the relative bid–ask spread at entry plus half at exit, each divided by its own midpoint. Add 2 bp of slippage per fill (8 bp across both legs) as the primary estimate; report 0 and 5 bp per fill as sensitivity cases. Express cost and net returns per dollar of stock notional, not per dollar of combined gross exposure. Capture bid/ask alongside the exact eligible midpoint observations; existing midpoint-only caches cannot supply spreads. If bid/ask is unavailable, mark net unscored and report its denominator; also report gross on that same net-scored subset. These assumptions omit impact, borrow, and fees and do not prove executable fills.
