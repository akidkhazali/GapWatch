GapWatch | Phase 1 Progress

14 December 2026 • Evening session

We narrowed the research universe, verified split handling, and found that quoted spreads erased the apparent advantage of gap reversal in the four-session development sample. Model A has not been trained.

# What we achieved

* Audited historical SIP quote midpoints for the full S&P 500 across ten sessions. Coverage was 89.7% before 23/5 and 86.4% after, below the 90% gate in both periods. SPY was available throughout; missing fresh stock quotes just before 9:30 a.m. ET were the main bottleneck.
* Defined the Liquid 100: rank then-effective S&P 500 members by median premarket dollar volume over the prior 20 trading sessions. The November holdout passed at 394/400 (98.5%). The December 14–18 roster was frozen before the open; its coverage verdict is pending.
* Built gap continuation and fade baselines using the previous close and the strictly pre-open midpoint. The outcome is the stock’s move to 10:00 a.m. ET relative to SPY. Verified on NVIDIA’s real 10-for-1 split: the apparent −90.04% gap became −0.44% after normalization.
* Saved the exact bids and asks and tested estimated costs on both stock and SPY legs. All 14 automated tests passed.

|  |  |  |  |
| --- | --- | --- | --- |
| Rule | Gross | After spreads | After spreads + slippage |
| Continuation | −41.22 bp | −90.03 bp | −98.01 bp |
| Fade | +41.22 bp | −7.60 bp | −15.57 bp |

Same 394/400 stock-days, including one flat-gap abstention. Slippage is 2 bp per fill across four fills. These are estimates, not executable returns or evidence of a durable edge.

# Next session

1. Finish the Dec 14–18 coverage audit using the frozen roster. The full verdict is due after 10:30 a.m. ET on Friday, Dec 18 (11:30 p.m. Malaysia time), subject to feed availability. Pass threshold: 450/500 usable stock-days.
2. If it passes, begin the Liquid 100 historical backfill. Evaluate continuation and fade after costs, then fit and tune ridge regression (Model A) on the earlier windows. Compare all three on the same untouched Sep 1–Oct 30 holdout (43 sessions), following the saved evaluation protocol.
3. If it misses, break down missing quotes by ticker and cutoff before changing the roster or freshness rules. Do not start the full backfill. Testing whether SEC filings add value comes after the price-only comparison.

Project references: Phase 1 Liquid 100 Holdout.md; Phase 1 Split Verification.md; Phase 1 Trading Cost Development.md; Phase 1 Baseline Evaluation Protocol.md.
