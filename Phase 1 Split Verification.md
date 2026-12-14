# Phase 1 — Live split normalization check

Verified with live Alpaca SIP historical data. NVIDIA announced a 10-for-1 split with split-adjusted trading starting June 10, 2024: https://nvidianews.nvidia.com/news/nvidia-announces-financial-results-for-first-quarter-fiscal-2025

| NVDA session (ET) | Prior raw close | Prior close on current share basis | Strictly pre-open midpoint | Unadjusted gap | Normalized gap |
|---|---:|---:|---:|---:|---:|
| June 10, 2024 (split) | $1,208.88 | $120.89 | $120.355 | −90.04% | −0.44% |
| June 11, 2024 (control) | $121.79 | $121.79 | $121.77 | −0.016% | −0.016% |

Used the development baseline’s formula: divide the current premarket split-adjusted/raw five-minute close ratio by the prior daily split-adjusted/raw close ratio. The inferred ratios were 9.99983456 (within 0.01% of 10; provider prices are rounded) and 1.0. Applied the existing `gap_baseline.measure` function to the resulting ratio and historical midpoint. Both expected ratios passed the tolerance check. This verifies one forward split and one adjacent no-split control, not every corporate action or full point-in-time input availability.

The Dec 14–18 coverage holdout was not used. Backfill and Model A training remain gated on that audit (450/500 usable stock-days).
