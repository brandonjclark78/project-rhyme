# Research journal

## Project definition · December 14, 2026

Brandon chose this paper because visual search is an interesting way to use historical data and because he wants to see how closely an independent researcher can reproduce the work on a modest budget.

AI helped interpret the paper and propose a research plan. Brandon narrowed the scope to one study and chose to compare numerical and visual search only after the reproduction. He also asked to track the time spent learning an unfamiliar field.

**An example to verify.** An early AI review flagged a difference between the weekly returns in Appendix D.3 and the annual figures in Table 4. The combined spread appears to agree. Check how each side was calculated, including any adjustments and sample differences, before calling this an error. If the paper doesn't resolve it, add it to the questions for the authors.

No experiments have been run for this entry. Planning time was not tracked. No project purchases recorded. The initial amount available is $100, subject to individual approval.

## First data review · December 14, 2026

[Data feasibility and initial reproduction checks](docs/data-feasibility.md) compares the paper with four possible sources. AI checked the paper and provider descriptions. The first free candidate stops in 2017. The other Kaggle listing has an unknown license, a detail missing from the initial suggestions. Neither has been validated against actual files.

Next, audit the free candidate and look for a way to run the original method with licensed data. No substitution approved. No purchases or outreach. Human effort and time savings remain unmeasured.

## Follow-up on access and cost · December 14, 2026

The original review missed QuantConnect's free hosted history and the paper's own eight-year search in Appendix B.2. Together they suggest a better test than relying on a dataset ending in 2017. A proposed 2007–2025 run changes the dates and data source. It still requires approval, a model-loading test and confirmation of eligible stocks. The public demo needs separate data.

No individual CRSP price verified. No vendor contacted or expenses incurred. No runtime, human effort or savings measurements yet.

## First visual search · December 14, 2026

