# GapWatch — Phase 1 data check

Requires Python 3.11+. If Python cannot find America/New_York, run `python3 -m pip install tzdata`.

- `python3 -m unittest discover -s tests -v`
- Set `SEC_USER_AGENT` to `GapWatch your-contact-email`, then run:
  `python3 -m gapwatch filings 320193 --start 2025-01-30T16:00:00-05:00 --cutoff 2025-01-31T09:00:00-05:00`
- Set `APCA_API_KEY_ID` and `APCA_API_SECRET_KEY` locally (never put them in source or chat), then run:
  `python3 -m gapwatch audit 2025-01-30 2025-01-31 --symbols AAPL,MSFT,NVDA,XLK,SPY`

The SEC command reads the recent submissions index only, not older archive pages.
The audit expects explicit trading dates and reports complete symbol/session pairs.
It selects the most recent completed minute within two minutes of each cutoff.
Historical bar closes are trade-price proxies, not executable quotes or proof of live availability.
See https://docs.alpaca.markets/us/reference/stockbars for feed details.

Next gate: run the coverage check on 20–30 stocks plus their sector ETFs before fitting any models.
