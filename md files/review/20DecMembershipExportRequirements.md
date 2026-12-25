# Historical membership export requirements

Status: awaiting dated constituent data. This is not sign-off.

- S&P 500 membership: all 208 XNYS sessions from January 5 through October 30, 2026, inclusive. Provide one row per security per session, or membership intervals spanning the requested window. Include the dataset's coverage-through date, vintage, effective-at-open/end-of-day convention, and interval endpoint semantics. Do not assume a dated export is current through the requested end.
- Security/ticker history: December 4, 2025 through October 30, 2026, inclusive. The first ranking for January 5 uses 20 XNYS sessions from December 4 through January 2; the ticker export must include historical aliases for ranking candidates even before they entered the index, where applicable. Include a security-level ID (e.g. PERMNO), ticker and ticker validity dates, and CUSIP/ISIN if available. Keep share classes distinct.
- Sources: [S&P DJI SPICE](https://www.spglobal.com/spdji/en/landing/topic/spice/) or [WRDS/CRSP](https://wrds-www.wharton.upenn.edu/pages/classroom/the-sp-500/) if already authorized and the data vintage covers October 30. [Penn State WRDS policy](https://guides.libraries.psu.edu/WRDS) excludes alumni access and limits use to academic and non-commercial research. Do not use those credentials or exports unless eligible and permitted.
- On receipt: retain the original; verify coverage/endpoint conventions; reconcile both directions for every session; check dates and share-class identifiers against the reviewed boundaries; keep unmatched or conflicting rows explicit. Do not overwrite the provisional roster or treat the pilot as signed off.

No further ranking reconstruction, historical price backfill, or holdout access before their respective checks clear.
