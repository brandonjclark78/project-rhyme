# How many historical charts should we use?

**100 matches gave the largest average gap in this sample.** The result gives us a candidate for a new test. It does not establish an optimal count. A much simpler rule came close, and we already knew the 1,000-match result when we designed this comparison.

[Weekly results](../results/neighbors-weekly.csv) · [Original setup](twenty-stocks.md) · [Code](../experiments/neighbor_counts.py) · [Verification](../experiments/verify_neighbors.py)

## What changed?

We reused the 19,400 chart vectors from [the 20-company run](https://github.com/brandonjclark78/project-rhyme/actions/runs/49472752834). For each company on each weekly date, we sorted eligible charts once. We averaged the known five-session changes for the first 5, 10, 30, 100, 500 or 1,000 matches in that order. The library, 20 stocks, dates, timing rules and frozen DINOv2-S encoder stayed fixed. We applied no spacing filter.

The smallest library held 4,220 charts and the largest held 19,300. With 1,000 neighbors we were averaging roughly 24% to 5% of available history. At 100 we used roughly 2.4% to 0.5%. If weaker matches dilute a signal, reducing the count might help. But very small groups can also be noisy.

## What happened?

Each week, compare the average five-session change of the two highest-ranked stocks with the average for the two lowest. All gaps below are percentage points. A positive week means the top pair did better, even if both pairs fell. The reversal rule ranks recent losers first.

| Matches | 2014 | 2015 | 2016 | All 157 weeks | Positive weeks | Mean rank correlation |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | +0.473 | +0.443 | −1.018 | −0.031 | 76 | +0.044 |
| 10 | +0.440 | +0.406 | −0.074 | +0.258 | 87 | +0.038 |
| 30 | +0.046 | +0.177 | −0.372 | −0.048 | 85 | +0.020 |
| **100** | **+0.294** | **+0.234** | **+0.371** | **+0.299** | **96** | **+0.024** |
| 500 | +0.319 | −0.101 | +0.037 | +0.084 | 89 | +0.009 |
| 1,000 | +0.445 | −0.355 | +0.224 | +0.102 | 83 | +0.013 |
| Reversal | +0.444 | −0.146 | +0.532 | +0.274 | 84 | +0.033 |

The combined mean weights each week equally. The three years have 52, 53 and 52 queries. The full ranking tells a different story from the top and bottom pairs. Five neighbors had the highest average Spearman correlation across all stocks, yet the extreme pairs had a negative mean gap. Reducing the count did not consistently improve performance.

## How much confidence should we place in 100?

| Comparison | Mean advantage of 100 | Weeks 100 was better | Middle 95% of resampled differences |
| --- | ---: | ---: | ---: |
| Against 1,000 | +0.198 pp | 83/157 | −0.278 to +0.641 pp |
| Against reversal | +0.025 pp | 78/157 | −0.525 to +0.600 pp |

The visual rule was positive in 96 weeks but beat reversal in only 78. Those questions are distinct. Both uncertainty ranges include zero. We resampled the same weeks for each method in 13-week circular blocks, 10,000 draws with seed 42, because weekly outcomes can overlap. These are exploratory ranges without adjustment for selecting the strongest of six counts.

Dropping the single best week for 100 left +0.254 pp. Removing each company in turn from final scoring while retaining its charts in the library left mean gaps from +0.136 to +0.398 pp. We still used the highest two and lowest two of the remaining 19 names. These checks do not address survivor selection or generalization to new periods.

Keep 1,000 as the reproduction reference. Before seeing new outcomes, freeze 100 as the challenger. Evaluate both against reversal on untouched data. Do not tune the count again on this panel.

## Reproduce and check

From the repository root, with the [original environment](twenty-stocks.md) installed, run the following for the summary alone. It uses the committed weekly CSV and requires no model download.

```bash
python -m experiments.neighbor_counts --summary
```

For a full run, first use the original pipeline to populate the local work directory if necessary. The hosted artifacts expire. With the panel and 20 vector files in place, use these commands.

```bash
python -m experiments.neighbor_counts
python -m experiments.verify_neighbors
python -m unittest discover -s tests
```

The weekly CSV stores date, outcome end, reversal spread, and for each count the gap (k) and rank correlation (rho). The full run writes a fresh weekly file and per-company scores under work/. The runner checks the original 1,000-match groups, dates, spreads and correlations. The second calculation selects neighbors by threshold and verifies 18,840 estimates plus 942 weekly ranking results. It shares the original vectors and price data. It does not verify how the model created the vectors.
