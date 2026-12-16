# Historical forecast check

Use the saved [monthly experiment](monthly.md) vectors for the original model, real training and all three shuffles. These are previously examined validation dates. This is an exploratory timing check. We reserve later dates for a separate test.

## Plan before scoring

- Use February 2000 to start the library. Score May, August and November 2000 after the close. Require both an earlier chart and an outcome ending on or before the query date. Keep earlier examples from the same stock.
- Select ten matches by cosine similarity, breaking ties in sample order. Use the same count as the monthly diagnostic because the first library has only 50 charts. Average their actual five-session returns, including for models trained with scrambled labels.
- Measure how closely predicted and actual returns rank stocks on each date using Spearman correlation with average ranks for ties. Positive means better predicted stocks tended to finish higher. Average the three correlations equally. Compare real training with the original model and each shuffle. Report all dates and avoid picking the best setting.
- Save the forecasts and dated matches. Test that changing future outcomes cannot change earlier predictions. No portfolio, trading costs or Sharpe calculation in this check.
