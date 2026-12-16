# Do charts beat the numbers behind them?

**We did not reproduce the paper's visual advantage.** Searching the underlying numbers gave the highest Sharpe ratio in our 143 weeks. Either vision model could still have a genuine advantage or disadvantage. The uncertainty is too wide to settle that question.

## What we tested

Imagine two searches of the same historical library. One looks for charts that look alike. The other compares the numbers used to draw them. Both average what happened over the next five sessions for their 1,000 closest matches. Which search does a better job of separating the strongest stocks from the weakest?

The paper compares the return from the top tenth of stocks with the return from the bottom tenth. The annualized Sharpe ratio measures that average weekly difference relative to how much it varies. It is a different question from whether a method ranks *all* stocks correctly.

| Method | Paper Sharpe, 2001–2025 | Our Sharpe, 2001–2003 | Our annualized mean spread | Our mean rank correlation |
| --- | ---: | ---: | ---: | ---: |
| Numerical search | 2.47 | 1.15 | 21.07% | 0.0446 |
| Original vision model | 2.81 | 0.51 | 10.41% | 0.0176 |
| Vision model trained on returns | 6.37 | 0.71 | 18.01% | 0.0104 |

The spreads are arithmetic annualizations before costs. They do not describe a realized investment return. The trained model scored better than the original on Sharpe but worse on rank correlation. The two measures reward different things.

## How strong is the evidence?

The paper's original vision model led numerical search by 0.34 Sharpe units. In our comparison it trailed by 0.64. The paired 95% interval for **vision minus numbers** ran from −2.06 to +0.86. It includes both zero and the paper's reported difference. For trained vision, our difference was −0.44 with an interval from −1.86 to +0.94. These intervals describe our sample and do not test equality with the authors' results on a different market universe.

| Year | Weeks | Numbers | Original vision | Trained vision |
| --- | ---: | ---: | ---: | ---: |
| 2001 | 52 | 1.06 | 0.21 | 0.60 |
| 2002 | 39 | 1.64 | 0.30 | 1.39 |
| 2003 | 52 | 0.84 | 1.13 | 0.19 |

The original model overtook the numerical method in 2003. We are using 50 companies selected with hindsight, a library starting in 2000 and only three evaluation years. Missing prices cost us 13 weeks in 2002. The trained model also used a much smaller training sample. The original research used a broader stock universe and much longer history.

**Decision.** Keep the numerical method as a benchmark. These results give us little reason to buy more compute for vision. A useful next comparison would standardize the numbers within each chart, as the rendering process does, to separate the effect of scaling from the effect of the vision model. That would be a new experiment. The published numerical baseline uses historical means and standard deviations.

## Reproduce or audit

[Hosted run](https://github.com/brandonjclark78/project-rhyme/actions/runs/49710703931) · [Summary](../results/numeric/summary.csv) · [Weekly comparisons](../results/numeric/weeks.csv) · [Numerical forecasts](../results/numeric/forecasts.csv) · [Calibration](../results/numeric/scale.csv) · [Original plan](https://github.com/brandonjclark78/project-rhyme/blob/e0d7d55c6eb096dbb32518b8089f779be42691930eb5c005806def1fab683670/docs/numeric-vs-vision.md)

With Python 3.12 and NumPy installed, run `python -m experiments.check_numeric` from the repository root. This checks the dates and symbols of 7,503 numerical forecasts and reconstructs 429 weekly spreads, rank correlations and the summary including the paired intervals. It uses the committed forecasts and does not recreate the search.

For the full search use the **Numbers versus charts** workflow on a public GitHub runner, or install the [workflow dependencies](../.github/workflows/numeric.yml) and run `python -m experiments.numeric`. This regenerates the four tables. The run checked the price, date and eligibility hashes against PR 18. It compared 48,265 charts, fitting six scales from 96,580 historical stock-days. It reproduced each numerical forecast with future prices masked and a separate selection algorithm. The scale file records the calibration fingerprint for future comparisons. No vision model was retrained. Additional infrastructure cost was $0.

## Plan before calculating the numerical forecasts

Test the equal-weighted image versus numerical comparison in [Appendix B.6, Table B.5](https://arxiv.org/pdf/2611.23723v1#page=123) of *When Price Charts Rhyme*. The authors report annualized Sharpe ratios of 2.47 for raw numbers, 2.81 for pretrained DINO and 6.37 for return-trained DINO. Our target is the ordering and size of the paired gaps on the [existing weekly sample](weekly-results.md). This is a partial reproduction. We already know the vision rankings.

- Freeze the 50 symbols, session calendar, chart eligibility, archived input hashes, 2000 library start, 2001–2003 forecasts and 143 scored weeks from PR 18. Verify outcome dates, eligible counts, missing outcomes, query symbols and library sizes before comparing. Use existing original and trained forecasts. No model selection.
- For each 20-day window concatenate daily open, high, low, close, trailing 20-session mean close and volume. Fit six separate means and population standard deviations once on 1993–2000, pooling valid daily stock records, one observation per stock and day with a complete moving average. Use the same archive price fields as the chart renderer. The paper does not specify every pooling detail. Fix this interpretation up front. Divide each standardized 120-number vector by its length.
- Search by cosine similarity, with ties resolved by date then ticker. Include only historical matches whose five-session outcomes were complete at the forecast close. Average the closest 1,000 realized returns. Use the same information cutoff as the stored visual forecasts.
- Each week sort the common scored names by forecast, ticker breaking ties. Use the nearest whole tenth of the stock count per side (half up). Subtract the equal-weighted bottom group's five-session mean return from the top group's. Report 52 times the weekly mean and the mean divided by the sample standard deviation times the square root of 52, following Table 2. Returns are gross. Also report the mean weekly Spearman correlation used in PR 18.
- Primary difference is original DINO Sharpe minus numerical Sharpe. Trained DINO minus numerical is secondary. Use 10,000 paired circular four-week block draws on retained dates, seed 42. Recompute each Sharpe on each draw. A middle 95% interval above zero supports a visual advantage here, below zero challenges it and crossing or touching zero is inconclusive. Report each year. No annualized performance claim outside this sample.
- The study used a broader US universe and 2001–2025 evaluation. We cannot claim an exact replication. Text embeddings and capped value weights are outside this specific comparison. Use only free public CPU compute.
