# Does chart matching work better in less liquid stocks?

**We couldn’t confirm the paper’s finding in our 50 stocks.** The original model had a larger spread among less liquid stocks on both measures. After training on returns, the direction reversed on both measures in all three years. The estimates are too uncertain to establish either pattern.

## What the test means

Imagine sorting the stocks into five groups by how easily they trade. Within each group, use the model to pick the top and bottom fifth. Did the top stocks outperform the bottom stocks by more in the hardest group than in the easiest?

We measured trading difficulty two ways. The Amihud measure asks how much prices move relative to the dollar amount traded. A larger move per dollar suggests lower liquidity. The second measure treats lower dollar volume as a sign of lower liquidity. Both are estimates. Neither measures the actual cost of a trade.

## Comparing the results

The numbers below are annualized **percentage-point differences** between the top and bottom forecast groups, before costs. We subtract the easier group's spread from the harder group's spread. Positive differences point in the paper’s direction. These are not Sharpe ratios. The paper column uses the rounded endpoints in Appendix Tables D.1 and D.2, panels B and C.

| Model and measure | Paper, harder minus easier | Our easier group | Our harder group | Our difference | Our 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| Trained vision, Amihud | +124 | +28.3 | −3.8 | −32.2 | −80.0 to +13.8 |
| Trained vision, dollar volume | +116 | +43.3 | +8.0 | −35.3 | −71.3 to +1.0 |
| Original vision, Amihud | +42 | +6.6 | +15.8 | +9.2 | −39.2 to +57.7 |
| Original vision, dollar volume | +34 | +12.8 | +36.2 | +23.4 | −21.4 to +70.8 |

Our primary comparison was trained vision using Amihud. The spread was smaller in the harder group by 70.7 points in 2001, 12.6 in 2002 and 8.2 in 2003. All three years pointed the same way, but the size varied sharply. The overall interval includes zero. None of the eight comparisons showed steadily increasing spreads across all five groups from easier to harder.

As checks, the numerical search showed harder-minus-easier gaps of −28.0 points for Amihud and −19.5 for dollar volume. Five-day reversal showed −1.4 and −20.9 points respectively. All four intervals included zero. Even a positive result here would not tell us whether visual matching adds anything beyond reversal.

## Why the stock selection question stays open

The least liquid stocks **in this sample** might still be easy to trade compared with the broader market. Sorting the same 50 surviving companies cannot tell us how far into the market’s low-liquidity end we reached. We also cannot infer what our models would have predicted for companies we left out.

Only one or two stocks contributed to each weekly portfolio. Of 7,093 eligible stock observations across 143 weeks, seven lacked a complete five-session outcome. The model rankings were fixed before dropping missing outcomes. Both vision models and reversal retained all 143 weeks. For numerical search, one extreme forecast cell was empty on April 11, 2003 under each measure, leaving 142 weeks. The previous study’s [13-week gap](weekly-results.md) in 2002 remains. The uncertainty intervals resample retained weeks and do not correct for selection bias.

**Next decision.** Before paying for data or training more models, measure where these 50 stocks sat in a broader historical liquidity distribution on the same dates. If our sample rarely reached the least liquid fifth, that would document a coverage gap. Testing performance in the missing group would still require a broader forecast run.

## Evidence and reproduction

[Plan recorded before scoring](https://github.com/brandonjclark78/project-rhyme/blob/04ee9aba32533139196574f04f364fcc6c1b50cccf3f42856b7ebbbe3d0d4854/docs/liquidity.md) · [CPU run](https://github.com/brandonjclark78/project-rhyme/actions/runs/49724922691) · [Summary and intervals](../results/liquidity/summary.csv) · [All 5 × 5 tables](../results/liquidity/grids.csv) · [Weekly spreads](../results/liquidity/weekly.csv) · [Stock measures](../results/liquidity/proxies.csv)

CSV returns are decimals. In the grids, group 1 has the lowest raw measure and group 5 the highest. Group 5 is harder for Amihud, while group 1 is harder for dollar volume. Rank 5 is the strongest forecast. Weekly files retain missing cells. Summary estimates use unrounded numbers.

From the repository root, run `python -m experiments.check_liquidity` with Python 3.12 and NumPy. The independent check uses the stored measures and forecasts to reconstruct all 1,144 weekly sorts, 200 portfolio cells and eight intervals. To rebuild the measures from the public archive, use the **Liquidity comparison** workflow or its [dependencies](../.github/workflows/liquidity.yml) and run `python -m experiments.liquidity` in a clean checkout. This replaces the four output tables. Hashes matched PR 18. No model training or additional cost was required.

## Plan before scoring

Follow [*When Price Charts Rhyme*, Section 4.1 and Appendix D.1](https://arxiv.org/abs/2611.23723v1). Tables D.1 and D.2, panels B and C, sort stocks separately by Amihud illiquidity and dollar volume. These are the two measures we can approximate with our archive. Table 9 combines seven measures from 2008 onward. We lack point-in-time shares outstanding for size and turnover, short interest for days to cover, securities lending fees and analyst forecasts. We cannot reconstruct Table 9.

**Question.** Within our 50 stocks, is the return difference between the highest and lowest forecasts larger for harder-to-trade stocks? We cannot use this comparison to infer the returns of omitted companies.

- Reuse PR 18's fixed 143 included weeks in 2001–2003, original and return-trained DINO forecasts and realized five-session returns. Keep the original 1,000 matches. Use reversal and the PR 20 numerical search as contextual checks. No retraining. Confirm the dates, eligibility and price hashes and match the stored outcomes.
- Use the last 20 trading sessions through the forecast close. This is our lookback assumption. The paper does not give every construction detail. Dollar volume is the average daily product of archive close and volume. Amihud is the average daily absolute close-to-close return divided by that day's dollar volume, expressed per million dollars. Archive adjustments can affect these estimates.
- First sort all eligible names into five groups from low to high on each measure, then sort within each group by forecast into five more groups. Assign by midpoint rank, breaking ties alphabetically. Form groups before looking at future returns. Average available outcomes within cells equally. Count missing outcomes and empty cells. Report full grids. For each method and measure compare all five spreads on weeks with both extreme forecast cells observed in every liquidity group. Report the number of weeks. Never replace a missing stock.
- The primary comparison uses the trained model and Amihud. Within each liquidity group subtract the bottom forecast group's return from the top group's. Compare the least liquid group's spread with the most liquid group's spread (Q5 minus Q1 for Amihud, Q1 minus Q5 for dollar volume). Annualize by 52. Show annual results and check whether spreads rise at every step toward less liquidity.
- Use paired circular four-week blocks on the retained weeks, 10,000 draws, seed 42, trimming to the original length. A middle 95% interval above zero supports the predicted direction here. Below zero challenges it. Including zero leaves it open. Other measures and models are descriptive. With roughly two stocks per cell, report uncertainty even if the ordering looks compelling.

This is an exploratory partial reproduction using previously examined weeks. Use standard public GitHub CPU resources only. Estimated additional cost $0.
