B4.3.1 | Discovery tools only
Session(venice) in gap_research_tools.py, VENICE_API_KEY from environment. Share one session per investigation. 6 attempts incl failures. Live query site:corporate.walmart.com Walmart Q2 FY25 earnings August 2024 returned 5; document on first result https://corporate.walmart.com/news/2024/08/15/walmart-releases-q2-fy25-earnings returned 12474 characters. Not a verified vintage. 79 unittest tests passed.
Venice standalone search + scrape avoids reliance on native model tools. At $0.01/success [1], pilot $0.02, session max $0.06 excluding inference and data. Brave direct $5/1000 requests [2] alternative for scale. FactSet daily local midnight snapshots [3] candidate; entitlement, cost and exact WMT annual basis unknown. Benzinga direct 403; fallback excerpt only.
Next B4.3.2: analyst requests via Python permissions, meter model use separately. Quarantine untrusted results until timestamp and basis verified. No committee changes; frozen v1; WITHHELD.
[1] https://docs.venice.ai/guides/tools/web-retrieval
[2] https://brave.com/search/api
[3] https://www.factset.com/marketplace/catalog/product/factset-estimates-pointintime