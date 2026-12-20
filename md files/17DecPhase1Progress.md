# GapWatch — Phase 1 progress

17 December 2026 · Session closeout

Model A is implemented and smoke-tested, but the locked historical experiment has not run. This session advanced the point-in-time membership review and added date-specific ticker routing to the backfill collector.

## What changed

- Inspected the local membership CSV: 2,720 snapshots, ordered dates, no duplicate dates, and a final snapshot on August 18. These checks establish structural consistency, not historical accuracy.
- Confirmed the listed September 21 and October 1/6 changes against S&P's published effective dates. The full historical membership series is not yet certified.
- Verified the EQR-to-VMRK transition using Vivmark's Form 8-K and a MIAX corporate-action notice: the merger closed and legal name changed August 17; the NYSE common-share symbol changed August 18. AVB is a separate security, not an EQR alias.
- Updated the collector to accept ticker overrides by New York session date and restrict prior daily bar requests to the previous session's calendar date. The offline regression confirms EQR is requested for August 17 and VMRK for August 18 while keeping one roster identity. The full test suite passed: 37 tests.

## Still pending

- No live Alpaca validation was performed. Provider handling of the prior close, premarket data, and the trailing 20-session ranking across the rename remains unverified. The ranking validator checks supplied totals; it does not independently collect or certify them.
- The latest saved weekly coverage snapshot remains 192/200 through December 15. This is not a weekly pass: the frozen-roster gate requires 450/500 across all five December 14–18 sessions.
- The real January–October backfill has not started. The protected September–October holdout has not been opened. There are no formal performance or profitability results.

## Next session

1. Finish the frozen-roster coverage audit once all five sessions are feed-ready. If it fails, investigate missingness by ticker and cutoff without relaxing the gate.
2. Continue verifying the starting constituent list, earlier changes, and ticker mappings. After the coverage gate passes, use a small Alpaca batch across the EQR/VMRK boundary to validate provider behavior and the ranking inputs before signing off on the evidence.
3. Run and validate the real backfill in resumable batches. Then run locked Model A: fit January–June, select the penalty July–August, freeze the refitted model, and open the September–October holdout once. Compare against continuation and fade on matching rows, before and after estimated costs.

References: md files/17DecMembershipReview.md (source links and detailed findings); Phase 1 Baseline Evaluation Protocol.md; gap_backfill.py; tests/test_ticker_boundary.py.