Can a free hosted CPU run the pretrained model and return dated matches? **Yes, on this small fixture.** [GitHub Actions run 2](https://github.com/brandonjclark78/project-rhyme/actions/runs/49433174388) rendered and encoded 997 candidates and one query in 87.14 seconds. This excludes setup and model download. The first workflow failed during checkout. Selecting the same-repository branch explicitly resolved that problem.

- Input: Matplotlib 3.10.8, goog.npz, 1,047 observations. SHA-256 `400917cf30e6b664f7b0da93d7c745860d3aa9008da8b7f160d2dd12e6a318b1`.
- Runtime: PyTorch 2.8.0 CPU, Transformers 4.57.3, facebook/dinov2-small revision `ed25f3a31f01632728cabb09d1542f84ab7b0056`. No training. [Notebook at the tested revision](https://github.com/brandonjclark78/project-rhyme/blob/631daaf33aa67ef39851972f1d50e3c00f18c051fa6042c281e93d54a2541754/notebooks/01_visual_search.ipynb).
- Query: October 3, 2008. Latest eligible chart ended September 26. The ten closest matches averaged +1.20% over their following five observations. The query stock moved −14.19% through October 10.
- Cross-check: a separate calculation from the same sample confirmed each of the ten outcome dates and rounded returns. The unrounded mean was +1.2048%. The model embeddings were not independently recomputed.
- Surprise: August 24, 25, 28 and 29 of 2006 all appear in the ten matches. Consecutive charts share 19 of 20 bars. A useful future check would count distinct episodes and compare against the unchanged baseline before drawing conclusions about repeated patterns.
- Limits: one company, one query, ten matches, observed rows as sessions and approximate chart rendering. The paper ranks many stocks against one another. This example cannot test that claim. No Colab or QuantConnect runtime was tested.

AI wrote the notebook and workflow, diagnosed checkout and checked the arithmetic. Human review time and time saved are unmeasured. $0 spent on the standard public runner. No outreach.

## Weekly visual check · December 14, 2026

[CPU run and audit rows](https://github.com/brandonjclark78/project-rhyme/actions/runs/49434405231) · [Notebook as tested](https://github.com/brandonjclark78/project-rhyme/blob/b33153e730f0e212cc96a475a8712b85c5a632e1d54cb8743d4d1c7acc9f54dd/notebooks/01_visual_search.ipynb)

Does picking ten look-alikes beat averaging all known five-session changes? For this single Google stock history, the simpler average did better. The workflow used the same sample and frozen model as the first example. Rendering and encoding took 72.1 seconds, excluding setup. The rules are recorded before the weekly code in the notebook.

| Measure | Ten closest charts | All eligible charts |
| --- | ---: | ---: |
| Average absolute error in percentage points | 4.2856 | 3.8088 |
| Correct direction | 101 of 185 | 106 of 185 |
| Smaller absolute error | 76 of 185 | 109 of 185 |

The queries span March 18, 2005 to September 26, 2008. Each has at least 100 eligible charts. The October 3 demo query was excluded. A separate calculation grouped dates by ISO week and recomputed outcomes from the logged row indices. It confirmed eligibility, both error averages, direction counts and overlap counts. It did not independently recreate the embeddings.

### Why the number of matches may be misleading

All 185 queries returned at least two charts sharing a displayed day. On its own, that's unsurprising. Even ten random distinct dates would give about 177 queries with such overlap. A stronger clue emerged after looking at the results. **175 searches included consecutive end dates**, compared with about 37 expected from uniform random selection. Two consecutive charts share 19 displayed days and four of their five outcome days.

To check the counts, sort each AUDIT row's ten indices and take the smallest gap. For a gap of at most g rows and n eligible dates, the random probability is 1 − C(n − 9g, 10) / C(n, 10), with impossible combinations counted as zero. C counts unordered choices. Sum over the queries using n = query row − 42 and g = 1 or 19. This is a descriptive comparison added after the run. It does not explain the error gap.

Thirty-one adjacent pairs of weekly targets share observations. These are dependent observations from one stock. The paper tests relative rankings across companies. This check cannot establish whether the paper's main result holds.

Possible follow-up for review: keep the original search untouched and compare it against a second search that requires distinct five-session outcome windows. No change to the study design has been adopted.

AI assisted with implementation, workflow execution and arithmetic checks. No human time or savings estimate recorded. $0 spent. No outreach.

## Independent experiment · How much does spacing matter? · December 14, 2026

[Hosted run with selected dates as row indices](https://github.com/brandonjclark78/project-rhyme/actions/runs/49435650513) · [Notebook and rules as run](https://github.com/brandonjclark78/project-rhyme/blob/c16c2e7e1a0b94d1207003951ef057c5ca1c28326071e88678b4cc74a5f8a00e/notebooks/01_visual_search.ipynb)

**Five-session spacing helped in this sample. The simple average still had the smallest error.** This is a follow-up prompted by the earlier results on the same Google stock history. We did not change the reproduction or use fresh test data.

We kept the original nearest match and moved down the similarity ranking, skipping dates too close to any match already selected. Five sessions separates the five daily returns following each match. Twenty sessions separates the visible chart bars. Neither makes the matches independent.

The original and five-session rules found ten matches on all 185 queries. The twenty-session rule filled ten places on 157. The comparison below uses those same 157 weeks for every row, spanning September 9, 2005 to September 26, 2008 with gaps. The 28 excluded weeks had fewer than ten matches under this selection procedure.

| Estimate | Mean absolute error (percentage points) | Right direction | Weeks with smaller error than A |
| --- | ---: | ---: | ---: |
| A · Original | 4.36971 | 80/157 | — |
| B · Five-session gap | 4.10510 | 84/157 | 84 |
| C · Twenty-session gap | 4.26792 | 82/157 | 77 |
| Average of all eligible outcomes | 3.84222 | 86/157 | 95 |

B reduced error by 0.26461 percentage points (6.1% relative to A). C reduced it by 0.10179 points (2.3%). In 5,000 resamples using 13-week blocks, the middle 95% of error differences versus A ranged from −0.586 to +0.015 points for B and −0.577 to +0.348 for C. Both include zero. The observed improvements could be specific to this history. As an additional check after the run, B also had lower error across all 185 weeks (4.081 vs 4.286 for A).

A separate calculation checked every selected row against the outcome cutoff and minimum gap, reproduced the errors, direction counts and resampling ranges, and matched all 185 original lists to the prior run. It used the same data and logged selections. It did not independently re-encode the images.

Keep the original rule for reproduction. Consider testing five-session spacing on unseen companies and dates as a separate experiment. The paper ranks stocks against each other, which this test cannot assess.

Brandon approved the follow-up. AI implemented and checked it. The CPU runner rendered and encoded the charts in 69.86 seconds, excluding setup. Human hours and savings unmeasured. $0 spent. No outreach.

## First four-stock ranking · 2012 pilot

[Notebook](notebooks/02_cross_section.ipynb) · [52 weekly observations](results/four-stock-2012.csv) · [Hosted run](https://github.com/brandonjclark78/project-rhyme/actions/runs/49459829591)

The highest-ranked stock beat the lowest-ranked stock in **34 of 52 weeks**. The gap averaged **0.936 percentage points** over the next five observed sessions. That is a relative difference between two stocks. Neither the sign of the top stock's return nor the profit from a trade follows from this number.

| Ranking rule | Mean gap (pp) | Median gap (pp) | Positive weeks | Mean rank correlation |
| --- | ---: | ---: | ---: | ---: |
| DINOv2-S visual matches | +0.936 | +0.800 | 34 | +0.154 |
| Rank the prior five sessions' losers first | −0.063 | +0.248 | 28 | +0.019 |

The visual rule beat the reversal rule in 27 weeks, lost in 24 and tied once. The average paired advantage was 0.999 percentage points. Dropping the single best week for vision left a mean visual gap of 0.762 points.

### What we ran

We used the [Bokeh stock sample](https://docs.bokeh.org/en/3.10.2/docs/reference/sampledata.html#stocks), package 2026.3, covering Apple, Google, IBM and Microsoft from July 2010 through January 15, 2013. Four aligned histories had 640 observations each. The last few rows cover the year-end outcome. The input hash printed by the notebook was `6a68b63f13a16b2d490c4397a581cba69dbdf23cc2d7500ac1fe9494497d09cb`.

The frozen encoder produced 2,364 vectors in 186.39 CPU-runner seconds including chart rendering. Each week in 2012 we searched all four stocks together, admitted only charts whose outcomes were known and averaged the closest 1,000 outcomes. About 74.4% of matches came from another company. No spacing filter was applied.

### Checks after seeing the results

A separate calculation used the logged scores and outcomes to reconstruct the rankings, gaps, correlations and matched differences. When one outcome ended on the next query date, its return also matched the negative of the next reversal score. This checks the arithmetic, not independent data or model replication. In the CSV all returns are decimals. For each rule subtract the actual return of the lowest-scored name from that of the highest, then multiply by 100 for percentage points.

- **Company sensitivity.** Excluding each company from final scoring one at a time gave mean visual gaps of 1.016 (Apple excluded), 0.780 (Google), 0.930 (IBM) and 0.197 points (Microsoft). The original four-stock search library stayed fixed. Microsoft was ranked last 19 times.
- **Time sensitivity.** Nine adjacent pairs of target windows overlapped. We resampled the 52 paired weekly gaps in 13 circular blocks of four weeks per draw, 10,000 draws with NumPy default_rng(42). The middle 95% of visual mean gaps ranged from +0.128 to +1.890 points. For the advantage over reversal it ranged from −0.050 to +2.042. This exploratory range includes zero and does not establish a reliable advantage over reversal.

Four surviving companies, one year and a small library cannot reproduce the paper's broad stock rankings. We used adjusted closes, observed sessions and an approximate renderer. We did not form deciles, estimate trading costs or annualize. The next useful test is a broader universe and separate dates with the rules held fixed.

AI wrote and checked the pilot. Human effort and savings are unmeasured. $0 spent on the standard public runner. No outreach.

## Twenty-stock expansion · 2014–2016

[Design and reproduction guide](docs/twenty-stocks.md) · [Weekly observations](results/deciles-weekly.csv) · [Hosted evaluation](https://github.com/brandonjclark78/project-rhyme/actions/runs/49472752834)

**We did not find a reliable advantage over a simple reversal rule.** We used 20 different companies, a new period and two companies per group. The visual model's top two beat its bottom two in 83 of 157 weeks. Reversal ranked recent losers first and produced a larger average gap. The two methods were close in 2014, both had negative gaps in 2015, and reversal led in 2016.

| Period | Weeks | Vision gap | Reversal gap | Vision positive | Mean vision rank correlation |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014 | 52 | +0.445 | +0.444 | 31 | +0.077 |
| 2015 | 53 | −0.355 | −0.146 | 21 | −0.042 |
| 2016 | 52 | +0.224 | +0.532 | 31 | +0.006 |
| Combined | 157 | +0.102 | +0.274 | 83 | +0.013 |

Gaps are mean top-minus-bottom differences over five sessions in percentage points. Vision beat reversal in 77 weeks. The paired difference averaged −0.172 points. In a follow-up check using 13-week blocks, the middle 95% of resampled mean gaps ran from −0.346 to +0.574 for vision and −0.720 to +0.424 for its advantage over reversal. Both ranges include zero.

Removing Visa from final scoring while leaving its charts in the library changed the visual gap to −0.005 points. The other 19 omissions produced positive means up to +0.166. The result is sensitive to which firms are scored. A different year, provider, company list, library size and portfolio construction separate this from the four-stock pilot. We cannot attribute the change to any one factor.

**Checks.** The first download exposed duplicate paths. We changed the reader to verify identical contents before accepting a duplicate. All 20 companies then passed the calendar and input checks without substitution. A separate local calculation on the hosted price panel and vectors verified all 3,140 company outcomes and 157 weekly summaries. Partial selection reproduced the full-sort forecasts to within 1.1 × 10⁻¹⁶. We did not independently regenerate the encoder outputs. The weekly file matched the workflow log.

**Resources.** Ten parallel jobs rendered and encoded 19,400 images in 1,261 combined worker seconds (about 21 minutes summed across workers, excluding setup and scoring). AI assisted with code, troubleshooting and verification. Human effort and savings were not measured. $0 spent. No outreach.

The new data still cannot test the full paper. Keep this as a documented small-sample result. For a next study, prioritize broader historical membership including delisted names, and set the evaluation dates and benchmarks before inspecting outcomes.

## Neighbor counts · Same 20 stocks and 157 weeks

[Results and replication steps](docs/neighbor-counts.md) · [Weekly CSV](results/neighbors-weekly.csv)

We tested whether including too many historical matches weakens the ranking. Of the six agreed counts, 100 had the largest average top-minus-bottom difference (+0.299 percentage points). It was the only count with a positive mean in every year. It beat simple reversal in 78 of 157 weeks. The average advantage over reversal was only +0.025 points. Both paired resampling ranges, against reversal and against 1,000, include zero. Smaller groups did not consistently do better.

AI replayed the original 1,000-match calculation byte for byte, then checked all 18,840 company estimates using a different selection algorithm. The largest absolute discrepancy was below 2 × 10⁻¹⁶. Seven tests passed. Reusing the stored vectors avoided a new model run. Human effort and time saved are unmeasured. $0 spent. No author contact.

Keep 1,000 for reproduction. Treat 100 as an exploratory candidate until tested on fresh data.

## Fifty companies on different dates · Frozen comparison

[Holdout report](docs/holdout.md) · [Weekly results](results/holdout-weekly.csv)

We kept 100 and 1,000 matches fixed and used 50 companies outside the previous pilots. Across 126 eligible weeks in 2009–2011, the average five-session gaps were +0.206 and +0.129 percentage points. Reversal led at +0.856. The 100-match advantage over 1,000 was small, varied by year and was sensitive to the company list. Keep 1,000 for reproduction.

Two input checks stopped before encoding. After separating zero volume from missing prices, we retained the full calendar and skipped invalid charts. One further week lacked outcome prices. The report records every excluded date and the limitations of a survivor sample.

AI assisted with input checks, implementation and a second search from saved vectors. The first verification exposed differences between CPU math kernels. The same stored vectors produced 301 changed estimates but the same overall ordering. All 11 tests passed. The 10 parallel jobs encoded 47,393 charts in 3,335 summed worker seconds, excluding setup and scoring. No paid services or author contact. Human time and savings remain unmeasured.

## What changed when we scaled the numbers like a chart? · December 15, 2026

Imagine two stocks that both climbed 10% last month. One went from $10 to $11. The other went from $100 to $110. On charts that fill the same space, those climbs can look identical. Would a computer searching the numbers see the same resemblance?

That question came up while [checking Appendix B.6](docs/numeric-vs-vision.md) of *When Price Charts Rhyme*. The authors already compared pictures with numbers. Our follow-up asked how much the search changes **before we draw a single pixel**.

We kept the same 50 companies, 143 weeks and 1,000 historical matches per forecast. We changed the way the search measured price and volume. For prices, we used the range visible on each chart, including its moving average. For volume, we divided each day’s trading volume by the busiest day in that window. We tested each change separately and together.

| What changed from the historical baseline | Annualized Sharpe ratio before costs |
| --- | ---: |
| Neither | 1.15 |
| Prices and volume | 0.53 |
| Prices only | 0.21 |
| Volume only | 1.27 |

**Why keep this experiment?** Scaling both fields brought the numerical score close to the original vision model’s 0.51. Similar scores can hide different behavior. In 2003, the chart-scaled numbers scored −0.10 while the vision model scored 1.13. We would have to compare the actual charts each method picked to know how often they agreed.

**Why keep the original benchmark?** The volume-only change looked promising overall, but it fell behind in 2001 and its biggest lead came in 2003. Its estimated advantage was 0.13 Sharpe units, with a 95% interval from −1.06 to +1.54. All three scaling comparisons included zero. We kept the original benchmark and set this question aside.

**What would bring us back?** Choose a period we haven’t scored, lock the volume-only rule before looking at outcomes and repeat the paired comparison against historical scaling. Report every year, including any that go against the idea. That would test whether the apparent benefit travels beyond this sample. We haven’t run that test.

**A separate open question.** Did our choice of 50 surviving companies leave out stocks that are harder to trade, where the authors reported stronger results? The [weekly study](docs/weekly-results.md) establishes the limits of our sample. It cannot tell us whether the companies we left out explain the difference. First compare the paper’s measures of trading difficulty with what our data can actually measure.

[Plan and results](docs/chart-scaling.md) · [All estimates and intervals](results/chart-scaling/summary.csv) · [Experiment code](experiments/chart_scaling.py) · [Independent check](experiments/check_scaling.py) · [Hosted run](https://github.com/brandonjclark78/project-rhyme/actions/runs/49718244931)

Brandon approved the independent follow-up. AI helped implement and check it. A test with identical forecasts caught a table comparison bug before scoring. After the fix, identical forecasts produced zero differences. The public CPU run reproduced all 7,503 baseline forecasts. A separate calculation checked 858 weekly portfolio spreads and rank correlations. No retraining was needed. Estimated and actual additional cost were $0. Human effort and time saved were not measured.

## Broader data access review · December 18, 2026

The [archive audit](docs/archive-coverage.md) found that the selected 50 companies rarely entered the least liquid fifth of the available history. The archive itself supplied only 321–357 usable names per date. We reviewed alternatives before running more experiments.

[Data-source decision and access test](docs/data-source-decision.md) compares QuantConnect, Sharadar, Norgate and licensed CRSP access. QuantConnect is the first free hosted candidate, with data-export restrictions and account access still to verify. Sharadar's $39 full-history month fits the budget but does not establish permission for this career showcase or indefinite data retention. Neither begins early enough for the paper's original training period. Norgate's relevant package exceeds budget.

The earlier review already identified these routes. This update resolves their implications for the now-built pipeline and records contradictory free-research descriptions on QuantConnect's pages. No replacement data was tested, no provider contacted and no subscription purchased. Additional and cumulative spending remain $0. Human effort and savings were not measured.

## Consolidated findings and confirmed access gate · December 19, 2026

[Current status and evidence](STATUS.md) brings the completed experiments together. The largest matched comparison spans 143 weeks and 50 selected surviving companies. We did not establish a visual advantage over numerical retrieval or a benefit from real-return training. The data coverage audit limits how broadly we can interpret those findings.

PRs 25, 26 and 27 are merged. Brandon opened a QuantConnect account, project and notebook, but free notebook execution returned REF #IdVrfy01 requiring a billing card or verified identity. No successful kernel execution, data request or encoder batch is recorded. This is distinct from the agent environment's terminal-access restriction.

We updated the access documentation using the observed error rather than treating published free-tier descriptions as demonstrated access. Grant and author outreach remain on hold. No purchases or new forecast runs. Cumulative recorded spending remains $0. This status report adds no new scientific evidence.

## How to record future work

For each significant decision or experiment, record the date, question, paper reference, code version, inputs, expected result, actual result and evidence someone else can check. Note who checked it, what AI contributed, any mistakes or corrections, remaining uncertainty and the next decision.

| Effort or cost | What to record |
| --- | --- |
| Human time | Learning, design, coding, testing, review and corrections in separate categories |
| Compute | Platform, hardware, elapsed runtime and any free credits used |
| Spending | Estimate, approval, actual charge, cumulative spending and remaining budget |
| Estimated AI time savings | A range for the same task without AI, why that range is plausible, and confidence in it |

Estimate unassisted effort before starting when possible. For learning time, name the material or skills that would have required study. Subtract all measured hands-on time, including checking and fixing AI output, from the estimated unassisted range. Allow negative savings. Leave the estimate blank when there is no credible basis. Keep these estimates separate from measured results.

Record surprises with a proposed follow-up, likely value, cost and Brandon's decision. Preserve unsuccessful tests and corrections alongside successful ones.
