# B1.1 | Guidance audit · 25 December 2026
Decision: reuse the SEC collector and matching rules. B1 remains open. No production changes.

## Offline evidence
From project root using the GapWatch export-venv Python, run `python -B -m unittest discover -s tests -p "*guidance*.py" -v` (3 passed) and repeat with `*edgar*.py` (2 passed). These checks do not establish live download or raw exhibit parsing.

- gap_edgar.py: retain accession, timestamp, index, document and exhibit capture. Verify actual Exhibit 99.1 and issuer publication time separately before relying on timing.
- gap_news_mvp.py and gap_news_development.py handle news features and research joins, not financial evidence. Keep separate.
- gap_guidance.py: retain issuer/period/metric-basis/unit matching, dated latest prior, conflicting-source abstention and source links. Lines 16–22 parse dollar ranges; line 102 requires USD/share. Add a separate percentage parser and explicit basis checks rather than removing the guard. Preserve EPS tests. Record both range direction and width, plus reasons for unknown.

## Candidate review · tests/fixtures/edgar
Walmart FY25 Q2 and Q3 extracts, line 4 each: consolidated net sales (cc) growth 3.75%–4.75%, then net sales (cc) 4.8%–5.1%. Q3 repeats the earlier range. This is manual inspection, not parser output. Verify both original tables and footnotes before equating scope. Never relabel constant-currency sales growth as reported revenue growth.

GM extracts lack a sales/revenue pair. UPS provides one revenue estimate. Flowserve remains an unsupported-layout regression case; the separate spike used reconstructed HTML, not the original SEC table.

## B1.2 handoff
Check Walmart originals linked in tests/test_guidance_exhibit.py lines 33–34, fiscal headers, currency basis, consolidation, release timing and prior model availability. Accept only if the intended metric and scope match; otherwise choose another issuer. Require missing current cells and absent prior documents to return unknown.
