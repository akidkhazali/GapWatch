# GapWatch | What changed in the business, and how did the market respond?

**Project workflow · 25 December 2026 · Proposed design, not implemented functionality**

A shareholder sees a sharp decline after an earnings release. They open GapWatch to decide whether to revisit the reasons they own the company. They should not have to read several filings, maintain a spreadsheet or be awake at the US open to get an answer.

**The first screen answers three questions:** What changed? Does the price move look unusual relative to the change in estimated business value? What evidence should I look for next?

> **Example brief — fictional company, after the first close**  
> Management lowered its full-year sales outlook. The shares fell more than our scenarios explain. That conclusion depends on margins recovering next year. If the cost increase persists, the apparent gap may disappear. Check the next margin update.  
> **Review the margin assumption** · Compare guidance · Inspect scenarios · See market timeline

This is a review prompt, not a prediction that the share price will rebound. When the evidence is weak, explain the disclosure and say why no comparison is available.

## 1. What changes from the original plan

| Keep | Change |
|---|---|
| Watchlist, source-linked explanations and a dated scoreboard | Prioritise material changes to holdings instead of filling a top-five movers list. No alert quota. |
| The Scout's collection, deduplication and extraction steps | Create one versioned event record shared by two independent analyses. |
| The existing pre-open to 10:00 ET experiment | Keep it as a separate prediction benchmark. It misses any repricing before its starting quote. |
| A morning brief | Let investors return at any time. Show what was known then and what has changed since, without repeated alerts for routine price moves. |

**Solution 2 — information absorption:** Across comparable events, how much repricing happens overnight, during the first session and over subsequent sessions? Is there evidence of continued movement or reversal after the first close?

**Solution 4 — market–fundamental divergence:** For this event, does the observed market response fall outside the range implied by a documented change to expected cash flows?

These questions are independent. The first can run without a valuation. The second can produce a reviewed case without a large historical sample. Neither establishes that the market is wrong.

## 2. First release: one complete event

Start with a US non-financial company that revises full-year revenue guidance outside regular hours. Require the earlier guidance, the new release and a traceable pre-event financial model. Select the pilot by document availability, not by the size of the subsequent return. Label it a demonstration, not a representative sample.

```text
Watchlist → SEC filing and issuer release → verified guidance change
                                              │
                     ┌────────────────────────┴──────────────────────┐
                     │                                               │
           Market observations                            Business assumptions
         Prior close → first close                    Prior model → revised scenarios
                     │                                               │
                     └─────────────── compare only after freeze ─────┘
                                              │
                               Brief + evidence + review reason
                                              │
                          Later observations → dated scoreboard
```

**First task:** Find two comparable releases for one issuer. Place the exact passages side by side before building a dashboard. If they cannot be reconciled, make that the first abstention test.

## 3. Operating workflow

### Step 1 — Register the disclosure

1. Resolve the holding to a dated security identifier, issuer CIK and ticker. Collect the 8-K, relevant exhibit and issuer release. Save document IDs, links, publication times, retrieval times and source copies where permitted.
2. Group duplicate releases into one event. Use the earliest verified public disclosure, not automatically the SEC acceptance time. If the first-public time is uncertain, retain the explanation but exclude the case from timing claims.
3. Store times in UTC and display exchange time and the user's local time. Use the exchange calendar for holidays and shortened sessions. Initially admit releases strictly after the prior regular close and before the next open. Route intraday and boundary cases to review.
4. Distinguish **checked, no update** from **coverage incomplete**. Do not silently reuse yesterday's brief when a feed fails.

**Output:** `event_id`, security ID, source versions, public time, first observed time, report-ready time and coverage state. A historical replay cannot prove live delivery speed.

### Step 2 — Establish what actually changed

Compare the same fiscal period, metric, currency, units and accounting basis. Preserve both ends of each range, the exact passages and their locations. Record whether guidance was raised, cut, unchanged, withdrawn or not comparable. Show range widening separately from a midpoint change.

A revision is relative to management's previous guidance. Call it a market surprise only with separately timestamped expectations. Flag concurrent earnings, buybacks, acquisitions and other material disclosures. A mixed release can support a brief without supporting attribution to guidance alone.

Use deterministic parsing where reliable. An optional language model may propose structured fields with citations; it never supplies missing figures, calculates returns or sets valuation assumptions. The reviewer signs off before a case enters the valuation dataset.

**Output:** A before/after table, evidence links, comparison status and reasons for any exclusion.

