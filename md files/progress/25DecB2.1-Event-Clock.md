# B2.1 | Walmart and SPY schedule only
Run `gap_event_clock.py` with the project export-venv Python. XNYS via exchange_calendars 4.13.4. SEC acceptance proxy from B1.2; first publication unverified. Calendar checkpoints are not availability timestamps.

{
  "C0": "2024-11-18T16:00:00-05:00",
  "event": "2024-11-19T06:59:42-05:00",
  "preopen_exclusive": "2024-11-19T09:30:00-05:00",
  "morning": "2024-11-19T10:00:00-05:00",
  "D1": "2024-11-19T16:00:00-05:00",
  "D5": "2024-11-25T16:00:00-05:00",
  "D20": "2024-12-17T16:00:00-05:00"
}
Reuse audit_midpoints.py strict pre-open selection and 10:00 logic after review, not its fixed 2026 dates. gapwatch.py relative_return uses 09:00 bars, not C0. gap_baseline.py handles SPY morning comparisons, not the full close path. Leave gap_backfill.py research caches separate.

B2.2: match WMT/SPY sessions, check SIP freshness and corporate actions, establish actual availability before display. Keep prices isolated from B3. No prices requested here. Test: python -B -m unittest discover -s tests -p test_event_clock.py
