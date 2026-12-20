# October roster cross-check — December 20, 2026

Status: ETF endpoint corroboration only. Not official index sign-off or authorization to collect historical prices or open the holdout.

Compared the exporter's October 30 effective roster against the October 31 VOO holdings CSV compiled by Portfolio Terminal from Vanguard. Of 506 rows, excluded the two CVRs and the SKYD warrant (rows 504–506), not the SKYD common stock. Mapped only BRK-B and BF-B to the local class-share spelling. Result: 503 distinct equity tickers and 503 distinct identifiers against 503 local tickers, with zero ticker differences in either direction. The extract is saved as `%LOCALAPPDATA%/GapWatch/voo-20261031-extracted.csv` (SHA-256 of the saved extract: `b4e89bb76ebcf68aad8be1ab1f2c1bb06a59f2b9fd9f03a4da3e9d39b94e7b02`).

October endpoint cannot prove intramonth completeness. The official S&P announcement documents the VYLR addition on October 1 and the CTVA/WBD deletions and TWLO addition on October 6; the October 30 Okta notice is effective November 4, not October. S&P's October 30 factsheet shows only the top ten names, not a full roster.

## Identifier differences against December SPY crosswalk

Eight overlapping ticker rows differ by ISIN. CCL and XOM match the newer identifiers supported by the separately reviewed corporate-action records. The VOO extract pairs GOOG and GOOGL with the opposite ISINs from the December SPY crosswalk. The S&P factsheet identifies GOOGL as Class A and GOOG as Class C but does not establish their ISINs. Do not carry those mappings into evidence. Four additional same-symbol differences need dated corporate-action validation before approval:

| Ticker | December SPY crosswalk | October VOO extract |
|---|---|---|
| AMCR | JE00BJ1F3079 | JE00BV7DQ550 |
| DD | US26614N1028 | US26614N2018 |
| HON | US4385161066 | US4385162056 |
| OKE | US6826801036 | US30609A1097 |

No model, roster, threshold or quote rule was changed. No ranking backfill or protected outcome access ran. Next: verify these four boundaries against dated issuer/provider records, then finish ticker and ranking provenance.

Sources:
- https://portfolio-terminal.com/etf/voo/holdings.csv
- https://press.spglobal.com/2026-10-01-Vylor-Added-to-the-S-P-500-Twilio-Set-to-Join-S-P-500-Others-to-Join-S-P-MidCap-400-and-S-P-SmallCap-600
- https://press.spglobal.com/2026-10-30-Okta-Set-to-Join-S-P-500-Others-to-Join-S-P-MidCap-400-and-S-P-SmallCap-600
- `18DecBaselineCrosswalkReconciled.csv` and `20DecIdentifierReview.md`
