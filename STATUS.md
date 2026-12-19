# Project Rhyme status

Updated December 19, 2026. This is an interim report. The experiment reports and saved results below remain the evidence for each conclusion.

**The research pipeline works. We have not established that vision improves forecasts on our sample. Historical stock coverage is the main unresolved issue.**

The goal is to test the findings in *When Price Charts Rhyme* and show how Brandon evaluates emerging research, designs a solution, builds it, checks it and decides whether further investment is justified. A finding against further investment can still complete that goal. The full paper reproduction and the public presentation remain unfinished.

## What we have built

The repository contains chart rendering, original and return-trained vision encoders, historical similarity search, weekly forecasts, numerical baselines and independent calculations from saved outputs. Public GitHub Actions jobs ran the experiments. Each historical match had to have a completed outcome at the forecast date. Replaying the largest vision comparison with future prices hidden reproduced 37,515,000 matches.

The largest comparison uses 50 deliberately selected surviving companies, 143 usable weeks in 2001–2003 and 7,086 scored stock outcomes. The 13 excluded weeks in 2002 reflect missing source data. This is a small public-data reproduction with shorter search history and much less training than the paper.

## What the results support

| Question | Result in our sample | Current interpretation |
| --- | --- | --- |
| Did real-return training improve the original model's weekly stock rankings? | Mean rank correlation 0.0104 versus 0.0176. Difference −0.0072, paired 95% interval −0.0266 to +0.0119. | Improvement was not established. |
| Did the images beat the underlying numbers in the equal-weighted portfolio comparison? | Sharpe 0.51 for original vision, 0.71 for trained vision and 1.15 for numerical search. | The paper's ordering was not reproduced. Both visual-minus-numeric intervals included zero. |
| Did vision add information beyond five-day reversal? | Combining trained vision and reversal scored 0.0387 versus 0.0451 for reversal alone. | No clear additional benefit in this exploratory check. |
| Did chart-style scaling improve numerical search? | Sharpe fell from 1.15 to 0.53. Volume scaling alone scored 1.27. | Neither difference was established reliably. The volume observation needs a separate test. |
| Did harder-to-trade stocks produce stronger trained-model spreads? | Both available liquidity measures pointed the other way. Primary interval included zero. | Appendix D's trained-model pattern was not confirmed here. |
| Did our sample cover the archive's illiquid stocks? | Only 1.49% of selected observations reached the hardest fifth by Amihud and 1.82% by dollar volume. | The selected population is narrow even relative to this archive. |

Sharpe measures the average high-minus-low portfolio return relative to its variation, annualized. These are gross results before trading costs. Rank correlation measures agreement between predicted and realized stock orderings. Those measures answer different questions. Neither the positive observed Sharpes nor a positive average correlation by itself establishes dependable forecasting skill.

## Where to inspect the evidence

| Work | Report | Saved evidence |
| --- | --- | --- |
| Full encoder training and controls | [First benchmark](docs/alignment.md), [shuffled labels](docs/shuffle.md), [monthly training](docs/monthly.md) | Configurations and result links in each report |
| Weekly vision forecasts | [Three-year test](docs/weekly-results.md) | [Weekly scores](results/weekly-study/weeks.csv), [paired intervals](results/weekly-study/summary.csv) |
| Reversal comparison | [Additional information test](docs/beyond-reversal.md) | [Weekly measures](results/reversal-weekly.csv), [summary](results/reversal-summary.csv) |
| Paper's numerical baseline | [Appendix B.6 comparison](docs/numeric-vs-vision.md) | [Portfolio results](results/numeric/summary.csv) |
| Independent scaling experiment | [Scaling comparison](docs/chart-scaling.md) | [All variants and intervals](results/chart-scaling/summary.csv) |
| Liquidity groups | [Appendix D comparison](docs/liquidity.md) | [Groups and differences](results/liquidity/summary.csv) |
| Historical stock coverage | [Archive audit](docs/archive-coverage.md) | [Selected percentiles](results/archive-coverage/selected.csv), [weekly coverage](results/archive-coverage/weekly.csv) |

## What limits the conclusion

The archive supplied only 321–357 usable stocks per scoring date despite having 7,195 stock files. This is not a verified historical US common-stock universe. Company selection, missing records, price adjustments, a shorter library and sparse monthly training all matter. Dividing 50 stocks into nested quintiles also left only one or two stocks in each weekly portfolio.

We already examined these dates before choosing several follow-ups. Reusing them is useful for diagnosis but does not create fresh out-of-sample evidence. Our uncertainty calculations cannot correct the underlying selection bias. We cannot infer the model's performance among omitted companies from the liquidity audit.

## Access and spending

All reported experiments used standard public CPU resources. Recorded infrastructure spending is $0 against a $100 total ceiling. No paid data subscription or grant application has been initiated. Grant and author outreach are on hold.

[The data review](docs/data-source-decision.md) compares replacement sources. QuantConnect has not passed the [prepared access test](docs/quantconnect-access-test.md). Brandon created an account and opened a project and notebook. The platform returned REF #IdVrfy01, requiring a billing card or verified identity for free research execution. Email verification did not satisfy that gate. No successful notebook kernel execution, historical request or model batch has been demonstrated.

The agent's separate terminal visit was denied by its execution environment. That is a second blocker, independent of the user's account requirement. Merging the empty [access notebook](notebooks/quantconnect_access.ipynb) did not execute it.

## Completion and next decisions

| Deliverable | Status |
| --- | --- |
| Working experimental pipeline and independent verification | Completed for the limited sample |
| Original and trained model comparison | Completed for the limited sample |
| Numerical baseline and selected supporting tests | Completed with documented differences |
| Defensible broader historical stock universe | Open |
| Close reproduction of the paper's headline results | Open |
| Trading cost, weighting and remaining supporting studies | Open |
| Public matched-chart demo | Open |
| Final investment recommendation and jointly reviewed article | Open |

Next, resolve a data route's actual access, permitted outputs and historical coverage before another large forecast run. On QuantConnect, the account requirement is a decision for Brandon and does not authorize a paid upgrade. The prepared notebook checks access and synthetic inference only. A pass would still leave historical identities, corporate actions and the paper's original training years to address.

The showcase can advance while data access is pending. This interim evidence map is one part of that work. A full-market claim and a final paper verdict remain premature.
