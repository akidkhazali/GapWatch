# Model A historical membership review — in progress

Reviewed the saved December 14–16 progress notes and the current backfill admission code. No historical prices, protected outcomes, or formal-final data were opened. No coverage rules, frozen rosters, or existing source files were changed.

## Local source inspection

Source: C:/Users/akid2/AppData/Local/GapWatch/membership.csv
SHA256: 36326709d46d6cd25834de5df457b16f5f96fad3a06b9beac28f7b88aa0b0d54

The CSV has 2,720 rows, ordered dates, and no duplicate dates. Its last snapshot is August 18, 2026. The export code identifies it as community data from fja05680/sp500, not independently certified history. Structural consistency does not certify historical correctness.

Observed 2026 snapshot transitions (unverified against primary sources):

- Jan 14: MRSH replaces MMC.
- Feb 9: CIEN replaces DAY.
- Mar 23: COHR, LITE, SATS, VRT replace LW, MOH, MTCH, PAYC.
- Apr 9: CASY replaces HOLX.
- May 7: VEEV replaces CTRA.
- May 21: BNY replaces BK.
- Jun 1: FDXF added; Jun 2: EPAM removed.
- Jun 22: FLEX, MRVL replace CPB, POOL.
- Jun 24: ECHO replaces SATS.
- Jun 29: HONA added; Jun 30: CAG removed.
- Aug 5: FERG replaces EA.
- Aug 18: RDDT, VMRK replace AVB, EQR.

Counts temporarily reach 504 at the two apparent spin-offs; otherwise the inspected snapshots have 503 securities. Neither count is by itself proof of an error or correctness.

## Unresolved admission blockers

1. Independently verify the baseline constituent list and each effective transition, including whether dates mean before-open or after-close.
2. September–October membership currently comes from provisional hard-coded changes in export_archive.py, attributed to financhle.com. These are not reviewed evidence. Verify completeness as well as individual changes.
3. Verify issuer identity and provider symbol validity by effective date, particularly MMC/MRSH, BK/BNY, class-share punctuation, spin-offs, and symbol reuse. Global hyphen-to-dot normalization is not proof of correct historical mapping.
4. Produce sourced membership and ticker review evidence, then construct complete weekly ranking evidence from prior-session premarket dollar-volume inputs. The presence of the collector and validator does not create this evidence.
5. The full December 14–18 coverage gate remains pending. Do not run the real historical backfill until it passes and the above evidence is ready.

## Primary-source follow-up

Independently retrieved the following S&P releases after the initial inspection:

- September 4 announcement: https://press.spglobal.com/2026-09-04-Bloom-Energy,-Illumina,-and-Everpure-Set-to-Join-S-P-500-Others-to-Join-S-P-100,-S-P-MidCap-400,-and-S-P-SmallCap-600
  Explicit before-open September 21 S&P 500 additions BE, P (Everpure), ILMN and deletions TAP, TTD, BLDR agree with the provisional code. P needs issuer-specific provider mapping; do not infer identity from the symbol alone.
- October 1 announcement: https://press.spglobal.com/2026-10-01-Vylor-Added-to-the-S-P-500-Twilio-Set-to-Join-S-P-500-Others-to-Join-S-P-MidCap-400-and-S-P-SmallCap-600
  Effective-date table confirms VYLR addition October 1, CTVA deletion October 6, and TWLO addition/WBD deletion October 6. Preserve the temporary overlap; the VYLR GICS change is separately effective October 6.
- August 13 announcement: https://press.spglobal.com/2026-08-13-Reddit-Set-to-Join-S-P-500-and-Sun-Communities-to-Join-S-P-MidCap-400
  Confirms RDDT replacing AVB before the August 18 open. Describes EQR becoming VMRK after a pending merger, without dating the ticker change.
- Vivmark Form 8-K, accession 0001140361-26-033377, CIK 0000906107: https://sec.gov/Archives/edgar/data/906107/000114036126033377/ef20080318_8k.htm
  Confirms the August 17 closing and legal name change, and states in Item 5.03 that NYSE common shares trade under VMRK beginning August 18, 2026. This supports the CSV's session-date transition: EQR through August 17, VMRK from August 18, same registrant. AVB is a separate predecessor, not a ticker alias for EQR.
- MIAX options corporate-action notice: https://www.miaxglobal.com/alert/2026/08/17/miax-exchange-group-options-markets-corporate-action-alert-equity-0
  Independently corroborates August 18 as the effective symbol-change date. Provider behavior for premarket, prior-close and ranking lookups across the boundary has not been verified.

These checks support the listed September–October events, but do not establish an exhaustive change history or provider symbol validity. The baseline, earlier transitions, and exact rename dates still require verification. No approval evidence or historical manifest has been generated.

The collector now accepts `ticker_mapping_by_session` overrides keyed by New York session date. The offline EQR/VMRK regression verifies date-specific request routing and canonical response keys. Prior daily bar pulls are confined to the previous session's calendar date. Weekly ranking totals are still supplied evidence, not independently collected or verified by this change. No live Alpaca requests were made.

This note is a checkpoint, not a passing review, and must not be supplied as approval evidence to the historical runner.
