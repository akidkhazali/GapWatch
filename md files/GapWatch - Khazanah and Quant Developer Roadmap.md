# GapWatch | Khazanah Investments and Quant Developer roadmap

**Owner:** Akid · **Plan dated:** 25 December 2026 · **Status:** Proposed work, not a record of completed features.

**Start here:** Apply before the deadline. Then build one demonstration that answers a question an investor would actually ask: *Management cut its guidance. Does that change what I think this company is worth?*

Keep GapWatch useful to everyday investors. Before the US open, a holder should see what changed overnight, why it matters and what remains uncertain without reading every filing. Let a curious reader inspect the evidence, assumptions and engineering behind that short answer.

For a portfolio, describe the direction as **GapWatch — an event-driven investment research platform**. For Khazanah, lead with the decision and financial reasoning. For a Quant Developer interview, replay the same decision from timestamped inputs and show how the software handles errors.

## Starting point and boundaries

The [21 December progress note](21DecPhase1Progress.md) reports an offline SEC pipeline and a news-only ridge model using filing count and recency. On 991 development stock-days, only 33 had qualifying filings. Mean squared error was 0.42% worse than predicting the training mean. This is a documented development result, not an independently reproduced result or a test of news added to price. The formal holdout remained unopened at that point.

Saved Walmart and GM extracts worked; the parser missed a Flowserve update. Live collection and raw exhibit parsing were unverified. Keep that failure as a regression case. Do not present a saved replay as a live feed, an unavailable filing as no news, or price coverage as accuracy.

This plan supplements the existing Phase 1 protocol. It does not change the target, roster, cutoffs, data permissions or holdout rules. A recruiting deadline is not a reason to open the holdout early.

## Delivery calendar

| When | Work in priority order | Evidence to show |
|---|---|---|
| Before 31 December 2026 | Submit the KGTP application first. Reconcile the README with the latest notes, draw the data flow, capture real screenshots and write a short research summary. Practise basic valuation. | Application confirmation, accurate README, one chart and a source-linked example |
| January–February 2027 | Build one company model and memo. Run the comparative experiment only when eligible. Develop the separate event study, rehearse the demo and defend assumptions aloud. | Reconciled workbook, memo, research results or explicit blockers, recorded walkthrough |
| Longer term | Profile the engine, study probability, statistics, time series, market microstructure and modern C++. Add deployment monitoring and portfolio risk or optimisation when justified. | Reproducible benchmark, tested release and user feedback |

