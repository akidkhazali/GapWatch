# GapWatch | Phase 1 session notes

December 13, 2026 · Research and development log

Decision: use bid–ask midpoints for the next Phase 1 coverage validation. The existing two-year Excel archive still uses minute-bar closes. No prediction models have been trained.

# What we built

Built a Python CLI and a local web app that find timestamped SEC 8-K filings and link back to the source. Verified the workflow with a real Apple filing and reconstructed a Microsoft filing-to-price example. Added a Windows launcher and a price coverage panel that distinguishes a missing stock price from a missing benchmark. Configured authenticated Alpaca historical SIP access; credentials stay outside the repo and OneDrive.

Exported and reopened the S&P 500 Excel archive: 252,010 stock-days across 501 trading sessions, December 12, 2024 through December 11, 2026. Inputs and outcomes are separate. Membership is based on community historical snapshots with provisional late-2026 updates. The archive does not yet include full-universe midpoints, filings, previous closes, or pre-open volume.

# Challenges and how we addressed them

|  |  |
| --- | --- |
| **Challenge** | **Response** |
| GitHub rejected the initial push | The local repo used SHA-1 and the GitHub repo used SHA-256. Matching the formats fixed the push without discarding local history. |
| Windows opened the Store instead of Python | Switched the launcher to the Windows py command and verified that the local app loaded. |
| SEC ticker directory blocked automated access | Added a fallback mapping for AAPL, MSFT and NVDA while continuing to fetch their actual filings from EDGAR. Other tickers depend on directory access. |
| Premarket prices and the XLK benchmark were often missing | Kept the two-minute freshness rule, compared trade bars with quote midpoints, and tested a strictly pre-9:30 snapshot while retaining 9:00 for context. |
| A long historical quote pull timed out | Pulled small batches and saved completed data locally so progress was not lost. The archive also caches completed sessions individually. |

# What the coverage tests showed

|  |  |
| --- | --- |
| **Scope** | **Finding** |
| 20 stocks, 30 sessions at 9:00–10:00 ET | With SPY, midpoints covered 498/600 (83.0%); minute bars covered 389/600 (64.8%). All 102 missing stock midpoint pairs failed at 9:00. |
| 20 stocks, strictly pre-9:30 to 10:00 ET, XLK | Fresh-date holdout: 100/100 before 23/5 and 99/100 after it. Five sessions per cohort; this does not establish a regime effect. |
| Two-year S&P 500 minute-bar archive, SPY | 106,707/252,010 (42.3%) usable. SPY was complete on all 501 sessions; the main gap was stock prices before 9:30. |
| Paired Alpaca spot check, 101 stocks per date, SPY | Mar 19, 2025: 34/101 bars vs. 99/101 midpoints. Dec 9, 2026: 41/101 bars vs. 87/101 midpoints. Direct bar pulls matched the archive; Excel was not the cause. |

The paired spot check reached 186/202 (92.1%) with midpoints, but the post-23/5 date reached only 86.1%. These are coverage figures, not prediction accuracy. A midpoint is halfway between the bid and ask, not a guaranteed execution price.

# Next steps for Phase 1

1. Run a broader midpoint coverage test on fresh S&P 500 sessions before and after 23/5. Use SPY for the market-relative index experiment, keep quotes strictly before 9:30 ET and the 10:00 ET endpoint, retain the two-minute freshness limit, and report usable stock-days against the 90% gate by cohort. If coverage falls short, validate a smaller, liquid universe on untouched dates rather than loosening the rule.
2. Once coverage passes, freeze the universe, price proxy, benchmark and missing-data rules. Build a reproducible backfill with split-aware previous regular-session closes, pre-open volume and filings available by the cutoff. Keep later outcomes separate.
3. Score gap-continuation and gap-reversal baselines, then train a price-and-volume model. Compare it with a filing-aware model on the same chronological holdouts, before and after estimated costs. If filings do not add measurable value, keep GapWatch as an explainer.

# Where to pick up

Project folder: Phase 1 Coverage Pilot.md, Phase 1 Price Proxy Coverage.md, and Phase 1 Pre-Open Holdout.md document the earlier runs. The Excel archive and pilot data are under %LOCALAPPDATA%\GapWatch. The roadmap is GapWatch Agent Roadmap and Research Plan.md.
