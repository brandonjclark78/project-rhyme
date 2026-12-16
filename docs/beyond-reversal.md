# Does vision add anything beyond five-day reversal?

We chose this question after seeing the [weekly comparison](weekly-results.md). This is an exploratory follow-up on those same 143 weeks, with no new training. A weak standalone forecast could still pick up something that a stronger method misses.

## Finding

**Adding chart matching did not show a clear improvement over reversal.** The reversal rule puts stocks with the biggest losses over the past five sessions first. The trained model agreed with that ranking only modestly (average correlation 0.168). A different ordering could be useful if it helps predict the next five days. Here the evidence was weak.

| Check | Average score or difference | 95% interval |
| --- | ---: | ---: |
| Trained model after accounting for reversal | +0.0115 | −0.0177 to +0.0411 |
| Original model after accounting for reversal | +0.0191 | −0.0094 to +0.0475 |
| Mean shuffle after accounting for reversal | +0.0165 | −0.0091 to +0.0425 |
| Trained model plus reversal, minus reversal alone | −0.0064 | −0.0246 to +0.0112 |

The first row is the primary test. After accounting for reversal, the trained model's average score was positive in 2001 and 2002 and slightly negative in 2003. The interval spans zero. We cannot tell whether the model picked up useful extra information.

The practical check is easier to picture. Each week, give each stock two ranks, one from reversal and one from vision, and average them. That combination scored **0.0387**, compared with **0.0451** for reversal alone. The combination beat reversal in 2002 only. The interval for the difference includes zero, so we cannot conclude the combination hurts either. These are correlations, not returns.

I would keep reversal as the benchmark and hold off on paid compute. This check covers one five-day rule and one fixed blend. It cannot establish whether selling pressure explains the paper's findings. The same selected companies and 13 missing weeks in 2002 still limit the evidence.

[All comparisons and annual results](../results/reversal-summary.csv) · [Weekly values](../results/reversal-weekly.csv) · [Plan recorded before calculating the results](https://github.com/brandonjclark78/project-rhyme/blob/d9b98b6872c08fdcfcb6511689d7d31dda37081dea6754a13b4fd3e86c939cd1/docs/beyond-reversal.md)

## Original analysis plan

1. Keep every included week and the same 7,086 scored stock outcomes from PR 18. Verify all six original weekly correlations first. Use average ranks for ties.
2. Primary check. Within each week, rank the real-label model forecasts, reversal forecasts and actual five-session returns. Remove the straight-line relationship with reversal rank from both model rank and actual rank, including an intercept. Correlate the two sets of residuals (partial Spearman correlation). Average weeks equally. This checks for information beyond one linear relationship in ranks. It does not control for every possible reversal pattern.
3. Practical check. Give the vision and reversal ranks equal weight, rank their sum and compare its weekly Spearman correlation with reversal alone. Form the combined forecast using all eligible stocks before dropping unavailable outcomes. Use the same scored stocks for both correlations. Do not search for better weights.
4. Repeat both measures for the original model and each shuffle. Report the mean shuffle and paired differences between real training and those controls. Include vision versus reversal rank correlation to describe overlap. Show yearly results. Stop and report undefined statistics instead of silently dropping weeks.
5. Use the same 10,000 paired circular four-week block draws as PR 18, seed 42, wrapping across the retained weeks and truncating each sample to 143. For the primary measure a middle 95% interval above zero supports a positive additional association in this sample. Below zero indicates a negative association. Including zero leaves the question open. Judge the equal-weight improvement separately. Treat all other comparisons as context.

No trading costs, portfolios or claims of new out-of-sample evidence. Use the committed forecasts only. Cost $0.

## Verification

Use Python 3.12, NumPy 2.2.6 and pandas 2.3.3 from the repository root. The last command regenerates both result tables.

```bash
python -m unittest discover -s tests -p test_beyond_reversal.py -v
python -m experiments.check_weekly
python -m experiments.beyond_reversal
```

The calculation reproduced the 858 weekly correlations from PR 18. A separate check using the three pairwise rank correlations to compute the partial correlation and a separate tie-ranking routine for the blend agreed within 0.000000000001 for all 715 model-week pairs. The five models share the same 143 weeks. They do not represent 715 independent weeks.
