# December 20 — CCL and XOM provider identifier checks

Status: both named provider identifier transitions corroborated. Not full membership or backfill approval.

| Symbol | Alpaca old → new CUSIP | Provider process date | Raw SIP 5-minute bars, 04:00–09:30 ET (exclusive end) |
|---|---|---|---|
| CCL | 143658300 → G2004J103 | 2026-05-07 | May 6: 63; May 7: 42; May 8: 49 |
| XOM | 30231G102 → 30233Q108 | 2026-07-02 | July 1: 19; July 2: 17 |

Alpaca `/v1/corporate-actions`, queried by symbol and the date ranges above, returned terminal responses and explicit same-symbol `name_changes` records: CCL `35c3056d-4bf0-43b4-a21f-d0cc9d94fa4c`; XOM `71daae23-2985-4549-870e-a6d678474b6b`. The CCL query also returned a separate CUK → CCL record on May 8 (`634b404b-c916-480e-8f0a-f5195b60abda`, old CUSIP 14365C103). Do not import historic CUK as a prior alias for CCL. The old CCL and XOM CUSIPs agree with the reconciled December 31 SPY crosswalk. Each SIP bar request finished in one page with explicit `asof=-`; bars themselves do not carry a CUSIP and cannot independently prove which identifier supplies each bar.

Carnival's [May 7 filing](https://www.sec.gov/Archives/edgar/data/815097/000110465926057200/tm2613680d1_8k.htm) corroborates the unification/redomiciliation and retained CCL symbol. ExxonMobil's [July 1 filing](https://www.sec.gov/Archives/edgar/data/2115436/000119312526291990/d71068d8k12b.htm) describes the reorganization; the July 2 provider date is distinct from legal effectiveness. [Eurex](https://www.eurex.com/ex-en/rules-regs/corporate-actions/corporate-action-information/Exxon-Mobil-Corporation-Name-Change-ISIN-Change-5377362) corroborates US30231G1022 → US30233Q1085, not the NYSE effective session.

Remaining: the SPY crosswalk is not an official baseline roster; the September–October notice review is not a completeness certification. Obtain dated index membership evidence for that window and complete the reviewed ticker/ranking provenance before historical collection. No roster changes, full historical backfill, or holdout access.
