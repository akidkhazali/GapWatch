# GapWatch | Master guidelines

Version 1.0 · 25 December 2026 · Proposed build standard

## The decision we support

A holder opens GapWatch after a company changes its outlook. Within one brief they should be able to say what changed, which assumption matters most, how the stock moved relative to the market and what evidence would change their view.

The product ends with a question to investigate. A gap is neither a trade instruction nor proof that the market is wrong. Management’s prior guidance may differ from investor expectations.

## What ships first

One saved US event, viewed before the open and after the first close. Show the original passages, a price timeline, a reviewed valuation bridge and the reason for comparing or withholding. Include a failed extraction alongside the successful replay. This is a demonstration, not live coverage.

## How to make build decisions

- Protect the evidence first. Cut another issuer, chart or model before cutting source links, time checks or failure tests.

- Keep price observations separate from business assumptions until review. Code computes every number; generated prose may explain only verified fields.

- Require a proposed feature to name the holder’s question, the phase it serves and a test that could fail. Otherwise defer it. No brokerage, autonomous trading or extra agents in this release.

## Which document governs what

This file sets scope. GapWatch - 01 Build Phases.md sets the work order. Edit Markdown first and regenerate the Word edition together with each revision. Log the reason, affected tests and effective version; never rewrite old reports to match new rules.

Methods: GapWatch - Information Absorption and Divergence Workflow.md, §§2–6. Career deliverables and timing: GapWatch - Khazanah and Quant Developer Roadmap.md, Delivery calendar and Seven improvements.



# The event record

## One event, several dated views

Use a stable issuer and security identifier, fiscal period, metric and disclosure ID. Link the filing and issuer release to one event rather than counting the same news twice. Store exact passages, URLs, source versions, release time, first availability and retrieval time with time zones.

For every displayed input require available_at ≤ report_as_of. Save the input versions, code version, reviewer, eligibility and reason with each snapshot. Mark replay, development and prospective records separately. Corrections append a superseding version with a reason and time.

## What the holder sees

- Before open: old and new guidance, changed assumption, source links and any valid overnight move. Mark the close pending.

- After first close: show raw and adjusted returns. Until model review finishes, leave comparison pending. Then show the range, signed gap, strongest alternative explanation and next observation to check.

- After sessions five and twenty: append follow-through without replacing the original view. Notify only for a material disclosure or correction, not a routine checkpoint.

## When evidence is incomplete

Unknown means the disclosure could not be read or reconciled. Unchanged requires positive evidence. Pending means a required observation or review is not due yet. Withheld means the review failed; name the missing or unreliable input and preserve valid facts.

## Example decision note · hypothetical

Stock −12%, SPY −2%: adjusted move −10 percentage points. The model revisions span −7% to −3%, so the move is 3 points below the range. Could margin pressure last longer than assumed? Check the next margin disclosure. A −11% downside case would put the move inside. Show that sensitivity separately, retain the original range and suppress an unstable alert.