### Step 3A — Measure information absorption

Let **D1** be the first regular trading session following the release. **C0** is the previous regular close. Show the entire path rather than treating the opening half-hour as the overnight response.

| Observation | What it reveals | Availability |
|---|---|---|
| C0 → last eligible pre-open midpoint | Repricing visible before regular trading | Only with fresh, valid stock and benchmark quotes |
| Pre-open → 10:00 ET | Additional movement around the open | Separate from the full overnight change |
| C0 → D1 close | Initial response used for the divergence comparison | After first close and data checks |
| D1 close → D5 close | Primary follow-through window | After session five |
| D1 close → D20 close | Longer follow-through, secondary analysis | After session twenty |

For the new study, use SPY as the initial broad-market comparison. At identical endpoints compute stock return minus benchmark return, in percentage points. Use consistent corporate-action and dividend treatment. For a multi-session endpoint, calculate each asset's compounded return first, then subtract. Show raw returns alongside the difference. Missing pre-open quotes do not invalidate a valid close-to-close observation; report the separate denominators.

**Proposed primary test:** Compare mean D1-close-to-D5-close benchmark-adjusted returns for raises versus cuts. A positive difference is consistent with continuation in the direction of guidance, not proof of delayed absorption. Plot each group's path, sample counts and uncertainty. Never calculate a percentage absorbed by dividing by a near-zero final return.

Before reading study outcomes, freeze the eligible universe, period, classification, minimum sample, handling of repeated issuers, overlapping windows and confounding announcements. Keep the first event in an overlapping issuer window by a predeclared rule; tag subsequent news without silently dropping inconvenient outcomes. Account for common dates and issuer dependence in uncertainty estimates. Mark sector benchmarks, size splits and other horizons as sensitivity checks. If evidence is sparse, publish descriptive cases only.

**Output:** An event timeline and a separate cohort report. Historical comparisons shown in a replay may use only cases whose outcomes were already available at that replay time.

### Step 3B — Estimate the business impact independently

Start from a dated model built before the news. If reconstructed later, restrict inputs to information available then, hide subsequent prices from the modeller and label the result **retrospective**. No defensible prior model means no divergence flag.

1. Translate the guidance change into revenue projections. Distinguish management statements from analyst assumptions about margins, working capital, capital spending and recovery time.
2. Project after-tax operating profit, add non-cash charges and subtract capital spending and incremental working capital. Discount free cash flow to enterprise value. Reconcile debt, cash, other claims and diluted shares to equity value per share.
3. Build paired temporary, base and persistent-impact scenarios. In each pair, use the same valuation date, share basis and discount assumptions before and after the update. Hold unrelated inputs fixed. Show discount-rate changes separately. Reject invalid terminal assumptions or nonpositive starting equity values.
4. Calculate each scenario's revision as `100 × (revised value / prior value − 1)`. Use the minimum and maximum paired revisions as the scenario range. This is not a statistical confidence interval.
5. Save inputs, reviewer, model version and freeze time **before joining observed returns**. Check the first case independently in Excel and Python. If the review happens after the close, timestamp it honestly; do not backdate a morning signal.

**Output:** A valuation bridge showing the largest driver, the range of revisions and the assumption most likely to change the conclusion.

### Step 4 — Run the market–fundamental divergence monitor

Compare **changes**, not the share price level with a target price. Use the D1 benchmark-adjusted response `M` and the paired valuation revision range `[L, U]`, all expressed on the same percentage scale. This comparison is approximate: an expected announcement can change management guidance without changing what investors already expected.

| Condition | Reader-facing interpretation |
|---|---|
| `M < L` | The market response was below the model range. Check omitted risks or a more persistent deterioration. |
| `L ≤ M ≤ U` | The response falls within the scenarios. This does not establish fair pricing. |
| `M > U` | The market response was above the model range. Check prior expectations or offsetting developments. |
| Evidence fails review | Show the facts and the reason the comparison was withheld. |

The signed gap to the nearest boundary is `M − L` below the range, `M − U` above it and zero inside. Report it in percentage points. Show opposite-direction changes explicitly. Avoid automatically calling a below-range move an overreaction: the interpretation depends on the direction of the news.

**Worked example — hypothetical, not a GapWatch result:** Shares fall 12% while SPY falls 2%. The adjusted move is −10 percentage points. Paired valuations fall between 3% and 7%. The move is 3 percentage points below the lower boundary. If a credible persistent-margin scenario extends the range to −11%, the observation is now inside it. Show that sensitivity; do not rewrite the original scenario after seeing the price.

