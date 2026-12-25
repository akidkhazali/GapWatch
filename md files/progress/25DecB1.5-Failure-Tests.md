# B1.5 | Offline replay failure checks

25 December 2026 · Pass for saved Walmart pair only.

`tests/test_b15.py` covers wrong fiscal year, blank or inverted ranges, conflicting prior, basis mismatch, absent disclosure, malformed timestamps, missing text, future disclosure and unsupported Flowserve layout. `gap_guidance.py` now checks timestamps before content, rejects missing text and avoids printing raw timestamp exceptions. Valid and broken future tables produced identical withheld cards.

Run from project root in Command Prompt:

    "%LOCALAPPDATA%\GapWatch\export-venv\Scripts\python.exe" -B -m unittest discover -s tests

57 tests passed including four new methods. Separate `tests/fixtures/edgar/evaluate_new_issuers.py`: 1/2 matched. UPS correctly unknown. Flowserve adjusted EPS remains missed: unknown is safe, not a successful extraction.

Next: B2.1 exchange-session timeline on offline fixtures. Keep B3 independent of returns. Actual first publication and retrospective valuation prior remain unresolved; no live coverage claim.