# Did 100 visual matches hold up on different stocks?

**Only partly.** Using 100 matches produced a larger average gap than using 1,000, but it trailed a simpler rule in every year. We found no convincing reason to switch the main reproduction to 100.

[Weekly results](../results/holdout-weekly.csv) · [Excluded weeks](../results/holdout-exclusions.csv) · [Input hashes](../results/holdout-inputs.csv) · [Hosted run](https://github.com/brandonjclark78/project-rhyme/actions/runs/49476639995)

![Average five-session gaps by year. Reversal led overall at 0.856 percentage points, followed by 100 matches at 0.206 and 1,000 at 0.129.](holdout.svg)

## What changed?

The [first comparison](neighbor-counts.md) selected 100 from six settings. For this check we froze 100 and the paper's 1,000 before scoring. We used 50 different companies and earlier years. This tests a different historical sample, not future performance. Our list was chosen with hindsight and contains survivors. The period, companies, group sizes and number of charts changed together.

The [run plan](https://github.com/brandonjclark78/project-rhyme/pull/11) used 2008 to start the library. At each week end in 2009–2011, we searched a growing pool of daily charts across all 50 companies. Each candidate's following five sessions had to be complete by the query date. We kept the same DINOv2-S model, chart renderer, cosine search and unfiltered neighbor spacing. The reversal rule simply ranks the prior five sessions' biggest losers first.

Each rule picks five stocks at the top and five at the bottom. The gap is the top group's average return over the next five sessions minus the bottom group's average, in percentage points. A positive week means the top five did better, even if both groups lost money. These differences are gross, with no execution costs or annualization.

## What the comparison showed

| Rule | Mean gap | Median gap | Positive weeks | Average rank correlation |
| --- | ---: | ---: | ---: | ---: |
| 100 matches | +0.206 | +0.276 | 70 / 126 | +0.020 |
| 1,000 matches | +0.129 | −0.110 | 61 / 126 | −0.001 |
| Reversal | +0.856 | +0.289 | 66 / 126 | +0.027 |

The 100-match rule was positive more often, but reversal had larger gains on some weeks. On March 6–13, 2009, reversal's gap reached 43.15 points. Removing that same week from all three methods left reversal ahead at +0.517 points, versus +0.088 for 100 and +0.008 for 1,000. This was a follow-up check, not an exclusion from the main results.

| First rule minus second | Mean difference | First rule won | Middle 95% of resampled differences |
| --- | ---: | ---: | ---: |
| 100 minus 1,000 | +0.077 | 67 / 126 | −0.383 to +0.545 |
| 100 minus reversal | −0.649 | 59 / 126 | −1.597 to +0.096 |
| 1,000 minus reversal | −0.726 | 54 / 126 | −1.398 to −0.130 |

The two ranges involving 100 include zero. It trailed 1,000 in 2009 and 2010 and pulled ahead in 2011. Removing one company at a time from final scoring, keeping five names per side and the original library, 100 beat 1,000 in 43 of 50 checks and beat reversal in none.

Eighteen neighboring pairs of scored weeks have overlapping outcomes. We sampled all rules together in 13-week circular blocks on the original 157-week calendar, preserving gaps, with 10,000 draws and seed 42. These are descriptive uncertainty ranges for this sample. The published study's broad market claim remains open.

## Why only 126 weeks?

We checked [the archived daily bars](https://www.kaggle.com/datasets/borismarjanovic/price-volume-data-for-all-us-stocks-etfs) against the XNYS calendar. Before any scoring, input checks found four missing records and 51 zero-volume observations, including 48 on April 26, 2010. We kept all market dates and companies. No price was filled in.

- Require 39 closes for each chart's moving average and positive volume for its 20 displayed bars. Historical candidates also need every close through the five-session outcome. This left 47,393 usable chart vectors.
- Skip a query week if any of the 50 charts is incomplete. That removed 30 weeks. The November 12, 2010 query could not be scored because three closing prices were missing on November 19. This additional exclusion uses outcome availability and may affect the sample.
- Use exactly the same remaining weeks for all methods. There were 46 in 2009, 38 in 2010 and 42 in 2011. Results might differ on the excluded dates.

## Verification and an engineering finding

The original run is the reference. The audit independently rebuilt session windows, 6,300 outcomes, rankings and 12,600 estimates from the saved vectors, using partial selection instead of a full sort. On this Linux host, the OpenBLAS Haswell kernel matched the hosted scores within 1.1 × 10⁻¹⁶. All 50 input hashes matched. This check reuses the embeddings rather than re-running the encoder.

Switching only the OpenBLAS kernel to SkylakeX changed 61 estimates at 100 and 240 at 1,000 by more than 10⁻¹⁰. The changed estimates affected three weekly spreads per setting. The replay means were +0.212 and +0.106 points respectively. Reversal was unchanged. Small differences in similarity arithmetic can change which chart crosses a cutoff. We retained the original scores and the strict check.

## Reproduce

From the repository root, use the [existing CPU environment](twenty-stocks.md). For the summary alone, NumPy and pandas suffice.

```bash
python -m experiments.check_holdout --summary
python -m unittest discover -s tests
```

For the full run, use the [workflow dependencies](../.github/workflows/holdout.yml) and execute the following in the same environment. If the archive is already available, put it at `work/stocks.zip`. The original GitHub artifacts expire.

```bash
python -m experiments.holdout all
python -m experiments.check_holdout
```

To compare against the saved hosted scores on a compatible x86 OpenBLAS build, use `OPENBLAS_NUM_THREADS=1 OPENBLAS_CORETYPE=Haswell python -m experiments.check_holdout` with the original panel, vectors and audit files under `work/holdout/`. The local kernel comparison used NumPy 2.3.5 and OpenBLAS 0.3.30. Other machines may produce small differences.

The weekly file gives the query date and outcome end. Each rule has a gap, a rank correlation (rho) and the top and bottom tickers. The input manifest hashes the bytes of the structured arrays produced by the reader. The exclusion file lists the affected tickers and reasons by date.
