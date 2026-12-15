# Does knowing the actual returns help?

**We found no advantage from real returns in this small test.** All three models trained on scrambled outcomes found slightly closer matches on average. The original vision model also beat the model trained on real outcomes.

[Hosted run](https://github.com/brandonjclark78/project-rhyme/actions/runs/49569804935) · [Overall results](../results/shuffle-comparison.csv) · [By date](../results/shuffle-by-date.csv) · [Run details](../results/shuffle-runs.json)

## What counts as a good match?

For each of 198 charts we found its ten closest visual matches among the other 197. We looked at how each stock performed over the next five trading days relative to other stocks on its date. If one ranked at the 80th percentile and another at the 65th, their gap was 15 points. Smaller gaps mean more similar outcomes.

| Training | Average gap in percentile points | Validation loss |
| --- | ---: | ---: |
| Original vision model | 33.06 | 0.877348 |
| Real returns | 33.59 | 0.858529 |
| Shuffle 101 | 32.73 | 0.858524 |
| Shuffle 202 | 33.54 | 0.858586 |
| Shuffle 303 | 31.86 | 0.858528 |

The average across the three shuffles was 32.71 points. The closest comparison differed by only 0.05 points. Real returns beat all three shuffles in February and lost to all three in August and November. Four dates and three shuffles are too few to conclude that scrambling outcomes helps or that real returns hurt.

## Why the score can mislead

Lower loss means the model's similarity weights fit the return ranks better. Giving every other chart equal weight already scores 0.858591. All four trained models got close to that number. The spread of similarity scores fell by over 95% in every run. A model can reduce its penalty for bad guesses by giving nearly equal weight to everything. The shuffled runs show that the drop in loss can happen even when we break the link between a chart and its outcome.

## What stayed fixed

We repeated the [pilot](alignment.md) on a public CPU runner at no charge. We used 1,344 charts from 28 dates in 1993–1999. Each shuffle reassigned ranks among stocks on the same training date. This preserves the ranks available each day. The four runs used the same images, starting checkpoint, batch order, 42 updates and learning rates. Each started fresh. We checked that their starting validation vectors were identical. The 198 validation labels from 2000 stayed unchanged. The real run here was trained again, so its results differ slightly from the first pilot.

These are matches within the validation set. They can come from the same date or a later date. This test cannot establish forecasting skill, trading returns or a Sharpe ratio. The 50-stock pool and sparse training schedule also differ substantially from the paper.

## Reproduce

Use the [CPU workflow](../.github/workflows/alignment.yml) dependencies and a clean working directory. The experiment replaces local benchmark outputs under `work/alignment/`.

```bash
python -m unittest discover -s tests -v
python -m experiments.shuffle
```

The script checks the label assignments, schedule and initial vectors, then recalculates the losses and gaps with NumPy. To repeat only the audit on an extracted workflow artifact, run the following from the repository root with the files extracted under `work/control/`.

```bash
python -c 'from pathlib import Path; from experiments.shuffle import compare; compare(Path("work/control"))'
```

The hosted run passed 13 tests. We downloaded its artifact and reproduced both tables. The artifact expires after seven days. The linked tables and run details remain in Git.

## Next decision

Keep spending at $0. A useful next check is to sample monthly instead of quarterly while holding the validation set and shuffle seeds fixed. One pass would also give the model more updates, so this would test the combined effect of more examples and more training. Keep later years untouched until we settle on the design.
