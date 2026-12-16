# Phase 1 — Offline backfill preparation

`gap_backfill.py` adds a resumable **offline development** adapter and strict daily dataset validation, using existing Model A row/manifest formats. No network code is imported or called. It is preparation, **not a finished historical market-data downloader**.

## Verified workflow

Use a fresh private destination (outside the repository and OneDrive). Repeat the collection command seven times to process the 14 permitted sessions in two-session batches, then run handoff. Repeating collection skips daily payloads whose saved SHA-256 still agrees. A corrupt payload is recollected from source. Single writer per destination only.

```bat
"%LOCALAPPDATA%\GapWatch\export-venv\Scripts\python.exe" gap_backfill.py development --root "%LOCALAPPDATA%\GapWatch" --destination "%LOCALAPPDATA%\GapWatch\backfill-prep-my-run" --batch-size 2
"%LOCALAPPDATA%\GapWatch\export-venv\Scripts\python.exe" gap_backfill.py development --root "%LOCALAPPDATA%\GapWatch" --destination "%LOCALAPPDATA%\GapWatch\backfill-prep-my-run" --batch-size 2 --handoff
"%LOCALAPPDATA%\GapWatch\export-venv\Scripts\python.exe" -m unittest discover -s tests -v
```

Only Nov 23–27 and Nov 30–Dec 11 are accepted by the development adapter. Missing cache files produce incomplete source transactions, never a live fetch. Each successful transaction persists a daily payload then atomically checkpoints its digest, source digests, and provenance. Failed transactions store error class and `pull_complete: false`; they do not claim missing quotes. A crash before manifest checkpoint leaves an untrusted payload that is recollected. Validation and handoff reports have unique exclusive-create names.

Validation checks 100 unique roster-matching stock-days, preceding 20 exchange sessions, ordered positive roster scores, previous session, finite positive raw close/split ratio, nonnegative premarket share volume, and all four valid bid/ask-consistent SIP midpoints with nanosecond-preserving two-minute freshness. Preopen is strictly before 09:30; 10:00 is inclusive. Model A recomputes split-normalized gap and target. No imputation or changed exclusions. An absent quote is missing only within a successfully loaded legacy completed cache; legacy page completion is still an attestation, not independently established fact.

The Python validator's optional `evidence` argument accepts effective date bounds, candidate members, ticker mapping, source reference, and all candidate premarket dollar totals for each of the 20 ranking sessions. It recomputes median ranking and ticker tie-break exactly, including zero-trade totals. This establishes consistency of supplied evidence, **not historical truth**. Current evidence is never promoted to independently verified history. Development caches lack that evidence; the report explicitly records unresolved membership, ticker, ranking-source, split, and volume provenance. Later development input rows omit prior-bar date, so calendar-derived prior-session metadata is explicitly labeled as derived, not independently verified.

Handoff fits fixed alpha 1 on Nov 23–27 and scores Nov 30–Dec 11 using the exact validated rows, Model A scaling, matched models and cost reporting. No tuning and no formal performance claims.

## Actual engineering result

Private artifact directory: `%LOCALAPPDATA%/GapWatch/backfill-prep-dev-90338d9e39a54ea99eb975d97d3f6cca`.

Seven two-session batches reached 14 complete sessions; restart skipped all 14 verified payloads and attempted zero. `execution-summary.json` and the linked `model-a-handoff-*.json` were read back: 1,385 eligible of 1,400 rows, 394 fitting rows, 991 evaluation/net rows. Frozen December 14 roster digest was unchanged before/after. No gate-week quotes, January–October outcomes, or network data were read for this workflow.

## Completed historical preparation hardening

The provider adapter remains **unexecuted on real history**. It consumes raw/split bar and SIP quote pagination, preserves terminal-page receipts, and cross-checks split ratios. The real full gate is checked before any historical inputs. Mandatory membership and ticker review files must pass digest verification before collection; the evidence digest is frozen before the first transaction and must agree on every restart. The entire historical orchestration holds one exclusive writer lock from evidence preflight through review publication. A crashed process can leave a stale lock: remove it only after verifying the writer is dead.

Historical evidence schema is `gapwatch-historical-evidence-v1`, with `weeks` keyed by Monday, each containing `roster` and `evidence`. Both review references are mandatory `{path, sha256}` relative to the evidence file. Candidate ticker aliases are applied to provider requests and mapped back to canonical roster symbols. Historical CLI accepts `--evidence PATH --days YYYY-MM-DD ... --batch-size 2`; do not execute real history before authorization and a passing gate.

Every formal manifest now requires terminal receipts; no legacy bypass remains. Final payloads and source pages are stored under `protected-final/` and opened by Model A only after the frozen-model marker. This is workflow isolation, not encryption or filesystem ACL isolation.

Verified: **36 tests passed**, including one combined synthetic provider → all 208 historical sessions → complete manifest → formal final pipeline. The test asserts real alias use, writer-lock exclusion, final partition paths, marker-before-final-page reads, and changed-evidence rejection. Existing synthetic tests were updated with receipts. Scoped Pyright across both production modules and all three touched test modules: **0 errors, 0 warnings**. `git diff --check` passed.

Fresh private offline smoke directory: `%LOCALAPPDATA%/GapWatch/backfill-final-smoke-c0340fac6ada42a2a72256b45bff6667`. Saved handoff was read back: **394 fitting rows; 991 gross and net evaluation rows**. Restart skipped all 14 sessions and attempted zero. Only permitted development caches were used; no real network market-data requests, historical outcomes, or final holdout were accessed. Review truth remains a human responsibility; consistent supplied evidence does not independently establish historical truth.

