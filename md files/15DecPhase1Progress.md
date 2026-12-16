# GapWatch — Phase 1 progress

15 December 2026 · Session closeout

We completed a historical coverage check and tested two price-only rules. Neither rule was profitable after estimated costs on the latest development sample. Model A was planned, not built or trained; the final holdout remains untouched.

## Data coverage

- Nov 23–27 pilot reproduction: 394/400 usable stock-days (98.5%) across four exchange sessions.
- Nov 30–Dec 4 historical check: 498/500 (99.6%). BRK.B and OXY lacked eligible pre-open quotes on Dec 1. SPY was usable at both cutoffs on all five days. The weekly Liquid 100 was ranked using only the preceding 20 sessions.
- Formal Dec 14–18 gate: Dec 14 logged 97/100; ANET, HD, and KEYS lacked qualifying pre-open quotes. The full verdict is pending. Keep the roster frozen and the gate at 450/500. Final audit scheduled for Dec 18 at 11:40 p.m. Malaysia time, subject to feed availability.

Usability requires eligible stock and SPY SIP midpoints strictly before 9:30 a.m. ET and at the 10:00 cutoff, with valid bid/ask and a two-minute freshness window. Historical timestamps do not establish live receipt or report delivery times.

## Two-rule development test

Nov 30–Dec 11: 991 of 1,000 stock-days scored for both rules, including four flat-gap abstentions. Each session was weighted equally. All returns are in basis points per dollar of stock notional.

| Rule | Gross | Net: quoted spreads only | Net: spreads + 2 bp per fill |
| --- | ---: | ---: | ---: |
| Continuation | +7.61 | −38.63 | −46.59 |
| Fade | −7.61 | −53.83 | −61.80 |

Continuation was net positive on 2/10 sessions; fade on 0/10. The earlier four-session sample favored fade before costs; this sample favored continuation. Neither rule cleared estimated costs in the latest sample. Midpoints and modeled costs do not establish executable returns.

## Next session: Model A

1. Build and smoke-test the ridge pipeline on development data. Inputs: split-normalized pre-open gap and log(1 + premarket share volume). Target: stock midpoint return to 10:00 a.m. ET minus SPY’s return over the same interval. No filing or news features.
2. After the formal coverage gate passes and the full backfill is ready, fit on Jan 5–Jun 30 and select the ridge penalty on Jul 1–Aug 31 by validation MSE. Fit the scaler on training data during tuning, then refit scaler and ridge on training plus validation.
3. Open Sep 1–Oct 30 once for the final comparison. Compare ridge, continuation, and fade on identical eligible rows; report gross and net returns, equal-weighted session means, and uncertainty using blocks of trading sessions. Keep outperforming the rules separate from being positive after costs.

## References

- Project protocol: Phase 1 Baseline Evaluation Protocol.md
- Local result files under %LOCALAPPDATA%/GapWatch: liquid100-2026-11-30.json; liquid100-2026-12-14-partial-audit.json; gap-two-rules-development-2026-11-30-to-12-11.json
