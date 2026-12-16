# Does vision add anything beyond five-day reversal?

We chose this question after seeing the [weekly comparison](weekly-results.md). This is an exploratory follow-up on those same 143 weeks, with no new training. A weak standalone forecast could still pick up something that a stronger method misses.

## Plan before computing the follow-up

1. Keep every included week and the same 7,086 scored stock outcomes from PR 18. Verify all six original weekly correlations first. Use average ranks for ties.
2. Primary check. Within each week, rank the real-label model forecasts, reversal forecasts and actual five-session returns. Remove the straight-line relationship with reversal rank from both model rank and actual rank, including an intercept. Correlate the two sets of residuals (partial Spearman correlation). Average weeks equally. This checks for information beyond one linear relationship in ranks. It does not control for every possible reversal pattern.
3. Practical check. Give the vision and reversal ranks equal weight, rank their sum and compare its weekly Spearman correlation with reversal alone. Form the combined forecast using all eligible stocks before dropping unavailable outcomes. Use the same scored stocks for both correlations. Do not search for better weights.
4. Repeat both measures for the original model and each shuffle. Report the mean shuffle and paired differences between real training and those controls. Include vision versus reversal rank correlation to describe overlap. Show yearly results. Stop and report undefined statistics instead of silently dropping weeks.
5. Use the same 10,000 paired circular four-week block draws as PR 18, seed 42, wrapping across the retained weeks and truncating each sample to 143. For the primary measure a middle 95% interval above zero supports a positive additional association in this sample. Below zero indicates a negative association. Including zero leaves the question open. Judge the equal-weight improvement separately. Treat all other comparisons as context.

No trading costs, portfolios or claims of new out-of-sample evidence. Use the committed forecasts only. Estimated cost $0.
