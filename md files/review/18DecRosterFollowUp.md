# Model A roster follow-up — Dec 18

Not approval evidence. No changes to inputs, exporter, coverage rules or gates; no Alpaca calls, price backfill or holdout opened.

## Actionable finding: missing Oct 6 symbol boundary

The exporter correctly drops WBD and adds TWLO, but carries PSKY forward. The issuer filing confirms PSKY became SKYD for its Class B stock on the NYSE Oct 6 [1]. Keep PSKY through Oct 5, use SKYD from Oct 6 provisionally pending provider verification, and keep WBD separate. This is not an additional index replacement. For Oct 6, test the prior close and earlier ranking sessions under PSKY and same-day observations under SKYD. Do not count both aliases as members.

## Baseline

The accompanying CSV accounts for all 503 local starting tickers. A normalized exact issuer-name join from the SEC's current ticker directory [2] to the Dec 31 SPY filing [3], rejecting shared ISIN matches, yields 405 provisional candidates and 98 unresolved rows. This is a screening crosswalk, not historical verification; review the 98 against dated identifiers and verify class-level mappings for the 405. The filing has 503 distinct ISINs. Keep current issuer naming and ETF membership separate from historical index membership.

## Late summer and fall

Checked 19 Aug–Oct announcements returned by the S&P DJI archive [4]. No additional S&P 500 constituent additions/deletions effective in September or October surfaced beyond the listed Sep 21, Oct 1 and Oct 6 changes. The Oct 30 Okta announcement is effective Nov 4. The archive does not establish completeness for issuer-only symbol changes; there is no independent Oct 31 holdings reconciliation here.

Additional security boundaries: Carnival completed its unification/redomiciliation May 7, retained CCL and changed its security identifier; CUK is not the old alias for CCL [5]. ExxonMobil's reorganization took effect July 1; the filing gives July 2 as the expected first NYSE session for the successor under unchanged XOM, with a new ISIN confirmed by Eurex [6][7]. Both are still unverified in Alpaca. A December IVV comparison also surfaced RKT replacing TECH, but that is a Dec 4 change and outside Model A [8].

## Sources
[1] https://sec.gov/Archives/edgar/data/2041610/000110465926115294/tm2626659d12_ex99-2.htm
[2] https://www.sec.gov/files/company_tickers.json
[3] https://www.sec.gov/Archives/edgar/data/884394/000141036826020131/primary_doc.xml
[4] https://press.spglobal.com/index.php?s=2429&category=784&l=100
[5] https://www.sec.gov/Archives/edgar/data/815097/000110465926057200/tm2613680d1_8k.htm
[6] https://www.sec.gov/Archives/edgar/data/2115436/000119312526291990/d71068d8k12b.htm
[7] https://www.eurex.com/ex-en/rules-regs/corporate-actions/corporate-action-information/Exxon-Mobil-Corporation-Name-Change-ISIN-Change-5377362
[8] https://press.spglobal.com/2026-12-01-Rocket-Companies-Set-to-Join-S-P-500
