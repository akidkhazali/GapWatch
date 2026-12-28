# Walmart | B4 investment review, 26 Dec 2026

Decision: keep the replay as a withheld case. The 19 Nov 2024 close beat SPY by 2.6316 percentage points. The 0.3829 pp beyond WMT-B3.7-v1 is not robust evidence of mispricing. Post-outcome diagnostics only; v1 digest checked and unchanged. Historical report readiness remains unknown.

## What holders should investigate
August-to-November guidance is not the surprise relative to market expectations on Nov 18. The same release reported 27% global e-commerce growth and 21 bp of gross margin expansion.[1] Better mix or fulfillment efficiency could change expected future margins, but the release alone does not establish persistence. Look for sustained operating margin gains after fulfillment costs and incremental capital investment. Avoid adding quarterly gains to a full-year update that already incorporates them. SPY subtraction does not control for retail-specific moves.

## Paired stress test
Capex guidance stayed at approximately 3.0–3.5% of sales.[1] Apply each assumption to BOTH sides. Hold 4% five-year growth and 2.5% perpetual growth fixed. No probability interpretation.

Rate | Capex/sales | Prior USD/share | Persistent revision | Above range pp
---|---|---|---|---
7% | 3.25% | 30.73 | 2.1585% | 0.4731
8% | 3.25% | 24.11 | 2.2487% | 0.3829
9% | 3.25% | 19.52 | 2.3470% | 0.2846
8% | 3% | 28.21 | 2.0196% | 0.6120
8% | 3.5% | 20.01 | 2.5717% | 0.0599
9% | 3.5% | — | 2.7083% | 0 (inside)

Reproduction from frozen B3.6 and wmt_b4.py close: USD m, c and r as fractions. F=12093.580196+(0.0325-c)*669383.0725; D=221.351084+(0.0325-c)*4498.459. k=1.04/(1+r); A=(74/366+sum(k^i for i=1..5)+k^5*1.025/(r-0.025))/(1+r)^(74/365). Revision %=100*D*A/(F*A-44539). Higher capex shrinks prior equity proportionally more than the uplift; a larger percentage revision need not mean more cash.

## Before using a new model
The 8% hurdle is not a measured WACC. Document dated Treasury yield, equity risk premium, beta, borrowing cost and market weights. Do not tune to price. The $24.11 prior versus $84.08 prior close signals materially different expectations, not a price target. Replace uniform 74/366 timing with a seasonal remaining-quarter bridge; separate realized Q3 results from forward surprises, normalize working capital beyond trade balances, and tie terminal reinvestment to returns on capital. Validate against dated pre-release expectations or explicitly label them unknown. Require independent review. Any redesign is exploratory for this already-seen case; preserve v1 and test prospectively on unseen events. B5 not started.

## Sources

[1] https://www.sec.gov/Archives/edgar/data/104169/000010416924000170/earningsreleasefy25q3.htm