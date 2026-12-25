# Guidance HTML parser spike

Verdict: partial. Both lxml and Scrapling passed the same three offline checks; no reason to add Scrapling yet. Neither was tested on raw EDGAR HTML here.

- Flowserve: HTML reconstructed from the saved SEC extract, not downloaded HTML. Both extracted prior $2.50–$2.70 and revised $2.60–$2.75.
- Flowserve with current cell removed: both preserved the empty cell and returned unknown.
- UPS: real issuer-site HTML; both found 13 tables and returned unknown for full-year adjusted EPS guidance.

UPS source: https://investors.ups.com/news-events/press-releases/detail/2127/ups-releases-2q-2024-earnings

Install Scrapling in an isolated Python environment, save the UPS release HTML locally, and run `python spikes/001-guidance-html/compare_parsers.py PATH_TO_UPS_HTML` from the repository root. The runner imports lxml and Scrapling for offline parsing only.

The rule is a prototype for explicit prior/revised headers, not a general guidance parser. It does not validate fiscal period, handle merged cells, or verify filing availability at the cutoff. Before integrating it, test those cases against fresh raw exhibits and keep unsupported layouts as unknown.
