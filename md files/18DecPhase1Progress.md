# GapWatch — Phase 1 progress

18 December 2026 · Session closeout

## What changed

- Checked all 14 recorded January–August 18 roster transitions against index and issuer evidence, including the temporary FedEx Freight and Honeywell Aerospace overlaps. Found no additional September–October additions or removals in the S&P notices reviewed; this is not a completeness certification.
- Reconciled the 503 starting tickers to 503 distinct ISINs in the December 31 SPY holdings filing. This is an ETF cross-check, not official index sign-off. Carnival (CCL) and ExxonMobil (XOM) still need provider checks for changes in security identifiers despite unchanged tickers.
- Fixed the archive exporter to carry PSKY through October 5 and use SKYD from October 6, with WBD removed separately. Prepared the EQR/VMRK and PSKY/SKYD Alpaca checklist. The synthetic routing tests and full offline suite passed: 39 tests.

## Where we stopped

- No new coverage audit ran today. The latest saved count remains 192/200 through December 15. Four feed-ready sessions would give a denominator of 400; the official gate remains 450/500 across all five December 14–18 sessions, using the frozen roster.
- No live Alpaca validation or January–October backfill ran. The protected September–October holdout remains unopened; there are no formal Model A results.

## Next session

Check Friday feed readiness at or after 11:30 p.m. MYT, subject to feed availability. Run the full frozen-roster audit when ready. If it passes, run the small Alpaca check for prior closes, premarket quotes, and 20-session ranking inputs across both ticker changes. If it fails, investigate missingness by ticker and cutoff without changing the threshold. Keep the backfill and holdout closed until their prerequisites are met.

Supporting files: 18DecRosterReview.md, 18DecRosterFollowUp.md, 18DecBaselineCrosswalkReconciled.csv, and 18DecAlpacaBoundaryChecklist.md.
