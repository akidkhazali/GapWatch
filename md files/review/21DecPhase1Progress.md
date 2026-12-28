# GapWatch — Phase 1 progress

21 December 2026 · Session closeout

## What shipped

- Built an offline SEC filing pipeline, a news-only ridge baseline (Model B), and a join to existing SPY-relative return labels. Missing filing coverage stays distinct from a completed search with zero qualifying filings.
- Verified guidance extraction on saved Walmart and GM exhibit extracts. The parser missed Flowserve’s valid update in an unsupported layout. Scrapling and lxml tied in a limited offline comparison, so Scrapling was not added. Raw EDGAR exhibit parsing and direct live collection remain unverified; direct requests returned HTTP 403. The user-provided SEC exports and bulk ZIP enabled offline development.
- Expanded from three issuers to the frozen development rosters. Reconstructed a provisional Liquid 100 roster for November 9–13 and validated both stock and SPY quotes on 497 of 500 stock-days. Added those five sessions to training only.

## Latest development result

Model B used only filing count and recency. On the unchanged November 30–December 11 scoring set, it trained on 891 stock-days (41 filing-positive) and scored 991 (33 filing-positive). Its mean squared error was 0.000265012 versus 0.000263908 for predicting the training mean: 0.42% worse.

The simple news features did not beat the baseline on this split. This does not establish whether news adds value beyond price and volume. The added roster and near-window SEC ticker-to-CIK matches are provisional. No formal holdout was opened.

## Pick up next time

1. Build Model C with Model A’s price and volume inputs plus Model B’s filing count and recency. Compare A and C on identical stock-days using the existing development set to verify the comparison.
2. Verify dated ticker-to-CIK mappings and lock a fresh chronological test before interpreting any performance difference. Keep the existing formal holdout untouched and defer embeddings.

## Supporting records

- See `Phase 1 Model B.md` for commands, feature rules, and the development run history.
- Latest report: `%LOCALAPPDATA%/GapWatch/model-b-bulk-20261221-222126-report.json`.
