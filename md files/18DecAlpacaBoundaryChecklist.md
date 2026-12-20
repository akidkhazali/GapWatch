# Alpaca boundary validation — planned, not approval evidence

Run only after the frozen Dec 14–18 coverage audit passes (450/500). This is a bounded provider check, not a backfill or permission to open holdout outcomes.

| Case | Prior-session regular close | First session premarket quotes | Stable key |
|---|---|---|---|
| Vivmark | Aug 17 EQR | Aug 18 VMRK | VMRK (not AVB) |
| Skydance | Oct 5 PSKY | Oct 6 SKYD | SKYD (not WBD) |

Use New York session dates and the collector's SIP and explicit symbol settings. Capture returned symbol, timestamps, page completion and exclusion reasons. Verify the close belongs to the intended prior session and check the protocol's split normalization independently. Verify strictly pre-09:30 quotes against the two-minute freshness and valid bid/ask rules, with SPY as a control. Do not fetch October outcome quotes for this probe.

For each boundary, choose a weekly ranking date whose trailing 20 completed trading sessions span the symbol change. Enumerate sessions with the exchange calendar. Pull only premarket ranking inputs, using the valid alias for each queried session. Recompute daily premarket dollar volume under the locked ranking methodology, retain one stable security identity, and compare the session totals and median with the ranking inputs. Record failed pulls separately from completed pulls with no observations. A two-security probe does not certify the entire weekly roster.

Accept only when alias continuity, intended session, and underlying observations are supported. Stop on ambiguous mappings, partial responses or unexplained differences. Keep the full backfill and protected outcomes closed pending the remaining admission checks.
