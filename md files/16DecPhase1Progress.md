# GapWatch — Phase 1 progress

16 December 2026 session · Closed 17 December 2026, Malaysia time

## Summary

Built and tested Model A and the backfill preparation workflow. Updated the partial weekly coverage audit. The final historical experiment has not run: the coverage gate remains pending, the full January–October backfill has not started, and the real September–October final holdout remains untouched.

## Model A: implemented, not formally evaluated

- Implemented ridge regression with two inputs: the split-normalized pre-open gap and log(1 + premarket share volume). No filings, news or additional indicators.
- Target: stock midpoint return from strictly before 09:30 ET to 10:00 ET, minus SPY’s return over the same interval. The research simulation takes the sign of the predicted relative return.
- Added scaling, chronological penalty selection and refitting; matched comparisons with continuation and fade; spread/slippage costs; equal-weighted session reporting; paired session-block uncertainty.
- Kept the locked penalty grid: 0.01, 0.1, 1, 10, 100, selected by validation MSE with ties favoring the larger penalty. Zero signals remain abstentions.
- Exercised the pipeline on real cached development data: 394 fitting rows from November 23–27 and 991 evaluation rows from November 30–December 11. The development penalty was fixed at 1, not tuned.
- This establishes that the pipeline works. It does not establish superiority over the rules, profitability, or the value of news features.

## Partial December 14–18 coverage audit

Audit snapshot: December 16, 2026 at 09:05:48 ET. Only December 14–15 were feed-ready at that snapshot. December 16–18 were excluded from the denominator, not classified as missing. This is the latest audit performed in this session, not a claim that later sessions are still unavailable at closeout.

- December 14: 97/100 usable stock-days. Missing pre-open quotes: ANET, HD, KEYS.
- December 15: 95/100 usable stock-days. Missing pre-open quotes: AMGN, BRK.B, CEG, CRM, VST.
- Combined: 192/200 (96.0%). No missing 10:00 stock quotes; SPY was eligible at both cutoffs on both days. No incomplete pulls.
- Preserved the frozen roster and verified its ranking window against the preceding 20 NYSE sessions, November 13–December 11.
- Revalidated timestamp precision, strict pre-open cutoff, two-minute freshness, positive noncrossed bid/ask and midpoint consistency.
- Weekly verdict remains pending. The unchanged gate is 450/500 across all five sessions. Coverage is not prediction accuracy or proof of executable fills.

## Backfill preparation: implemented and exercised

- Built a bounded, resumable collector with atomic daily checkpoints, integrity-verified restart skipping, damaged-file detection and writer locking.
- Distinguished incomplete source failures from genuinely missing eligible observations.
- Added dataset checks for session rosters, prior-session metadata, split factors, premarket volume, quote eligibility and source evidence.
- Implemented the historical provider adapter with pagination receipts, ticker-alias mapping and raw/split-adjusted bar checks. Historical collection requires the completed coverage gate and review evidence; evidence digests are frozen across restarts.
- Separated development-fit and protected-final payloads. Formal Model A admission requires source receipts, with protected final reads after the frozen-model marker.
- Tested the full historical workflow using synthetic fixtures, including a 208-session manifest and formal-final orchestration. This was not a real historical collection or performance experiment.
- Independently reran the offline development workflow: 14 completed sessions verified and skipped on restart; zero collection attempts; 1,385 eligible rows, split into 394 fitting and 991 evaluation rows.

## Verification and limitations

- Final independently executed suite: 36 tests passed. git diff --check passed.
- Development handoff ran successfully using existing cached data; no additional network requests were needed for backfill preparation. The separate partial audit did collect December 15 quotes.
- Older development caches lack complete provider-page receipts. Their completion is an attestation, not independently certified historical provenance. The new formal workflow requires receipts.
- Historical membership and ticker-mapping evidence still requires review before real collection. Consistent supplied evidence is not independent proof of historical accuracy.
- No real January–October backfill, formal training/tuning, or final-holdout evaluation was performed. December 14–18 data was not used for model development.
- No commit or push was made.

## Next session

1. Update the partial audit for newly completed, feed-ready sessions using the same frozen roster and rules. Do not count unfinished sessions or failed pulls as missing quotes.
2. Complete the weekly verdict after the final session is available. The planned final audit is December 18 at 11:40 p.m. Malaysia time, subject to feed availability.
3. If the gate fails, investigate missingness by ticker and cutoff before changing rules or starting the backfill.
4. If it passes, review historical membership/ticker evidence and run the prepared backfill in resumable batches; validate its completeness and provenance.
5. Run the locked experiment only when prerequisites are satisfied: train January 5–June 30, select the penalty July 1–August 31, refit training plus validation, then open September 1–October 30 once. Keep beating the rules separate from positive net returns. News features come afterward.

## Files and evidence

Project files:
- gap_model_a.py; tests/test_model_a.py; Phase 1 Model A.md.
- gap_backfill.py; tests/test_backfill.py; tests/test_preparation_full.py; Phase 1 Backfill Preparation.md.
- Phase 1 Baseline Evaluation Protocol.md remains the locked experiment reference.

Private artifacts under C:/Users/akid2/AppData/Local/GapWatch:
- liquid100-2026-12-14-partial-audit-20261216T090548-ET.json.
- model-a-development-parent-verification.json.
- backfill-final-smoke-c0340fac6ada42a2a72256b45bff6667/model-a-handoff-85fefb7fe3764933aeb78742126b82f9.json.

Project interpreter: C:/Users/akid2/AppData/Local/GapWatch/export-venv/Scripts/python.exe.
