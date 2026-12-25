# Dec 18 — Model A roster review checkpoint

Status: partial verification; NOT approval evidence. No Alpaca calls, backfill, or protected outcomes opened. No changes to roster, code, or gates.

## Jan–Aug: local set-difference check

Recomputed every addition/removal from the frozen local membership.csv (2,720 snapshots, strictly ordered; SHA256 `36326709d46d6cd25834de5df457b16f5f96fad3a06b9beac28f7b88aa0b0d54`). All 14 observed 2026 transitions through Aug 18 match the effective dates and ticker deltas below. This tests recorded events, not completeness or feed identity. Ordinary index replacements use the effective session, not the announcement date. For spin-offs, membership does not establish that a usable prior close or premarket observation exists.

| Effective session | Adds | Drops | Evidence and interpretation |
|---|---|---|---|
| 2026-01-14 | MRSH | MMC | [1] Same security; unchanged CUSIP. |
| 2026-02-09 | CIEN | DAY | [2]  |
| 2026-03-23 | COHR LITE SATS VRT | LW MOH MTCH PAYC | [3]  |
| 2026-04-09 | CASY | HOLX | [4]  |
| 2026-05-07 | VEEV | CTRA | [5]  |
| 2026-05-21 | BNY | BK | [6] Same common stock; June SEC filing confirms new symbol [17]. |
| 2026-06-01 | FDXF | — | [7] Parent FDX stays; 504 securities. |
| 2026-06-02 | — | EPAM | [7]  |
| 2026-06-22 | FLEX MRVL | CPB POOL | [8]  |
| 2026-06-24 | ECHO | SATS | [9] Same common stock; issuer says CUSIP unchanged. |
| 2026-06-29 | HONA | — | [10] Parent HON stays; 504 securities. |
| 2026-06-30 | — | CAG | [10]  |
| 2026-08-05 | FERG | EA | [11]  |
| 2026-08-18 | RDDT VMRK | AVB EQR | [11] RDDT replaces AVB. VMRK is the EQR continuation; see Dec 17 review for closing filing and exchange notice. |

## Baseline and independent cross-check

The local starting snapshot carried into January is Dec 22, 2025 (503 ticker symbols), not a Jan 2 snapshot. Parsed the SEC SPY Form N-PORT XML and verified `repPdDate=2025-12-31` (do not use `repPdEnd`, which differs). It contains 503 equity records, including the pre-change issuers checked here. This is an ETF holdings proxy, not an official index constituent file. Matching row counts and spot checks do not certify the baseline; reconcile every share class by ISIN/CUSIP and historical ticker, not CUSIP alone (the filing has repeated placeholder CUSIPs).[15]

Compared the year-end and Sep 30 SPY filings by exact issuer name. The changes are consistent with the reviewed membership replacements through Sep 21 plus five name/identity differences to track: Carnival (CCL) and ExxonMobil (XOM) show changed ISINs despite stable LEIs; BEN, SW and SNDK keep ISINs. Treat CCL/XOM as security-identity checks even though the membership CSV shows no symbol delta. Quarter-end holdings cannot establish whether an intra-quarter change was missed or what happened in October.[15][16]

## Sep–Oct and remaining admission work

The local CSV stops Aug 18. The exporter carries that roster forward and overlays provisional Sep 21 (+BE ILMN P / −TAP TTD BLDR), Oct 1 (+VYLR), and Oct 6 (+TWLO / −CTVA WBD) events. The listed events match the notices reviewed Dec 17; preserve the VYLR/CTVA overlap. Absence of intervening CSV rows is not proof of no change. Confirm archive completeness through Oct 31 and symbol identity (notably Everpure P, class-share punctuation, mergers and spin-offs).[13][14]

Next roster action: complete the security-by-security baseline reconciliation and log discrepancies with dated identifiers; resolve the CCL/XOM provider boundaries and certify Sep–Oct completeness separately. Live provider checks and prior-session weekly ranking evidence remain outstanding. Do not admit the real backfill until the coverage gate passes and required evidence is ready.

## Sources
[1] https://www.marsh.com/en/corp/about/news/marsh-mclennan-to-change-nyse-symbol-to-mrsh.html
[2] https://press.spglobal.com/2026-02-04-Ciena-Set-to-Join-S-P-500-Arrowhead-Pharmaceuticals-to-Join-S-P-MidCap-400-ADT-and-OneSpaWorld-Holdings-to-Join-S-P-SmallCap-600
[3] https://press.spglobal.com/2026-03-06-Vertiv-Holdings,-Lumentum-Holdings,-Coherent,-and-EchoStar-Set-to-Join-S-P-500-Others-to-Join-S-P-100,-S-P-MidCap-400,-and-S-P-SmallCap-600
[4] https://press.spglobal.com/2026-04-06-Caseys-General-Stores-Set-to-Join-S-P-500-DigitalOcean-Holdings-to-Join-S-P-MidCap-400-Broadstone-Net-Lease-to-Join-S-P-SmallCap-600
[5] https://press.spglobal.com/2026-04-30-Veeva-Systems-Set-to-Join-S-P-500
[6] https://www.bny.com/corporate/global/en/about-us/newsroom/press-release/bny-announces-planned-change-of-stock-ticker-symbol-to-bny-130465.html
[7] https://press.spglobal.com/2026-05-27-FedEx-Freight-Holding-Company-Set-to-Join-S-P-500-EPAM-Systems-and-Dave-to-Join-S-P-SmallCap-600
[8] https://press.spglobal.com/2026-06-05-Marvell-Technology-and-Flex-Set-to-Join-S-P-500-Others-to-Join-S-P-MidCap-400-and-S-P-SmallCap-600
[9] https://ir.echostar.com/news-releases/news-release-details/echostar-changing-stocker-ticker-sats-echo-marking-companys-next
[10] https://press.spglobal.com/2026-06-23-Honeywell-Aerospace-Set-to-Join-S-P-500-S-P-100-Others-to-Join-S-P-MidCap-400-and-S-P-SmallCap-600
[11] https://press.spglobal.com/2026-07-31-Ferguson-Enterprises-Set-to-Join-S-P-500-and-ADI-Global-Distribution-to-Join-S-P-SmallCap-600?asPDF=1
[12] https://press.spglobal.com/2026-08-13-Reddit-Set-to-Join-S-P-500-and-Sun-Communities-to-Join-S-P-MidCap-400
[13] https://press.spglobal.com/2026-09-04-Bloom-Energy,-Illumina,-and-Everpure-Set-to-Join-S-P-500-Others-to-Join-S-P-100,-S-P-MidCap-400,-and-S-P-SmallCap-600
[14] https://press.spglobal.com/2026-10-01-Vylor-Added-to-the-S-P-500-Twilio-Set-to-Join-S-P-500-Others-to-Join-S-P-MidCap-400-and-S-P-SmallCap-600
[15] https://www.sec.gov/Archives/edgar/data/884394/000141036826020131/primary_doc.xml
[16] https://www.sec.gov/Archives/edgar/data/884394/000141036826123764/primary_doc.xml
[17] https://sec.gov/Archives/edgar/data/1390777/000139077726000086/bk-20260630.htm