**Alert policy:** During the pilot, show reviewed comparisons only; do not push automatic divergence alerts. Before enabling alerts, define a minimum gap, maximum acceptable scenario width and a sensitivity rule on development cases. Freeze them before prospective testing. Withhold the flag on stale prices, unresolved concurrent news, unsupported assumptions or unstable classifications. A large difference alone is not evidence of mispricing.

### Step 5 — Publish in stages, not all at once

| When | What the holder sees |
|---|---|
| Before the open | Verified guidance change, original sources, relevant assumption and any available overnight observation. First-close comparison marked pending. |
| After D1 close and valuation review | Market response, paired scenario range, comparison, strongest alternative explanation and next item to monitor. |
| D5 and D20 | Add dated follow-through observations to the same card. Do not replace the original judgment. |
| Correction or new disclosure | Show the new evidence, superseded version and timestamp. Reassess only affected assumptions. |

Users add holdings once. They need not approve the model, track every checkpoint or maintain a spreadsheet. The analyst owns model review. Send another notification only for a material new disclosure or correction, not because a scheduled observation became available.

## 4. Scoreboard and validation

Keep the original roadmap's accountability principle, but do not collapse different questions into one accuracy score.

| Question | Evidence to publish |
|---|---|
| Did extraction work? | Manually checked source pairs, missed events, incorrect values and unsupported layouts. |
| How did prices evolve? | Eligible versus observed cases at each horizon, group differences, uncertainty and confounding events. |
| Was the valuation comparison robust? | Reviewed versus withheld cases, sensitivity to assumptions, reasons for changed classifications and subsequent financial results versus projections. A later price reversal does not prove fair value. |
| Did the brief help? | Ask holders to identify the changed assumption and find its source using their normal routine versus GapWatch. Compare time, mistakes and unnecessary alerts. |
| Did news improve prediction? | Separate Phase 1 comparison of combined versus price-only models on matched observations. Never use extraction accuracy as a substitute. |

Store each report as an append-only snapshot linked to source versions, eligibility decisions, quote timestamps, scenario inputs, comparison status and later outcomes. Enforce `available_at ≤ report_as_of` on every displayed field. Label replay, development and prospective records separately.

## 5. Build order and acceptance checks

- [ ] **1 — Evidence card.** Replay one verified guidance change and one unsupported layout. The latter must show unknown rather than unchanged. Start with the saved extracts noted in the December progress log; verify the complete original documents before publishing.
- [ ] **2 — Market timeline.** Test an after-close release, holiday, stale midpoint, stock split and missing benchmark. A pre-open replay must not expose the close or later outcomes.
- [ ] **3 — Valuation bridge.** Reconcile a paired model in Excel and Python. Confirm that unchanged inputs give no revision and invalid scenarios cannot generate a comparison.
- [ ] **4 — Comparison card.** Test below, inside, above, exact boundaries, opposite directions, missing data and mixed disclosures. Demonstrate a case where withholding the flag is the correct result.
- [ ] **5 — Historical study.** Register the protocol on separately authorised data before looking at outcomes. Publish selection counts, limitations and null results. A single demonstration is not a cohort study.
- [ ] **6 — Prospective pilot.** Freeze the rules, timestamp actual report delivery and collect investor feedback. Enable alerts only after reviewing reliability and user burden.

**First milestone:** A holder can open a saved event, see the two guidance passages, follow the valuation change, inspect the price timeline and explain why the comparison was issued or withheld. Demonstrate the same event before and after the first close without future information leaking into the earlier view.

## 6. Relationship to existing work

- [Original agent roadmap](GapWatch%20Agent%20Roadmap%20and%20Research%20Plan.md): retain the watchlist, collection loop, source traceability, numerical calculations outside the language model and scoreboard.
- [21 December Phase 1 notes](21DecPhase1Progress.md): keep the planned Model A versus C development comparison, security-identity checks and formal evaluation gates intact. The new study does not authorise access to reserved periods, historical backfill or a holdout opening.
- [Khazanah and Quant Developer roadmap](GapWatch%20-%20Khazanah%20and%20Quant%20Developer%20Roadmap.md): use the reviewed case for the investment memo and the reproducible event replay for the technical demo. Defer multi-market expansion, brokerage execution and additional agents until the core comparison works.
