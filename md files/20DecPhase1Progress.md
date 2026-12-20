# GapWatch — Phase 1 progress

20 December 2026 · Session closeout

## December Model A pilot

Fit fixed-alpha ridge (α = 1) on 1,385 development stock-days through December 11. Froze the fit before scoring December 14–18 on the saved Liquid 100 roster. All three rules used the same 489/500 complete rows for gross and net scoring (97, 94, 100, 98, 100 by day). The separate quote coverage audit passed at 490/500 against its 450/500 threshold; quote coverage is not model scoring coverage.

| Rule | Directional hit rate | Gross return | Estimated net return |
| --- | --- | --- | --- |
| Model A | 50.9% (249/489) | +8.4 bp | −43.0 bp |
| Continuation | 47.6% (232/487) | −4.5 bp | −55.7 bp |
| Fade | 52.4% (255/487) | +4.5 bp | −46.7 bp |

Returns are equal-weight averages of the five session means, relative to SPY, per dollar of stock notional. Net includes estimated bid–ask spreads and 2 bp slippage per fill; hit rates exclude abstentions. Model A led on returns, fade on hit rate, and all three were negative after estimated costs. The original protocol reserved this week for coverage; this separate retrospective pilot was not tuned on the week and is not formal performance, live-delivery, or profitability evidence.

## Data checks and remaining blockers

- Completed the Alpaca ticker-boundary probes. October 6 SKYD had no qualifying quote in the final two minutes; record it as missing if on the applicable frozen roster, without using a stale quote or changing the rule. Completed pulls and unresolved or incomplete pulls are treated separately.
- Checked CCL, XOM, AMCR, DD, HON, and OKE identifier transitions and corrected the reversed GOOG/GOOGL identifiers in a successor crosswalk. October VOO holdings corroborated all 503 expected equity tickers at month-end. Dated primary records explained the 20 disputed sessions in the public roster comparison, but do not certify all 208 daily rosters. No suitable no-subscription source was verified.
- Reconstructed one of 43 historical weekly rankings provisionally (October 12). The remaining 42 rankings, full January–October price backfill, and protected September–October holdout were not run or opened.
- Real-time Alpaca SIP entitlement was denied. IEX was not substituted; nothing is scheduled and no prospective signals were recorded.

## Next session

1. Prepare the separate December 21–24 delayed-SIP replay using the frozen 100-stock cohort. Run only after each 10:00 a.m. ET endpoint and provider availability. Keep the two-minute rule, compare continuation and fade on identical rows, and label interim results partial. Replay cannot verify before-open delivery.
2. If pursuing a stronger Model A result without waiting on historical membership, predefine a separate fixed-cohort test on fresh sessions, with training and settings frozen before evaluation. Do not tune to the five-day pilot.
3. Resume the formal track only after obtaining a reliable dated constituent reference for January 5–October 30, 2026 and dated ticker history back to December 4, 2025. Reconcile the roster and mappings before scaling the rankings. Keep the full backfill and protected holdout behind their separate checks. No purchase or provider support ticket is needed now.

## Supporting records

- `%LOCALAPPDATA%/GapWatch/december-model-a-pilot-20261220T154148Z/report.json` and `frozen-fit.json` in the same folder.
- `%LOCALAPPDATA%/GapWatch/liquid100-2026-12-14-final-audit.json` and `ranking-pilot-20261220T143037Z/summary.json`.
- `20DecBackfillAdmissionDecision.md`, `20DecMembershipDiscrepancyAdjudication.md`, `20DecPublicRosterSourceReview.md`, `20DecMembershipExportRequirements.md`, and `20DecProspectivePaperPilot.md`.
