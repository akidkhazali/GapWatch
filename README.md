# GapWatch | Project guide

Start with [B4 Walmart replay](README-B4.md) and the [master roadmap](md%20files/GapWatch%20-%20Master%20Roadmap.md). Run the replay from this folder.

- `src/`: Python modules, tests and fixtures. For older commands naming a bare Python file, change into src first.
- `walmart/model/`: B3 workbooks, builders and frozen B3.7 archive. Do not regenerate for replay.
- `reports/`: saved HTML and CSV outputs.
- `md files/`: plans, progress logs and reviews. `Documents/`: original documents and checkpoints.
- `research/`: Phase 1 studies and brainstorming. `spikes/`: parser experiments.
- `tools/`: Markdown converter and launcher.
- `Run GapWatch.cmd`: SEC browser, separate from B4.

---

# GapWatch

GapWatch is a premarket research prototype for U.S. stocks. The local web app finds recent SEC 8-K filings by ticker and links to the original documents. Phase 1 asks whether filings add predictive value beyond price and volume for the move from just before the regular open to 10:00 a.m. Eastern Time (ET). **No prediction models have been trained.**

## Phase 1 progress

| Coverage check | Usable stock-days |
| --- | ---: |
| 20-stock midpoint holdout, strictly pre-9:30 to 10:00 ET vs. XLK, before 23/5 (5 sessions) | 100 / 100 |
| Same holdout after 23/5 (5 sessions) | 99 / 100 |
| Two-year S&P 500 minute-bar archive, pre-9:30 to 10:00 ET vs. SPY | 106,707 / 252,010 (42.3%) |
| Paired S&P 500 spot check vs. SPY, same 202 stock-days | 75 / 202 with bars; 186 / 202 with midpoints |

SPY had usable prices at both cutoffs on all 501 archive sessions. Missing pre-open stock prices were the main coverage gap. Midpoints improved coverage, but the single post-23/5 spot-check date reached only 87 / 101 (86.1%). These are coverage results, not prediction accuracy or evidence that 23/5 caused the difference.

`coverage_pilot.py` compares historical Alpaca SIP minute bars and bid–ask midpoints. `export_archive.py` produced the local `GapWatch SP500 Archive.xlsx`, covering December 12, 2024 through December 11, 2026. It separates inputs from outcomes and uses **minute-bar closes, not midpoints**. It does not include filings, previous closes, pre-open volume, or split adjustments. Late-2026 index membership is provisional.

## Local web app (Windows Command Prompt)

Double-click `Run GapWatch.cmd` in File Explorer, or run `"Run GapWatch.cmd"`
from the project folder in Command Prompt. It uses the Windows `py` launcher,
asks for your SEC contact email if not already configured, and opens
http://127.0.0.1:8078 in your browser. Click **Find filings** to try the prefilled Apple example. Enter another ticker
or date range to search the SEC's recent 8-K index. Times are New York time.
No API key is required for SEC filing search. Press Ctrl+C in the terminal to stop the server.

## Historical price coverage

Create Alpaca Market Data credentials in your Alpaca dashboard. Put them in
`%LOCALAPPDATA%\GapWatch\.env` as `APCA_API_KEY_ID=...` and
`APCA_API_SECRET_KEY=...`, one per line. The file is outside OneDrive and Git.
Nonempty Windows environment variables take precedence. Do not paste credentials
into the web app, chat, or GitHub. Click **Run price check** to audit
AAPL, MSFT, NVDA and XLK across January 29–31, 2025 (12 expected pairs).

## Command-line data checks

Requires Python 3.11+. If Python cannot find America/New_York, run `py -3 -m pip install tzdata`.

- `cd src` first for the following Python commands. Then run `py -3 -m unittest discover -s tests -v`
- Set `SEC_USER_AGENT` to `GapWatch your-contact-email`, then run:
  `py -3 -m gapwatch filings 320193 --start 2025-01-30T16:00:00-05:00 --cutoff 2025-01-31T09:00:00-05:00`
- Set `APCA_API_KEY_ID` and `APCA_API_SECRET_KEY` locally (never put them in source or chat), then run:
  `py -3 -m gapwatch audit 2025-01-30 2025-01-31 --symbols AAPL,MSFT,NVDA,XLK,SPY`

The SEC command reads the recent submissions index only, not older archive pages.
The audit expects explicit trading dates and reports complete symbol/session pairs.
It selects the most recent completed minute within two minutes of each cutoff.
Historical bar closes are trade-price proxies, not executable quotes or proof of live availability.
See https://docs.alpaca.markets/us/reference/stockbars for feed details.

## Next milestone

Validate midpoint coverage across more S&P 500 sessions before and after 23/5. Use SPY as the market benchmark, keep the two-minute freshness limit, and compare quotes strictly before 9:30 with the 10:00 snapshot. Keep 9:00 for context. If usable stock-and-benchmark coverage falls below 90%, test a smaller, more liquid universe on untouched dates before rebuilding the archive.

Once coverage is reliable, add split-aware previous closes, pre-open volume, and filings available by the cutoff. Test gap-continuation and reversal baselines, then compare price-only and filing-aware models on the same chronological holdouts, before and after estimated costs.
