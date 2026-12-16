# Does scaling the numbers like a chart change the result?

**Chart scaling did not improve our numerical search.** Its Sharpe ratio fell from 1.15 to 0.53. The original vision model scored 0.51. That close finish tells us little about whether the two methods find the same charts. Their results varied by year, and the uncertainty is wide.

## Why test this?

Imagine two stocks with the same price pattern. One trades around $10 and the other around $100. If we scale each chart to fill its own frame, their lines can look identical. If we compare prices against one historical average instead, those two stocks can look far apart. The search might change even before we introduce a vision model.

In this experiment, we changed how the numbers were scaled and kept the numerical search fixed. The two vision scores are carried over from the previous experiment for comparison.

| Method | 2001 | 2002 | 2003 | All 143 weeks |
| --- | ---: | ---: | ---: | ---: |
| Historical scaling | 1.06 | 1.64 | 0.84 | 1.15 |
| Chart scaling for prices and volume | 0.29 | 1.41 | −0.10 | 0.53 |
| Change price scaling only | −0.17 | 0.78 | 0.33 | 0.21 |
| Change volume scaling only | 0.33 | 1.92 | 2.41 | 1.27 |
| Original vision model | 0.21 | 0.30 | 1.13 | 0.51 |
| Vision model trained on returns | 0.60 | 1.39 | 0.19 | 0.71 |

These are annualized Sharpe ratios of the equal-weighted difference between the highest and lowest ranked tenths, before costs. Each year had 52, 39 and 52 usable weeks respectively.

## What the differences mean

Changing both scales lowered Sharpe in every year. The overall difference was **−0.62**, with a paired 95% interval from **−2.06 to +0.70**. The interval includes zero, so our primary test is inconclusive. The mean weekly rank correlation also fell, from 0.0446 to 0.0138.

The price-only change lowered Sharpe by 0.94. The volume-only change raised it by 0.13, with a 95% interval from −1.06 to +1.54. The volume result was weaker than historical scaling in 2001. Treat this as a lead to check elsewhere. Picking it as the best method now would reward a choice made after seeing the outcomes.

Against chart-scaled numbers, the original vision model scored 0.03 lower (interval −1.16 to +1.28) and trained vision scored 0.18 higher (−0.80 to +1.17). Neither comparison establishes a visual advantage. We cannot explain the authors' results from these differences. We reused 50 surviving companies, 143 weeks and the same gap in 2002. Scaling also changes how much price and volume influence cosine similarity.

**Decision.** Keep historical scaling as the numerical benchmark. The results do not justify buying additional compute. If we pursue the volume finding, test it on a separate period with the rule fixed in advance.

## Reproduce the checks

[Original plan](https://github.com/brandonjclark78/project-rhyme/blob/a87f11ba33d0b8423f4b5d517348e826cf5c333caba70acb5bdee706038e930c/docs/chart-scaling.md) · [Hosted experiment](https://github.com/brandonjclark78/project-rhyme/actions/runs/49718244931) · [Summary and intervals](../results/chart-scaling/summary.csv) · [Weekly scores](../results/chart-scaling/weeks.csv) · [Forecasts](../results/chart-scaling/forecasts.csv)

The hosted run reproduced all 7,503 baseline forecasts before testing the three alternatives. Each search was checked again with future prices hidden. An independent calculation from the stored forecasts verified 858 weekly spreads and correlations, 24 summary rows and the paired intervals. The run used standard public CPU resources and cost $0.

From the repository root, use Python 3.12 and NumPy 2.2.6 to run `python -m experiments.check_scaling`. This verifies the tables from the committed forecasts without downloading prices. For a full search, use the **Chart scaling comparison** workflow or install its [dependencies](../.github/workflows/chart-scaling.yml) and run `python -m experiments.chart_scaling` in a clean checkout. The full run replaces the three output tables.

## Plan before scoring

This independent follow-up reuses the [Table B.5 comparison](numeric-vs-vision.md). We already know how the original methods performed. No new data or model training. This is exploratory.

Keep the same 120 coordinates per example and vary only how we scale their values. Use the same 50 companies, 20 displayed sessions, 19 earlier closes for the moving average, 48,265 eligible charts, cosine search, 1,000 completed historical matches, forecasts, scoring rules and 143 weeks. The forecast values themselves will change. Verify the original numerical search against the committed forecasts before comparing.

| Numerical method | Prices and moving average | Volume |
| --- | --- | --- |
| Historical baseline | 1993–2000 standardization per field | 1993–2000 standardization |
| Chart scaling | One common range in the window | Divide by the window maximum |
| Price change only | One common range in the window | 1993–2000 standardization |
| Volume change only | 1993–2000 standardization per field | Divide by the window maximum |

Follow our renderer before pixel rounding. Divide prices by the first displayed close and use the low or moving average minimum, whichever is lower, as zero. Use the high or moving average maximum, whichever is higher, as one. Keep the renderer's minimum denominator. Give all four vectors unit length. Scaling changes the origin and relative influence of the fields as well as the reference period. This does not reproduce colors, pixel geometry or the learned vision features.

Primary comparison is chart-scaled numerical Sharpe minus historical numerical Sharpe. Use equal-weighted top-minus-bottom tenths before costs and the same annualization as PR 20. Recalculate both Sharpes on 10,000 paired circular four-week block samples of the retained dates, seed 42. A middle 95% interval wholly above or below zero supports a positive or negative change here. Including zero is inconclusive.

Show each year and the weekly mean rank correlation. Report the single changes as diagnostics, plus original and trained vision minus chart-scaled numbers. No selection among variants. The extra comparisons cannot establish which transformation explains the authors' results. Use standard public CPU runners only. Estimated additional cost $0.
