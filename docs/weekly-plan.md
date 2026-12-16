# Does training improve weekly forecasts?

**Proposed before scoring.** Use free public CPU runners. The [three-date replay](dated-forecasts.md) led on average because of November. We want to know whether that advantage persists across roughly 156 weeks. This proposal does not launch a run.

## Why these dates

The training period ends in 1999. We have already explored 2000, so use it only to start the search library. Score 2001–2003, the first three years of the paper's evaluation period. We found no prior forecast scores for these years in our project records. This is a new scoring window for this project, not evidence that every historical input was unknown. Earlier experiments included 2005–2008, 2009–2011, 2012 and 2014–2016.

## Choices to review before running

- Keep the [same 50 tickers](../experiments/holdout.py), with no replacements. The list favors companies that survived. It cannot represent the full historical US market. Use the same public archive, adjusted prices and chart renderer. Pin the input hashes and the exchange calendar. Include 39 sessions of price history for the first charts and five sessions into 2004 for final outcomes. Never compress gaps in the session calendar.
- Repeat the [monthly training](monthly.md) unchanged. Use the original DINOv2-S model, the real-return model and three within-date shuffles (101, 202, 303). Keep the same model revision, seed, order, optimizer and one pass. Save each trained checkpoint temporarily and verify its validation outputs before using it. No tuning on 2001–2003.
- Restore the [earlier daily library and 1,000 matches](twenty-stocks.md). The three-date check used ten because its first library contained only 50 examples. Here we expect roughly 12,000 before scoring begins. The change makes the earlier score unsuitable as a direct benchmark. Compare models on identical inputs within this test.
- After the last NYSE close of each Friday-ending week in 2001–2003, rank stocks on their next five-session return. Use the final actual session in holiday weeks. Include charts only from earlier sessions starting in 2000 whose five-session outcomes are complete by that close. Keep same-stock matches. Sort by descending cosine similarity, then date and ticker. Average the 1,000 realized historical returns even for shuffled models. Also rank by negative trailing five-session return as a simple reversal baseline.
- Determine query eligibility from information available at that close. Log exclusions. A chart needs 39 valid closing prices and 20 valid price and positive volume bars as in the monthly test. Forecast before joining outcomes. If a price is missing during the outcome window, retain the forecast, flag the missing outcome and omit that stock from every model's score that week. Report missingness and possible bias. Keep weeks with at least 40 common scored stocks, 1,000 completed candidates and defined correlations for all methods. Publish excluded weeks and reasons. If fewer than 140 weeks remain, classify coverage as insufficient. Do not substitute other years.
- Verify all models used the same dated inputs. Check that masking future returns leaves forecasts unchanged, independently recompute the rankings and audit the match cutoffs. Keep weekly scores, counts, hashes and dated example matches. Keep all forecast rows for verification without committing model weights or bulk price files.

## How to judge the result

Use weekly Spearman rank correlation, with average ranks for ties. Weight weeks equally. The primary comparison is real training minus the original model on each week. Report the average difference and its middle 95% interval from 10,000 circular four-week block resamples of the paired weekly rows, using NumPy default_rng(42). Resample consecutive rows with wraparound and trim to the original length. Adjacent five-session windows can overlap. Report yearly results and repeat excluding each year in turn to show dependence on one year.

Use those same draws to compare real training with the weekly mean of the three shuffles and with reversal. Show each shuffle separately. These are checks on the explanation, not extra chances to declare success.

A positive primary interval entirely above zero would support an improvement over the original model in this sample. An interval entirely below zero would challenge it. An interval crossing or touching zero is inconclusive. If the advantage over shuffles is unclear, we cannot credit the real labels confidently. Report whether reversal is competitive before recommending more investment. No Sharpe ratio, trading claim or numerical reproduction of the paper follows from this small ranking test.

## Compute and cost

The monthly artifact has validation vectors but no model weights. Rebuilding the four trained models is included. Run one job per model, including a fifth job for the original. Stream images in batches and save 384-value vectors in 32-bit precision. Keep the full vectors temporarily for the audit. A four-hour timeout per job leaves room for slower runners. If a job fails, inspect it before retrying. No paid fallback.

| Estimate | Basis |
| --- | --- |
| 50,400 daily charts | 50 names × four years × 252 sessions for planning. Actual coverage will differ. |
| 252,000 chart encodings | Five models per chart |
| 73.5 minutes to retrain | Sum of four [observed monthly training times](../results/monthly-runs.json) |
| 273 minutes to encode | [Earlier run](../RESEARCH_LOG.md) took 1,261 worker seconds for 19,400 charts including rendering |
| 369 MiB of vectors | Excludes prices, checkpoints, software and audit files |
| About 2 minutes for search alone | Synthetic local test took 0.142 seconds per 50 queries against 31,500 vectors × 156 weeks × five models. Excludes joins, checks and file operations. |

**Recommended, $0.** Standard public [GitHub Actions runners](https://docs.github.com/en/actions/concepts/billing-and-usage) are free. The [hosted job limit](https://docs.github.com/en/actions/reference/limits) is six hours. Training and encoding add up to 5.78 worker-hours. With five simultaneous jobs the longest is about 73 minutes at past speeds. Allow 1.5–3 hours elapsed for setup, speed variation and checks, plus any queue time. Lower concurrency increases elapsed time. Use standard runners only and stop if the repository becomes private.

**Optional paid comparison.** [Modal rates](https://modal.com/pricing) checked December 15, 2026 give $0.6983 per hour for one T4, two physical CPU cores and 8 GiB of memory combined. One to four billed hours would cost about $0.70–$2.79 before credits, storage or transfer. This is a usage scenario, not a measured GPU runtime. Changing hardware adds a numerical reproducibility check and another environment to manage. It does not improve the sample. No expense approved or incurred.

Recalculate estimates from the repository root with Python 3.12. The optional benchmark requires NumPy and uses random vectors only.

```bash
python -m experiments.weekly_budget
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m experiments.weekly_budget --benchmark
```
