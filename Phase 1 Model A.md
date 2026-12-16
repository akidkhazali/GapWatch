# Phase 1 — Model A implementation

`gap_model_a.py` implements the locked two-feature ridge protocol. It performs no network requests and never initiates a historical backfill. Existing caches are read-only. All new outputs are exclusive-create (choose a new filename for another development smoke run).

## Run the engineering smoke test

From the repository in Windows Command Prompt:

```bat
"%LOCALAPPDATA%\GapWatch\export-venv\Scripts\python.exe" -m unittest discover -s tests -v
"%LOCALAPPDATA%\GapWatch\export-venv\Scripts\python.exe" gap_model_a.py development --output "%LOCALAPPDATA%\GapWatch\model-a-development-smoke.json"
```

The existing export environment contains NumPy, pandas and exchange_calendars. Plain `py -3` on this machine lacks exchange_calendars. No sklearn dependency is needed: ridge solves `(Z.T Z + alpha I) beta = Z.T (y - mean(y))`, with an unpenalized intercept and population-standard-deviation scaling. Constant columns use scale 1.

The smoke test fits **fixed alpha 1**, using the four November 23–27 sessions, then exercises prediction and reporting on November 30–December 11. This is engineering validation, **not alpha selection, feature tuning, or formal evidence of performance**. It reads only the named development input files, corresponding frozen weekly rosters and exact strict SIP spread caches. It rejects gate-week or final-period rows and never accesses their outcomes. Missing caches fail rather than fetching.

Verified run: 394/400 complete fit rows; 991/1,000 complete prediction rows across ten sessions; 991 net-scored rows. Output is `%LOCALAPPDATA%/GapWatch/model-a-development-smoke.json`. Synthetic unit/integration fixtures are explicitly test-only and are not saved as real market data.

## Semantics

- Inputs are recomputed: `preopen_midpoint * split_ratio / previous_raw_close - 1` and `log1p(premarket_share_volume)`. Zero volume is valid; negative/missing/nonfinite values are missing rows.
- Target is `stock_1000 / stock_preopen - SPY_1000 / SPY_preopen`.
- Quotes must have positive finite midpoints, timezone-aware source timestamps and two-minute freshness. Preopen is strictly before 09:30 ET; 10:00 is inclusive. pandas retains nanoseconds, including the final nanosecond before the open. Present bid/ask pairs must be valid and agree with the midpoint. Missing bid/ask permits gross but not an active trade's net score.
- All three models share complete input/target rows. Zero predictions/gaps abstain; they remain in denominators. Net comparisons use a common population across models; a row with missing spreads and any active model is excluded from every model's net comparison. Gross is also reported on that exact population.
- Every session is equally weighted, regardless of stock count. Reports retain row predictions, directions, per-session counts, abstentions, missing rows/reasons, and gross/net means. Sessions with no scored rows are explicit; aggregate means are over scored sessions, never implicit zero returns.
- Confidence intervals use seeded moving blocks of five consecutive sessions, percentile 95% intervals, 2,000 draws. Paired comparisons bootstrap session-level ridge-minus-rule differences with the same procedure. A short series or any missing session has no CI rather than bridging gaps. These intervals are descriptive, not independent stock-day inference.
- Costs reuse `gap_costs.net_return`: four fills for equal-dollar stock/opposite-SPY legs, exact selected quoted half-spreads, primary 2 bp/fill, sensitivity 0 and 5. Units are per dollar stock notional. Impact, borrow and fees are omitted; midpoints do not establish executable fills.

## Guarded formal execution — NOT RUN

Only after the full December 14–18 coverage gate passes and a complete separately prepared backfill exists:

```bat
"%LOCALAPPDATA%\GapWatch\export-venv\Scripts\python.exe" gap_model_a.py formal-final --manifest "%LOCALAPPDATA%\GapWatch\model-a-manifest.json" --output "%LOCALAPPDATA%\GapWatch\model-a-final.json" --authorize-final-once
```

Do not run now. The explicit authorization flag is necessary but insufficient: the runner checks the clock, all five gate-session spread cache files and the frozen December 14 roster, and recomputes eligibility to require at least 450/500. A stored `pass` boolean or partial audit does not unlock execution.

The formal manifest schema is `gapwatch-model-a-v1`. It contains:

- `historical_membership_review` and `ticker_mapping_review`: each an object with `path` (relative to the cache root) and `sha256`, referring to nonempty human-reviewed evidence files. The runner checks existence/integrity, **not the truth of the analyst's review**. Existing provisional archive membership is not sufficient evidence.
- `days`: exactly all 208 exchange-session dates January 5–October 30, each mapped to `{ "path": "...json", "sha256": "...", "pull_complete": true }`. Completion attestations come from the separately reviewed backfill, not from this runner.
- Each daily file is a JSON list of exactly 100 rows, including explicit missing observations, matching that week's saved `liquid100-YYYY-MM-DD.json` roster. Each row contains `day`, `symbol`, `previous_close` (or `previous_raw_close`), `split_ratio`, `volume` (or `premarket_volume`) and `quotes`. Quotes are ordered stock entry, stock exit, SPY entry, SPY exit; each observation contains `close`, `quote_time`, and bid/ask when available. Missing quotes use empty objects. No imputation.
- Weekly rosters retain the existing `week`, `ranking_sessions`, and ordered `ranking` schema. The runner validates exactly the preceding 20 exchange sessions, 100 positive scores, descending median-dollar-volume ordering and ticker tie-break. Historical constituent eligibility and the underlying ranking computation must be established by the reviewed backfill, not substituted with current membership.

All session files must exist and attest completed pulls before fitting. Training uses January 5–June 30; validation July 1–August 31. Only training rows fit the scaler during alpha selection over 0.01, 0.1, 1, 10, 100 (exact MSE ties prefer larger alpha). Scaler and ridge are then refitted on training plus validation. Before reading September 1–October 30 outcomes, the frozen model, validation scores and manifest digest are written to exclusive `model-a-final-opened.json`. This marker blocks accidental second openings across output filenames. If a final read or integrity check fails after the marker, stop and investigate; do not casually delete it or rerun. Test checksums and exact row membership are verified when the final outcomes are opened.

The implementation does not create or certify the historical backfill. Formal results remain blocked until its source completeness and point-in-time membership/ticker reviews are actually ready. No real final outcomes were opened during implementation; formal orchestration was exercised only with clearly labeled temporary synthetic fixtures.
