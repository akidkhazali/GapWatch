# Remaining identifier checks — December 20, 2026

The completed Alpaca corporate-actions query and bounded SIP raw/split daily-bar checks are saved in `%LOCALAPPDATA%/GapWatch/2026-12-20-identifier-and-split-probe.json`. The daily-bar probe measures the change in the adjusted/raw price multiplier across the boundary, not a stock return or full validation of the Model A collector.

| Ticker | Provider CUSIP transition | First affected session | Observed normalization |
|---|---|---|---|
| AMCR | G0250X107 → G0250X149 | Jan 15 | 1-for-5 reverse split; prior raw close ×5 |
| DD | 26614N102 → 26614N201 | Jun 24 | 1-for-3 reverse split; prior raw close ×3 |
| HON | 438516106 → 438516205 | Jun 29 | 1-for-2 reverse split; prior raw close ×2; HONA spin-off is separate |
| OKE | 682680103 → 30609A109 | Sep 11 provider process date | One-for-one reorganization, legally completed Sep 10; multiplier 1 |

Alphabet's June 2 SEC pricing term sheet explicitly maps GOOGL (Class A) to US02079K3059 and GOOG (Class C) to US02079K1079. Alpaca's March, June and September dividend CUSIPs agree. This resolves the conflict in favor of the October VOO extract and identifies two reversed rows in `18DecBaselineCrosswalkReconciled.csv`; also supersedes the earlier warning against these VOO mappings in `20DecOctoberRosterCrosscheck.md`. Original evidence files are retained unchanged; use the verified mapping if preparing a reviewed successor crosswalk.

Next: validate weekly ranking provenance with the locked 20-session premarket method and reviewed point-in-time identities. This is not formal membership certification, and no backfill or protected holdout outcomes were accessed. No model or quote rules changed.

Sources:
- AMCR: https://sec.gov/Archives/edgar/data/1748790/000110465926004081/tm262755d1_8k.htm ; https://sec.gov/Archives/edgar/data/92500/000206657826001025/primary_doc.xml links the new CUSIP to JE00BV7DQ550.
- DD: https://infomemo.theocc.com/infomemos?number=59225
- HON: https://www.sec.gov/Archives/edgar/data/773840/000077384026000084/hon-20260625.htm
- OKE: https://www.sec.gov/Archives/edgar/data/1039684/000119312526387972/d81803d8k12b.htm
- Alphabet: https://www.sec.gov/Archives/edgar/data/1652044/000119312526254474/d152589dfwp.htm
