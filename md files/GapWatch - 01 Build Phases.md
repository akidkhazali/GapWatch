# Build phases | The first replay

B1 → B2 and B3 in parallel → B4. These are product phases, not a renumbering of the existing Phase 1 prediction experiment. All gates start unverified.

## B1 · Verify the guidance change

Choose a US non-financial issuer with an out-of-hours full-year revenue revision, comparable releases and a traceable prior model. Select on document availability, not subsequent return. Start with the reported Walmart or GM extracts; verify full originals before use.

- [ ] Save both passages side by side. Match period, currency, units, metric basis and range endpoints. Document the direction or explain why the figures cannot be compared.

- [ ] Replay the reported Flowserve miss as a regression test. An unsupported layout must yield unknown, never unchanged. Save the evidence card and test output.

## B2 · Measure the market path

Use exchange sessions. C0 is the previous regular close; D1 is the first regular session following release. Measure C0 to fresh pre-open midpoint, pre-open to 10:00 ET, C0 to D1 close, then D1 close to D5 and D20 closes.

- [ ] At matching endpoints compound each asset separately, then subtract SPY return from stock return in percentage points. Show both raw returns. Align dividend and split treatment.

- [ ] Test after-close timing, holiday, split, stale quote and absent SPY. A missing midpoint removes only affected windows. A morning replay must reveal no future close.

## B3 · Freeze the business model

Keep observed returns hidden. Label reconstructed priors retrospective and use only then-available inputs. Translate revenue through margins, tax, non-cash charges, capex and working capital to free cash flow. Discount to enterprise value; reconcile cash, debt, claims and diluted shares.

- [ ] Pair temporary, base and persistent scenarios at fixed date, share basis and discount rate. Compute 100 × (new per-share value / old − 1) per pair. Save minimum L and maximum U, not a confidence interval.

- [ ] Reconcile Excel and Python to a documented tolerance. Require zero revision for identical inputs. Reject invalid terminal assumptions and nonpositive prior equity. Freeze inputs, version, reviewer and time before joining prices.



# Build phases | Release and validation

## B4 · Publish the reviewed replay

Join B2 and B3 by event ID after freeze. For C0-to-D1 adjusted response M, report M − L below L, M − U above U, otherwise zero, in percentage points. Compare changes, not a share price against a target.

- [ ] Test below, inside, above, both exact boundaries and opposite directions. Withhold on missing prior, invalid price, unsupported assumptions or unresolved mixed news. Show the reason.

- [ ] Release the first demo when another reader can switch between morning and close, locate the passages, explain the main driver and reproduce the decision. Include a withheld case and a clean rerun command in the README.

## B5 · Test the pattern across events

Independently of B4 sign-off, register a protocol on separately authorised data before inspecting outcomes. Freeze universe, period, minimum sample, classifications, exclusions, confounders and overlap rule. Keep the first overlapping issuer event and tag later news.

- [ ] Compare mean D1-to-D5 adjusted returns for raises minus cuts. Report uncertainty accounting for repeated issuers and shared dates. Treat D20 and alternate benchmarks as secondary. Publish selection counts, coverage by horizon and null results. If sparse, report cases only.

## B6 · Run a prospective pilot

After protocol review, freeze eligibility, minimum gap, maximum range width and sensitivity rules. Record actual delivery times. Start with analyst-reviewed cards only; keep automated alerts off.

- [ ] Compare time and mistakes finding the changed assumption and source with versus without GapWatch. Track missed events, extraction errors, withheld reasons, unstable cases, later financial outcomes and unwanted notifications separately.

- [ ] Document a go, revise or stop decision against predeclared reliability and burden limits. If limits are absent or missed, keep alerts off. A later price reversal does not validate fair value.

## Phase closeout · copy per gate

Phase / owner / date / evidence path / test result / unresolved risk / decision / next action. Leave unchecked until a reviewer can repeat the result.



# Portfolio and research commitments

## Protect the existing experiment

The roadmap reports 33 filing-positive observations in 991 development stock-days. The news-only ridge model’s mean squared error was 0.42% worse than the training-mean baseline. This is a reported development result, not evidence about adding news to prices.

Keep the existing Phase 1 Model A versus C comparison separate. Compare price-only with combined inputs on matched eligible observations only after identity and evaluation checks pass. Record blockers. No product phase authorises backfill, reserved periods or opening the holdout.

## Before 31 December 2026 · application first

Prioritise KGTP submission and save confirmation. Do not wait for B4. Reconcile the README with verified progress, show one source-linked example and a real chart, and distinguish saved extracts from live collection. Describe the parser miss and the next test.

## January–February 2027 · personal targets

- Investment work: finish the reconciled workbook and write a memo on the US replay. For the Malaysian investment committee paper and slides, select a separate local company and use local disclosures, currency and risks. Reuse the analytical method, not US benchmarks or data. No second ingestion system is required.

- Quant work: publish a technical paper separating prediction from event response. Include data lineage, baselines, uncertainty, failed tests and limitations. Report blocked studies as protocols, not findings.

- Engineering: package fixtures, pinned dependencies, tests and a repeatable command. Record dataset size, machine, runtime and memory before claiming a speed improvement. Defer optimisation until profiling identifies a bottleneck.

## Five-minute walkthrough after B4

Minute 1: holder question and source pair. Minute 2: switch from morning to close. Minute 3: defend the valuation driver. Minute 4: explain the gap and demonstrate withholding. Minute 5: rerun a test and state what remains unproven. Link the recording from the README.

For Khazanah, lead with the assumption that could overturn the thesis. For quant roles, lead with the test that prevents future data from appearing in the morning view.
