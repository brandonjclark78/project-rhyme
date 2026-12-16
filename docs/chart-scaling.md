# Does scaling the numbers like a chart change the result?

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