The [official 2027 KGTP posting](https://career.khazanah.com.my/job/Kuala-Lumpur-2027-Khazanah-Graduate-Trainee-Programme-(KGTP)-Malaysia/61277744/) lists **31 December 2026** as the application deadline. Investments duties include company research, financial projections, valuation, returns analysis and investment papers. The milestones above are personal targets, not programme requirements.

## Seven improvements

### 1. Connect earnings guidance to valuation

**First build:** One issuer, one historical revision, two comparable guidance statements. Choose an issuer with both original documents available.

- [ ] Capture the source passage, publication timestamp, period, metric, units, currency, accounting basis and guidance range for each statement. Flag incomparable periods or missing evidence for manual review.
- [ ] Show the previous and revised assumptions side by side. Separate what management said from what the analyst inferred. Require approval before changing the forecast.
- [ ] Trace the change through revenue, margins, operating profit, taxes, capital expenditure, working capital and free cash flow. Explain any EPS change separately.
- [ ] Discount unlevered free cash flows at a justified weighted average cost of capital. Show terminal growth, enterprise value, net debt, other claims and diluted shares in the bridge to value per share. Reject perpetual growth at or above the discount rate.
- [ ] Cross-check against relevant peer multiples. Explain peer choice, valuation date and why the methods differ. Add bear, base and bull cases and a discount-rate versus growth sensitivity table.
- [ ] Build matching Excel and Python versions. Reconcile intermediate cash flows and final per-share values against a declared rounding tolerance, not just the headline result.

**Done when:** A reviewer can change one assumption, see both implementations agree and identify what would reverse the conclusion. A gap between the market move and model revision triggers review, not an automatic trade.

### 2. Test two different financial questions

**A. Existing Phase 1: Does news add information beyond price and volume?**

- [ ] Compare price-only, news-only and combined models with simple baselines on identical eligible stock-days. The incremental comparison is combined versus price-only.
- [ ] Use chronological splits and only information available at the decision cutoff. Verify historical membership, ticker changes, corporate actions, quote freshness, benchmark timing and filing coverage. Keep provisional mappings explicit.
- [ ] Compare count and recency against richer features such as event type and verified guidance changes. Remove one feature group at a time to identify what drives improvement. Evaluate extraction errors separately from return prediction.
- [ ] Report denominators, missingness, abstentions, paired uncertainty by session and failure cases. Where evaluating trading outcomes, separate gross results from spread and cost estimates on matched rows. Freeze settings before eligible formal evaluation.

**B. Separate event study: How quickly does the market absorb disclosures?**

- [ ] Begin with guidance cuts versus raises. Later consider earnings surprises, departures, acquisitions, repurchases, dividends and restructurings. Call an announcement a surprise only if a dated prior expectation exists.
- [ ] Specify the primary hypothesis, expected-return model, estimation window, event clock, overlapping-event handling and exclusion rules before inspecting outcomes. Use separate authorised data, not reserved Phase 1 outcomes.
- [ ] Measure immediate premarket reaction where observable, first 30 minutes, close, 5 sessions and 20 sessions. Use exchange sessions and align announcements to the first eligible trading period.
- [ ] Calculate abnormal return as observed minus expected return. Sum over the event window for cumulative abnormal return and average across comparable events. Plot uncertainty, sample sizes, volume and volatility changes.
- [ ] Account for shared dates, repeat issuers and multiple comparisons. Label size effects and other unplanned findings exploratory. Discuss market efficiency, post-earnings drift and alternative explanations without claiming causation.

**Done when:** A reader can distinguish a market reaction from a usable forecast and reproduce the primary comparison, including a negative result.

### 3. Model valuation and portfolio uncertainty

- [ ] Start with the reconciled deterministic model. Justify distributions and dependencies for growth, margins, capital spending, cost of capital, terminal growth and FX where relevant.
- [ ] Run seeded Monte Carlo simulations. Document invalid draws, economic bounds and whether percentiles stabilise as the sample grows. Test that fixed inputs reproduce the deterministic case.
- [ ] Plot valuation percentiles, sensitivity to major assumptions and downside under stress. Explain that these are conditional model outputs, not guaranteed market probabilities.
- [ ] Apply the scenarios to an illustrative portfolio with stated weights, currency and shared risk factors. Show which holdings contribute most to losses. Keep valuation changes separate from realised portfolio returns.

**Done when:** You can explain the biggest driver of downside and how a different assumption would change the distribution.

### 4. Write a Malaysian investment case

**Proposed question:** Under what conditions would Malaysian data-centre expansion create shareholder value for Tenaga Nasional Berhad (TNB)? Keep the US research pipeline intact. This is a separate application of the analytical approach, not evidence that a US signal transfers to Malaysia.

- [ ] Use dated annual reports, regulatory decisions, investor releases and industry evidence. Record source pages, units and an as-of share price. Distinguish announced capacity from connected load and actual utilisation.
- [ ] Translate connection timing, utilisation and demand into network investment, financing needs and cash flows. Verify applicable allowed returns, tariff treatment, cost recovery and timing. Do not assume more demand automatically raises shareholder returns.
- [ ] Compare slow, base and accelerated expansion. Stress delayed connections, cost overruns and slower recovery. Compare expected returns on incremental capital with financing costs.
- [ ] Reverse-engineer what the share price appears to assume. State the thesis, strongest counterargument, catalysts, downside and evidence that would invalidate it. Use YTL Power, Gamuda or Telekom Malaysia as sector context only where comparable.
- [ ] Prepare the workbook, sensitivity exhibit, investment memo and short committee presentation. Explain both national infrastructure benefits and shareholder economics without treating them as identical.

**Done when:** You can defend a recommendation or a decision to wait, identify the key uncertainty and name the next disclosure that could change your view.

### 5. Make quantitative engineering visible

- [ ] Diagram the path from market data and filings through security mapping, validation, storage, feature generation, models, API and briefing. Mark manual steps and offline dependencies.
- [ ] Version datasets, model settings and outputs. Provide a reproducible offline example using redistributable fixtures. Keep private data and credentials outside the public repository.
- [ ] Test missing feeds, stale quotes, conflicting units, ticker changes, stock splits, late filings and unsupported documents. Add continuous integration, database schema documentation, logging, monitoring and a deployment checklist.
- [ ] Profile a real workload first. For a bottleneck such as Monte Carlo valuation, compare plain Python, NumPy and then Numba or C++ if justified. Parallelise only if measured benefits warrant it.
- [ ] Hold inputs, draws, precision and required outputs constant. Report hardware, versions, warm-up, repeated timings, peak memory, throughput, scaling and numerical error. Include failed or inconclusive optimisations.

**Done when:** Another developer can reproduce a result, diagnose a deliberately missing input and verify that a faster implementation delivers equivalent work.

### 6. Build a dashboard that supports a decision

| Screen | What the user should see |
|---|---|
| Morning Brief | What changed for my holdings, what deserves review and what is unknown. Show freshness and distinguish no news from no coverage. |
| Event Explorer | Source passage, previous disclosure, timestamps, market-adjusted reaction and comparable historical events. |
| Valuation Lab | Editable assumptions, scenario ranges, sensitivity and a visible bridge from prior to revised value. |
| Portfolio Exposure | Holding weights, shared exposures, scenario losses and concentration. |
| Research Scoreboard | Dated calls, abstentions, baselines, errors, coverage and development versus formal or prospective results. |

- [ ] Default to a plain-language brief. Put details behind each conclusion rather than requiring a chat prompt. Label historical replay, delayed data and live observations distinctly.
- [ ] Keep an append-only record of prospective calls and later outcomes. Retain misses and corrections. Withhold predictive flags if incremental evidence is insufficient.
- [ ] Ask real users to identify a material event, find its source and explain the uncertainty. Record time, mistakes and design changes. Retest the same tasks.

**Done when:** A new user can explain the main message in 30 seconds and a technical reviewer can trace it back to source data.

### 7. Publish two documents for different readers

**Research paper — 10–15 pages:** *Do Corporate Disclosures Contain Incremental Information Beyond Premarket Prices and Volume? A Point-in-Time Study of US Equities.*

- [ ] Include abstract, motivation, literature, hypotheses, dataset construction, methods, experimental design, results, robustness tests, limitations and conclusion. Include a sample-selection table, paired comparisons, uncertainty and failed experiments. Link reproducible code and distinguish development from formal evidence.

**Investment committee memo — 3–5 pages:** *Malaysia’s Data Centre Expansion: Evaluating the Investment Implications for Tenaga Nasional Berhad.*

- [ ] Lead with the recommendation, as-of date and strongest objection. Cover thesis, industry outlook, projections, valuation range, expected returns, catalysts, downside and conditions that invalidate the thesis. Link the workbook and source pages.

**Done when:** The memo stands alone for an investment reader and the paper lets a technical reviewer challenge the method.

## Five-minute interview demonstration

| Time | Show |
|---|---|
| 0:00–0:45 | Open one historical disclosure. State what the investor knew at the time. Highlight the changed guidance and prior wording. |
| 0:45–1:30 | Show market and benchmark reactions, then comparable events. Keep later outcomes hidden until the replay advances. |
| 1:30–2:45 | Review the forecast changes. Trace one input into cash flow and valuation. Change a key assumption live. |
| 2:45–3:30 | Show the valuation distribution and impact on an illustrative portfolio. Explain one reason the conclusion could be wrong. |
| 3:30–4:15 | Open a one-page source-linked briefing. State what deserves attention and what evidence is missing. |
| 4:15–5:00 | Show the scoreboard, a failed experiment and an example where the system withheld a conclusion. |

Use a reliable saved replay if necessary. Never imply the US filing example and Malaysian investment memo describe the same company. If a feature is unfinished, show the verified portion and label the remaining work.

**Interview opening:** “I built GapWatch to investigate whether corporate disclosures tell investors anything that prices and volume haven’t already captured. My first filing-count model didn’t beat a simple baseline on the development split. That made me ask what actually changed in the business, and how I could show an investor the evidence behind the answer.”

## Scope and release checklist

Suggested effort split: quantitative research 30%, fundamental analysis 25%, engineering 20%, presentation 15%, documentation and communication 10%.

Defer autonomous trading, brokerage connections, multi-agent systems, reinforcement learning, broad social sentiment, crypto, mobile apps, complex chat interfaces, training a new LLM, unnecessary microservices and extra models without a testable purpose. If time is short, cut breadth before cutting evidence.

- [ ] Working research application with one complete, source-linked replay.
- [ ] Quantitative research paper with honest benchmarks and limitations.
- [ ] Excel valuation workbook reconciled to Python.
- [ ] Malaysian investment committee memo and supporting presentation.
- [ ] Five-minute recorded demonstration linked from the README.

**Final review:** For every résumé claim, point to a working example, dated result or document. Describe plans as plans. Lead with investment judgment for Khazanah and reproducibility, correctness and performance for Quant Developer roles.
