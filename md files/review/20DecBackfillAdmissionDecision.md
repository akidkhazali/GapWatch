# Phase 1 backfill admission decision — 20 December 2026

Status: Missing-quote handling decided; historical backfill and protected holdout not approved or opened. Do not use this note as membership or ticker sign-off.

## Decision

For provider boundary validation, require independently supported point-in-time security identity, the correct alias for each queried session, and evidence of a completed provider pull. A completed pull with no eligible quote can be recorded as missing without blocking admission on that quote alone. An incomplete pull, ambiguous identity, or unexplained routing discrepancy remains a blocker. Apply this distinction uniformly, not just to SKYD.

Keep the strict pre-09:30 ET cutoff and two-minute freshness rule. No stale quote, bar, or alternate-feed substitution. For an in-roster stock-day, retain the expected row in coverage with an explicit missing reason, and exclude it from scoring for Model A and all baselines. Do not add a security to a roster to account for a diagnostic probe. This records a provider-check criterion before outcome access; it does not change the evaluation protocol or authorize collection.

## October 6 SKYD disposition

Completed Alpaca SIP pull (`asof=-`); no eligible SKYD pre-open quote in [09:28, 09:30) ET. The broader premarket pull returned 161 valid SKYD quotes, with the last at 09:25:46.164224497 ET. Neither SKYD nor PSKY returned a quote in the required window; SPY returned 2,799 valid quotes. Record this as provider-observed missingness, not proof that no NBBO update existed anywhere. The 20-session ranking probe returned bars under the expected PSKY/SKYD aliases on all 20 sessions; that supports routing but is not full roster or ranking certification.

## Remaining gates

- Finish the point-in-time roster and ticker review, including CCL and XOM security identifier continuity despite unchanged tickers. Obtain reviewed membership and ticker evidence before historical collection; the ETF reconciliation is a cross-check, not official index certification.
- Keep formal holdout access subject to its separate admission requirements. No model tuning, historical backfill, or protected outcome access was performed to make this decision. No purchase or support ticket is required for this disposition.

## Evidence

- `%LOCALAPPDATA%/GapWatch/alpaca-skyd-quote-diagnostic-20261220T134943Z.json` and `alpaca-boundary-probe-20261220T134741Z.json`: quote observations and pull completion.
- `%LOCALAPPDATA%/GapWatch/alpaca-ranking-boundary-20261220T135846Z.json`: bounded ranking reconstruction.
- `18DecAlpacaBoundaryChecklist.md`: original bounded probe and stop criteria; retained as the historical record.
- `18DecRosterFollowUp.md`, § Late summer and fall: open identifier checks.
- `../Phase 1 Baseline Evaluation Protocol.md`, § model comparison: identical complete stock-days and separate missing-row reporting.
- `../Phase 1 Backfill Preparation.md`, historical orchestrator: mandatory reviewed evidence before collection.
