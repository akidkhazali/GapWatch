B5 sandbox price verification — bounded closeout

Scope: verify saved sandbox bars and corporate-action readiness only. No formal B5 admission, no new issuer search, no model calls, no additional paid calls.

Verified:
- price-replay.json SHA256: 7869220fc658675c722f9e319a5fe5586ccf7c8394c9a11b4da77d3ca378cb42.
- Four cases, 20 XNYS sessions each, terminal pagination confirmed.
- Stock and SPY endpoints present at D1, D5 and D20; timestamps map to the labelled New York session; positive volume and valid high/low/close bounds passed.
- Provisional D1-to-D5 adjusted spreads: BBY -3.535 pp, ULTA +4.151 pp, DKS -4.353 pp, FIVE +20.763 pp.

Corporate-action readback:
- BBY, ULTA, FIVE and SPY: no Alpaca actions returned for 2024-08-20 through 2024-10-05.
- DKS: one cash dividend, ex-date 2024-09-20, rate $1.10, process date 2024-10-04. It is outside D1-D5 but overlaps the D20 window; D20 is therefore withheld rather than adjusted or interpreted.
- All action responses had terminal pagination.

Decision:
The D1-D5 bars are internally ready for sandbox diagnostics, subject to unresolved public-timing limitations for BBY and DKS. They are not formal B5 evidence. D20 remains withheld for DKS. No further collection or feature work is warranted in this pass.

Saved files:
- %LOCALAPPDATA%/GapWatch/B5-pilot/collection01-sandbox-repaired/price-replay.json
- %LOCALAPPDATA%/GapWatch/B5-pilot/collection01-sandbox-repaired/corporate-actions.json

Next product-level step: return to B4 independent reader review. Keep B5 formal outcomes closed.
