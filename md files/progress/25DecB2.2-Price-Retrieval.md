# B2.2 | Walmart FY25 Q3 · 25 December 2026

Retrieved Alpaca SIP WMT and SPY with gap_event_prices.py. Six matched checkpoints, 12 observations. Private snapshot: `%LOCALAPPDATA%/GapWatch/B2-private/WMT-20261225T153754508161Z.json`. Reuse this snapshot rather than pulling again. Keep out of B3.

Raw daily bars for C0, D1, D5 and D20 (ET dates verified); positive volume and close within low/high. Latest eligible two-minute quotes strictly before 09:30 and through 10:00 ET; nanosecond boundaries, positive sizes and non-crossed quotes. Verified saved output. 62 tests passed including tests/test_event_prices.py.

B2.3: verify corporate actions and align dividend/split handling before returns. Historical availability not proven by retrieval; daily bar timestamp is not close availability. Use synthetic data for visible calculations until B3 freeze. No returns calculated.