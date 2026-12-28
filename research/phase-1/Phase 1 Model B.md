# Phase 1 — Model B: filing metadata baseline

Model B asks whether filing activity carries standalone signal. It uses fixed-alpha ridge (α = 1) and trains its scaler only on training rows. Inputs are `log1p(filing_count)` and `log1p(minutes_since_latest)` (encoded as zero for a completed no-filing search). Prices supply the target, not input features: stock midpoint return minus SPY midpoint return from strictly before 09:30 ET to 10:00 ET, with two-minute quote freshness.

## Data and reproducibility

- `gap_edgar.py`: accession discovery and optional document collection. Direct live SEC access returned HTTP 403. Offline development used browser-saved official submissions files and the SEC bulk archive.
- `gap_news_mvp.py` and `gap_guidance.py`: saved-exhibit demo and evidence-backed guidance comparison. The Walmart/GM parsers are layout-specific and tested on Markdown extracts, not raw EDGAR HTML. Guidance is not a fitted Model B feature.
- `gap_model_b.py`: offline fit and score. The default command is an engineering smoke test with synthetic labels and one real saved feature row, not a reproduction of the real-data result.
- `gap_news_development.py`: offline join for the original saved development split. It keeps missing mapping, incomplete filing searches, and completed zero-filing windows separate. The bulk expansion and added week were run separately; their manifests and reports are retained locally.

From the repository in Windows Command Prompt:

```bat
py -3 gap_news_mvp.py tests\fixtures\edgar\gm-morning.json
"%LOCALAPPDATA%\GapWatch\export-venv\Scripts\python.exe" -B gap_model_b.py
```

The bulk run used 8-K and 8-K/A acceptance timestamps as a historical availability proxy. The window begins at the previous exchange session’s actual close and ends strictly before 09:30 ET. Counts use unique accessions. Share classes share issuer-level features but remain separate stock-day labels. SEC snapshot ticker mappings are not independently verified as of every session.

## Development runs

| Run | Training (with filings) | Scoring (with filings) | Model B MSE | Training-mean MSE |
| --- | ---: | ---: | ---: | ---: |
| Frozen development rosters | 394 (19) | 991 (33) | 0.000275166 | 0.000275193 |
| Added November 9–13 to training | 891 (41) | 991 (33) | 0.000265012 | 0.000263908 |

The first three-issuer run trained on 12 verified zero-filing rows and was intercept-only. The first full-roster run was effectively tied with the training mean. Adding November 9–13 produced 497 eligible stock-days on a provisional roster; the expanded model was 0.42% worse than its matching training-mean baseline on the unchanged scoring set. Compare each model to its own baseline because the training mean changes when sessions are added. These are development MSEs, not formal out-of-sample, trading-cost, or profitability evidence.

Local records under `%LOCALAPPDATA%/GapWatch`:

- `model-b-sec-pilot-complete-report.json` — three-issuer pilot.
- `model-b-bulk-20261221-221027-report.json` and matching `-manifest.json` — original full-roster development run.
- `model-b-nov09-20261221-221520/validated-targets-exploratory.json` — added week’s validated targets.
- `model-b-bulk-20261221-222126-report.json` and matching `-manifest.json` — expanded fit.

## Next experiment

Build Model C with the existing price/volume and filing-metadata inputs. Compare C against A on the same eligible rows to measure incremental value. Verify dated security-to-CIK mappings and freeze a fresh chronological test before drawing conclusions. The formal holdout was not opened. Embeddings and broader guidance extraction are deferred.
