# Phase 1 — Liquid 100 coverage holdout

Rank session-effective S&P 500 candidates by median premarket dollar volume over the 20 completed NYSE sessions before each Monday. Dollar volume is estimated from Alpaca SIP five-minute bar VWAP × volume from 04:00 to strictly before 09:30 ET; sessions without returned bars count as zero. Break ties alphabetically and freeze the top 100 for the week. Late-2026 index membership is provisional.

| Untouched week | Completed sessions audited | SPY-joined stock-days | 90% gate |
|---|---:|---:|---|
| Nov 23–27, 2026 (before 23/5) | 4 | 394/400 (98.5%) | Pass |
| Dec 14–18, 2026 (after 23/5) | 0 at time of run | Not yet measured | Pending |

Thanksgiving is not a trading session. Keep the same SIP midpoint rules: two-minute freshness, strictly before 09:30 ET and at or before 10:00 ET, with SPY as benchmark. Do not count missing future sessions as coverage failures. This tests quote availability, not prediction quality. Do not start the archive backfill until both cohorts have been checked.

The Dec 14 roster was saved before the regular open in `%LOCALAPPDATA%\GapWatch\liquid100-2026-12-14.json`. After the week completes, rerun from Command Prompt: `"%LOCALAPPDATA%\GapWatch\export-venv\Scripts\python.exe" -B -m audit_liquid100 2026-12-14`. The ranking uses the same cached prior-session volume inputs.
