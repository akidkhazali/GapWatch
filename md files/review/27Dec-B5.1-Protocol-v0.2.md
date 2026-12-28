# B5.1 | Guidance revisions and subsequent returns | v0.2

Pre-registration draft, 27 Dec 2026. Not registered or authorised for execution. B4 human review remains open. No new data or outcomes examined for this draft. Governing scope: Build Phases B5 and Master Roadmap. Five-year window approved; other choices remain proposed.

## Question and primary comparison
Among comparable full-year sales outlook revisions, do raises outperform cuts from the first post-release session close (D1) to the fifth (D5)? Compare the equal-event mean stock-minus-SPY return for raises minus the corresponding mean for cuts, in percentage points. A positive difference does not imply either group individually beat SPY, a causal effect, delayed absorption or investable profit.

## Bounded first study
Use US domestic common stocks on NYSE or Nasdaq with historical SEC retail SIC 5200–5999 at disclosure. Screen all Item 2.02 Form 8-K earnings releases first public in 2021–2025 inclusive, Eastern time, including later-filed releases identified via filings through January 2026. Use dated listings, not today's survivors. Exclude WMT and any previously inspected issuer-event outcomes; log these before screening. Scope is this filing channel only. No expansion if sparse.

Proposed split by first public disclosure: 2021–2024 primary study; reserve 2025 for separate validation pending prior-exposure audit. Exclude primary events whose D20 crosses into 2025 before overlap filtering. Allow validation endpoints in 2026 only with separate authorisation. Freeze methods before primary outcomes and save primary results before accessing validation outcomes. Apply sample floors separately; never pool to rescue sparse validation. Aim for 250+ raises and 250+ cuts in the primary study, not a guarantee of power or a sampling cap.

First feasibility check after registration: use 2021–2024 filings only, no prices. Estimate eligible counts, extraction errors and manual review time before scaling. Leave 2025 closed.

Proposed cap: $0 incremental spend, no paid calls, 8 hours total hands-on work across B5. Stop if blocked or capped. Report incomplete screening as feasibility only; do not estimate the primary contrast from a convenient subset.

## Selection before prices
- Save issuer CIK, dated security ID, accession, original release and prior guidance URLs, immutable versions, exact passages, release, first availability and retrieval timestamps with zones. Verify earliest public disclosure outside regular hours using historical exchange sessions including early closes. Exclude uncertain timing, in-session releases and ambiguous security mapping. Merge duplicate releases and filings; never backdate an amendment.
- Compare the latest prior public guidance for the same fiscal year with the new one. Require consolidated reported USD revenue/net sales, identical scope and basis. Prefer matched absolute amounts, then matched reported growth percentages. No currency-neutral or organic substitutions. Normalize units. Use finite two-sided ranges or point estimates as equal endpoints. Higher midpoint = raise, lower = cut, equal = unchanged at published precision. Flag width changes. Initial guidance, withdrawals, missing endpoints, conflicting metrics or failed extraction are unclassifiable, never unchanged. Verify classifications against original pairs before freeze.
- D1 is the first regular session opening after release. D5 and D20 count exchange sessions including D1. Chronologically retain the earliest classified event per issuer in overlapping D1–D20 windows; tag subsequent events through that retained D20 without restarting the window. Break ties by accession. Tag simultaneous earnings, profit outlook revisions, M&A, restructuring and later material announcements; retain rather than filter by subsequent news. Later tags are descriptive only.
- Save all candidates, exclusions, counts, labels and source hashes. Freeze manifest before price access. Missing evidence or incomplete historical listing coverage must be reported, not silently patched.

## Measurement and reporting
After separate written outcome approval only, use matched official regular closes, including early closes. Compound daily total returns separately for stock and SPY with consistent splits and dividends, then subtract in percentage points. Require verified series and corporate actions; no carry-forward. Record missing or delisted securities and affected horizons. Secondary only: D1–D20 versus SPY and D1–D5 versus IWM. Unchanged events descriptive only. No trading simulation.

Report screening waterfall, missing reasons and usable/eligible counts by class and horizon. Require complete screening, at least 30 usable events, 20 issuers and 20 distinct D1 dates per directional group and 90% endpoint coverage per group for each contrast. These are feasibility floors, not proof of power. If unmet, report cases and counts only for that contrast. No replacement tests.

For eligible contrasts regress adjusted return on an intercept and raise indicator among raises and cuts. Report both means, difference and two-sided 95% interval using two-way issuer and D1-date clustered covariance (subtract intersection component; t reference with smaller cluster count minus one degrees of freedom). If variance is invalid, withhold inference. Nearby overlapping windows can still correlate. Report null and negative results equally. An interval spanning zero is inconclusive, not proof of no effect.

## Stop and approval rules
After B4 review, confirm scope, budget, permitted sources and any prior exposure. Record approved version, timestamp and digest before collecting events. Freeze labels separately before asking permission to open outcomes. Preserve amendments as new versions; post-outcome changes are exploratory. No live alerts, valuation changes or investment verdicts. Next only after approval: B5.2 event collection.