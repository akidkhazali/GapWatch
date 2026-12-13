# Phase 1 price proxy coverage — gate not met

Live Alpaca historical SIP data, 20 stocks × 30 trading sessions, February 5–March 19, 2025. The universe is the fixed list in `coverage_pilot.py`. This sample is entirely pre-23/5. No predictive models were tested.

At 09:00 and 10:00 New York time, compare the last completed minute-bar close against the latest non-crossed, positive bid/ask with positive sizes. Both use a two-minute maximum age and exclude observations after the cutoff. Neither price proxy is an executable fill.

| Proxy | Complete stock-days / 600 | XLK complete days / 30 | Joined with XLK / 600 | SPY complete days / 30 | Joined with SPY / 600 |
|---|---:|---:|---:|---:|---:|
| Minute-bar close | 389 | 10 | 141 (23.5%) | 30 | 389 (64.8%) |
| Bid–ask midpoint | 498 | 29 | 483 (80.5%) | 30 | 498 (83.0%) |

None reached the provisional 90% threshold (540 joined stock-days). Midpoints improved coverage, but SPY already had full benchmark coverage, so replacing XLK alone cannot close the remaining gap. Do not start the year-long backfill or freeze a target on these results. Next, break down missing observations by ticker and cutoff; if a liquidity rule is warranted, define it using only information available by 09:00 and validate it on untouched dates. Keep sector-relative (XLK) and market-relative (SPY) targets distinct.

Reproduction: run `py -3 -B -m coverage_pilot <trading dates> --output <local JSON path>` in small batches. Selected observations and timestamps (not the full quote stream) were saved under `%LOCALAPPDATA%\GapWatch\coverage-batch-{0,5,10,15,20,25}.json`. Nine automated tests passed.
