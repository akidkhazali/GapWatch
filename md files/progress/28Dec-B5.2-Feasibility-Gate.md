# B5.2 | Feasibility gate and scope control

Date: 28 Dec 2026
Status: feasibility only; historical outcomes remain closed

## Deliverable for this step
Determine whether the existing B5.2 collection is sufficient to justify scaling discovery, without opening prices or expanding the issuer universe.

## Explicit limits
- Use the saved `B5-pilot/collection01` corpus only.
- No price data, returns, validation outcomes, valuation changes, alerts or investment verdicts.
- No paid calls and no provider/LLM dispatches.
- Do not tune the extractor or start the 250-raise/250-cut target.
- Do not treat the pilot corpus as systematic historical coverage.

## Verified current corpus
- 14 distinct SEC exhibits in `collection01/evidence.csv`.
- 8 candidate rows in `collection01/candidates.csv`.
- 5 cuts, 1 unchanged, and 2 unknown classifications.
- 0 formally admitted events: every candidate remains withheld.
- Reasons still include incomplete chronology, unresolved publication timing, missing prior guidance, and incomplete overlap screening.

## Acceptance test
The collection can advance only to a bounded discovery feasibility review when:
1. the registered scope and budget are explicit;
2. the candidate ledger preserves exclusions and missing evidence;
3. the filing discovery and research-budget helpers pass their offline tests;
4. no claim of historical coverage or usable event count is made.

## Result
The four conditions are satisfied for a feasibility checkpoint, not for event admission or outcome evaluation. The existing ledger is useful evidence of workflow shape but is not sufficient to freeze a historical event set.

## Next authorized step
Perform one bounded, manually reviewable discovery tranche within the registered 2021–2024 primary window, using the existing issuer/candidate set only. Record the prior-release chain, intervening disclosures, public-availability timing and exclusion reason. Stop after the tranche or the 8-hour B5 hands-on cap, whichever comes first. Do not open prices unless a separately written outcome authorization exists.
