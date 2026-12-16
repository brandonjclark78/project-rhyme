# Did training improve weekly forecasts?

**We found no clear improvement over the original vision model.** Training on real returns finished slightly behind the original model and all three shuffled models. The difference from the original was small enough that the data are consistent with either a modest improvement or a decline.

I would hold off on buying more compute. The best average score came from a simple rule that ranked stocks with the biggest losses over the past five trading days first. It also beat the return-trained model in each year. The obvious question for the next review is whether chart matching adds any information beyond that rule.

[Plan recorded before scoring](weekly-plan.md) · [Five CPU jobs](https://github.com/brandonjclark78/project-rhyme/actions/runs/49683274987) · [Scoring and audit](https://github.com/brandonjclark78/project-rhyme/actions/runs/49701363215)

## Reading the result

Each week we ranked stocks by predicted return and compared that order with what happened over the next five trading days. A score of 1 means a perfect match, 0 means no rank correlation and −1 means the exact reverse. These scores do not measure profit. We weighted every eligible week equally.

| Method | 2001 | 2002 | 2003 | All 143 weeks |
| --- | ---: | ---: | ---: | ---: |
| Original vision model | 0.0376 | 0.0010 | 0.0101 | 0.0176 |
| Trained with real returns | 0.0223 | 0.0167 | −0.0064 | 0.0104 |
| Average of three shuffles | 0.0217 | 0.0245 | 0.0072 | 0.0172 |
| Five-day reversal | 0.0703 | 0.0245 | 0.0353 | 0.0451 |

The three shuffles scored 0.0139, 0.0271 and 0.0106. Training with real returns beat the original in 2002 only. When we omitted each year in turn, the trained model trailed the original in all three comparisons.

| Real training minus comparison | Mean difference | Paired 95% interval |
| --- | ---: | ---: |
| Original model, primary test | −0.00723 | −0.02665 to +0.01189 |
| Average shuffle | −0.00681 | −0.02447 to +0.01174 |
| Five-day reversal | −0.03470 | −0.07064 to −0.00034 |

The primary interval crosses zero. Under the agreed rule, that makes the result **inconclusive**. The reversal interval barely excludes zero. This was a secondary comparison, with no adjustment for multiple comparisons. We used 10,000 paired draws of four consecutive weeks with wraparound, seeded with 42. Blocks use the retained weeks, so they can bridge a gap in the calendar.

## What made it into the comparison

- Of 156 weekly dates, 143 cleared the minimum of 40 common outcomes. The plan required at least 140 weeks. We scored 52 weeks in 2001, 39 in 2002 and 52 in 2003.
- The 50-stock pool gave 7,800 possible stock and week combinations. We excluded 297 incomplete charts before prediction and retained 7,503 forecasts per model. Of those, 27 lacked a complete outcome. After excluding entire weeks with too few stocks, 7,086 stock outcomes entered the comparison.
- Missing price records for 20 stocks on August 15 and September 16, 2002 affected weeks from August 9 through November 1. Each chart needed 39 consecutive closing prices. We kept those 13 weeks out and made no substitutions. The gap may affect the result.
- Each model encoded 48,265 daily charts. The historical pool grew from 12,075 to 47,715 eligible charts. Each forecast averaged the five-session returns of the closest 1,000 completed examples. We included earlier matches from the same company. Real returns supplied the forecast even for the models trained on scrambled labels.
- We used the same selected surviving companies and public price archive as the pilot. Selection with hindsight, sparse monthly training and limited history constrain the comparison with the paper. The earlier three-date check used a smaller library and ten matches. Its score is not directly comparable. No Sharpe ratio, trading costs or investment performance were estimated.

## What we verified

The five jobs agreed on the price inputs, dates, validity mask and training sample. Each trained checkpoint reproduced its validation output after reloading. A second calculation hid all prices after each forecast date and used a different selection algorithm. It reproduced the forecasts across 37,515,000 matches, including forecasts on excluded weeks. A separate rank calculation and a second implementation of the paired intervals verified the summary. These checks cover our implementation. They cannot establish that the source archive was free of historical revisions.

The public CPU jobs cost $0. The slowest model took about 80 minutes to prepare, train and encode. The five jobs together took about 5.0 worker-hours for those steps. Scoring and verification took about three more minutes. Setup, queues and artifact downloads are separate.

## Inspect or reproduce

[Summary and intervals](../results/weekly-study/summary.csv) · [Years and omissions](../results/weekly-study/periods.csv) · [Weekly scores](../results/weekly-study/weeks.csv) · [Exclusions](../results/weekly-study/exclusions.csv) · [Example matches](../results/weekly-study/examples.csv) · [Input hashes and timing](../results/weekly-study/inputs.json)

Forecasts are in decimal returns for [2001](../results/weekly-study/forecasts-2001.csv), [2002](../results/weekly-study/forecasts-2002.csv) and [2003](../results/weekly-study/forecasts-2003.csv). A blank actual return means an incomplete outcome. The examples show the nearest historical chart for the first eligible ticker on each date and model.

Check the stored forecasts, scores and intervals from the repository root using Python 3.12 with NumPy 2.2.6 and pandas 2.3.3.

```bash
python -m experiments.check_weekly
```

For a full rerun after merge, start **Weekly forecast vectors** on public GitHub Actions. Pass that run's numeric ID to **Weekly forecast audit** within seven days, on the same code revision. Both workflows are manual to avoid retraining on report edits. The score job keeps its result bundle for 30 days. For a local replay, unpack each vector artifact into its own directory under `work/weekly-study/weekly-<model>`. Install Pillow 11.3.0 as well, then run the following. The first command replaces the result tables, so use a clean checkout.

```bash
python -m experiments.weekly_score
python -m experiments.check_weekly --inputs work/weekly-study
```

The training workflow obtains the archive and model as described in the [monthly study](monthly.md). Check input hashes before comparing reruns. The archive can change and CPU differences can affect near ties. The repository keeps derived results, not the bulk archive or trained weights.
