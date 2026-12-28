WMT 19 Nov 2024 | private retrospective B4 replay

## Independent reader check

Use the configured Windows machine with authorised access. Open Command Prompt in the GapWatch folder. This is not a clean-install demo. Under `%LOCALAPPDATA%\GapWatch` you need `export-venv\Scripts\python.exe`, `B2-private\WMT-20261225T153754508161Z.json`, `WMT-b4-actions.json` and `SPY-b4-actions.json`. Do not share private files or credentials.

Run the private replay command below, open the generated HTML and select 10:00 ET then 16:00 ET. Expand Evidence and calculation. Compare the net sales (cc) rows on line 4 of both local extracts named below. Run the two terminal checks and the failed extraction example from the project root.

Without coaching, record the two spreads, the change in guidance, which assumption matters most and why, why the comparison was withheld, and what happened with the missing range. Note any step requiring help. Report observations to the project owner, not private inputs.

## Replay commands
Private replay: "%LOCALAPPDATA%\GapWatch\export-venv\Scripts\python.exe" src\b4_view.py
Open %LOCALAPPDATA%\GapWatch\WMT-Replay.html. Requires the B2 snapshot, frozen archive and local WMT/SPY -b4-actions.json files. Alpaca /v1/corporate-actions queried separately for both tickers 2024-11-18 through 2024-11-19: both empty, pagination complete. Chrome morning and close verified. Withhold: no contemporaneous readiness record, mixed earnings news, assumed discount rate. No public release.

From GapWatch in Command Prompt with local B2 snapshot and walmart/model/freeze_b37.zip:
"%LOCALAPPDATA%\GapWatch\export-venv\Scripts\python.exe" src\wmt_b4.py morning
"%LOCALAPPDATA%\GapWatch\export-venv\Scripts\python.exe" src\wmt_b4.py close

Prior close to 10 ET midpoint: raw WMT minus SPY +3.7680 pp. Prior close to close +2.6316 pp. Model distance suppressed: no independent approval of the 8% hurdle and cash-flow timing. Persistence drives the illustrative range. Both src/tests/fixtures/edgar/wmt-q2.extract.md and wmt-q3.extract.md must match the frozen sales ranges. Missing prior guidance stops the replay. Run from src: `"%LOCALAPPDATA%\GapWatch\export-venv\Scripts\python.exe" -B -m unittest discover -s tests -p "test_b4_guards.py"`. WITHHELD: historical availability unverified, model assumptions not independently reviewed. Release opening also reports 27% global eCommerce growth and 5.3% US comp growth; guidance-only model cannot isolate the reaction. See opening and FY25 outlook:
https://www.sec.gov/Archives/edgar/data/104169/000010416924000170/earningsreleasefy25q3.htm

## Failed extraction: missing November sales outlook

From the GapWatch folder in Windows Command Prompt, run this single line offline. It compares the saved August and November extracts, then removes the current sales range from an in-memory copy only. The actual release and replay are unchanged.

```cmd
"%LOCALAPPDATA%\GapWatch\export-venv\Scripts\python.exe" -B -c "import sys; sys.path[:0]=['src','src/tests']; from test_sales_guidance import OLD,NEW,OPEN,g; compare=lambda doc:g.compare_walmart_sales(OLD,doc,OPEN); r=compare(NEW); print(r['change'],r['revision_pp'],'pp'); missing=(NEW[0].replace('Increase 4.8'+chr(37)+' to 5.1'+chr(37),''),*NEW[1:]); print(compare(missing))"
```

Expected output:

    raised 0.70 pp
    {'change': 'unknown', 'reason': 'missing or invalid current range'}

Without the November range, GapWatch cannot tell whether guidance changed. Unknown does not mean unchanged. This example tests extraction, not the separate decision to withhold a market comparison.
