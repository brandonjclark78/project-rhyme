# Historical forecast check

Use the saved [monthly experiment](monthly.md) vectors for the original model, real training and all three shuffles. These are previously examined validation dates. This is an exploratory timing check. We reserve later dates for a separate test.

## What happened

The model trained on real returns led on average, but its lead depended on November. Without November, its mean score was 0.073 against 0.106 for the average shuffle. Treat this as a reason to test more dates. We have no reliable estimate of forecasting skill yet.

Each score measures how closely the predicted order of stocks matched their order by actual five-session return. A score of 1 means the orders agree exactly, 0 means no rank correlation and −1 means the order is reversed. These numbers are neither returns nor percentages.

| Model | May 15 | Aug 15 | Nov 15 | Mean |
| --- | ---: | ---: | ---: | ---: |
| Original | 0.013 | 0.075 | 0.267 | 0.118 |
| Real returns | 0.095 | 0.051 | 0.495 | 0.214 |
| Shuffle 101 | 0.241 | 0.033 | 0.158 | 0.144 |
| Shuffle 202 | 0.177 | −0.036 | 0.238 | 0.126 |
| Shuffle 303 | 0.224 | −0.006 | 0.037 | 0.085 |

[Scores](../results/dated-scores.csv) · [Every forecast and its ten dated matches](../results/dated-forecasts.csv) · [Outcome lookup](../results/dated-outcomes.csv)

There were 148 stock forecasts per model but only three dates. The library grew from 50 to 100 to 150 charts, so the strongest date also had the most history. The original sample required available future prices to calculate outcomes. Restricting matches by date does not remove that selection issue or the risk of bias from choosing surviving stocks. No trading performance is implied.

## [Plan recorded before scoring](https://github.com/brandonjclark78/project-rhyme/blob/8902d0f02c153c8aba002da315893006399a244c3c698ae9846e9e967a06b804/docs/dated-forecasts.md)

- Use February 2000 to start the library. Score May, August and November 2000 after the close. Require both an earlier chart and an outcome ending on or before the query date. Keep earlier examples from the same stock.
- Select ten matches by cosine similarity, breaking ties in sample order. Use the same count as the monthly diagnostic because the first library has only 50 charts. Average their actual five-session returns, including for models trained with scrambled labels.
- Measure how closely predicted and actual returns rank stocks on each date using Spearman correlation with average ranks for ties. Positive means better predicted stocks tended to finish higher. Average the three correlations equally. Compare real training with the original model and each shuffle. Report all dates and avoid picking the best setting.
- Save the forecasts and dated matches. Test that changing future outcomes cannot change earlier predictions. No portfolio, trading costs or Sharpe calculation in this check.

## Verify the results

From the repository root, use Python 3.12 or newer for a quick check with no downloads or model training.

```bash
python -m experiments.check_dated
```

This checks the timing and uniqueness of 7,400 matches, rebuilds 740 forecasts and verifies all 15 correlations from the committed files. It cannot verify the visual selection without the vectors. In the original run, masking every return ending after each forecast date left all predictions unchanged.

To repeat visual retrieval, extract the [monthly run](https://github.com/brandonjclark78/project-rhyme/actions/runs/49646282872) artifact into `work/monthly` while available. Otherwise regenerate it with the [monthly instructions](monthly.md) and use `work/alignment` as the root. Scores may vary slightly across processors. The replay uses the existing monthly audit and refreshes its summary CSVs under the supplied root.

```bash
python -m experiments.dated_forecasts --root work/monthly --output work/dated
python -m experiments.check_dated work/dated
```

This replay used saved vectors and cost $0. Before a larger run, fix the dates, match count and scoring rule for a separate period that has not influenced the comparison. Use the same dates and stock pool for every model.
