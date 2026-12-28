# B2.3 | 25 December 2026

Synthetic validation passed. gap_event_returns.calculate accepts B2.2 selected endpoints, verified pair-ready times, cutoff and reviewed action lists. Compound each leg by endpoint ratio with split factors; exclude cash dividends on both legs. Subtract SPY percentage return from WMT percentage return. Windows: C0 to pre-open, pre-open to morning, C0 to D1, D1 to D5 and D1 to D20.

65 tests passed, including tests/test_event_returns.py. Synthetic D1–D20: 21% less 10% = 11 pp. No private snapshot read or actual returns computed.

Alpaca /v1/corporate-actions?symbols=WMT,SPY&start=2024-11-18&end=2024-12-17&limit=1000 returned no next page. Only event ee627c5f-4eca-4591-b06d-e09f6f8ffad0, Dec 3 VZIO cash merger. WMT acquirer, no WMT share conversion. Flag as possible D20 confounder, not a split. No reported split or dividend adjustment required.

Next: B2.4 synthetic visuals. Keep real results sealed until B3 freeze. Historical availability unresolved; do not substitute scheduled times for verified readiness.