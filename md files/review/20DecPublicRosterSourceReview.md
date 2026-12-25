# No-subscription historical roster source review

Decision: no source checked qualifies for full daily membership and date-effective ticker sign-off. This is not approval evidence.

- Johnbrick123/sp500-data provides a pinned December membership release, but its builder uses fja05680 and Wikipedia. The pinned bridge replays Wikipedia changes and adds manual effective-date changes from S&P announcements. It also maps historical tickers to terminal rename labels. The published membership is not independent confirmation of GapWatch's source lineage and its ticker column cannot serve as an as-traded Alpaca alias history. Reviewed code, not the parquet rows. [1][2]
- Chinobing's Wikipedia-derived CSV was already reconciled in the 208-session diagnostic. Its lagged and conflicting snapshots preclude using it as a reference of record. See `20DecMembershipDiscrepancyAdjudication.md`.
- History of Market corroborates the published October changes but the change-list page reviewed does not establish independent daily roster and security-identifier coverage. [3]
- EODHD advertises historical index constituents on plans with its Fundamentals API. Free entitlement to the required S&P 500 export and date-effective identifier history was not verified; no account or subscription was created. [4]

The gap remains a dated membership reference for January 5–October 30, 2026 and date-effective security/ticker history back to December 4, 2025. No remaining rankings, price backfill, or holdout access ran. If an authorized export becomes available, verify vintage and interval conventions and reconcile both directions for all 208 sessions before scaling.

[1] https://github.com/Johnbrick123/sp500-data/releases/tag/snapshot-2026-12
[2] https://raw.githubusercontent.com/Johnbrick123/sp500-data/snapshot-2026-12/bridge_membership.py
[3] https://historyofmarket.com/sp500/changes
[4] https://eodhd.com/financial-apis-blog/sp-500-historical-constituents-data
