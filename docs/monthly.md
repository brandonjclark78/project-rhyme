# Did more training examples help?

The model trained on real returns found closer matches after we nearly tripled the training sample. It finished ahead of two of the three shuffled models. Its lead over their average was only **0.09 percentile points**. One shuffle still did better.

[Run](https://github.com/brandonjclark78/project-rhyme/actions/runs/49646282872) · [Overall results](../results/monthly-comparison.csv) · [By date](../results/monthly-by-date.csv) · [Training details](../results/monthly-runs.json) · [Quarterly comparison](shuffle.md)

## What changed

For each validation chart we found the ten closest charts among the other 197. We measured how far apart the stocks ranked on their next five days of returns. Smaller gaps mean more similar outcomes.

| Average gap in percentile points | Quarterly | Monthly |
| --- | ---: | ---: |
| Original vision model | 33.06 | 33.06 |
| Real returns | 33.59 | 32.78 |
| Shuffle 101 | 32.73 | 32.93 |
| Shuffle 202 | 33.54 | 32.33 |
| Shuffle 303 | 31.86 | 33.33 |
| Mean of three shuffles | 32.71 | 32.86 |

Using unrounded differences from the available tables, real returns went from 0.88 points behind the average shuffle to 0.09 ahead. In August and November the monthly model beat every shuffle. In May it lost to all three. February was mixed.

Loss fell from 0.877347 to 0.858484 with real labels. Equal weights scored 0.858591. The typical spread of similarity scores within a query fell from 0.015326 to 0.000344. As in the earlier experiment, models can lower loss by assigning nearly equal scores to all charts.

## Limits and decision

We increased both the number of training charts (1,344 to 3,984) and the number of updates (42 to 125). Either could explain the change. The same 198 validation charts have been used repeatedly. Four dates and three shuffles give little evidence of a reliable advantage. Matches can even come from later dates within validation. This test cannot tell us how well the model forecasts returns.

Keep spending at $0. Before adding more training data, test retrieval using only charts whose outcomes were known at the time of each query. Keep the original model and shuffled controls in that comparison.

## Reproduction and checks

The [first attempt](https://github.com/brandonjclark78/project-rhyme/actions/runs/49645774455) stopped before training. December 1999 had at most one eligible stock on any candidate date. We kept the ten-stock minimum and omitted that month, leaving 83 training dates in 1993–1999. The existing November 1999 substitution remained in place. The code checks a fingerprint of the original quarterly records including the four validation dates in 2000. We used the same 50-stock pool, shuffle seeds and optimizer settings.

Use the packages in the [CPU workflow](../.github/workflows/alignment.yml) and a clean working directory. Omit the monthly flag for the quarterly experiment.

```bash
python -m unittest discover -s tests -v
python -m experiments.shuffle --monthly
```

The public CPU run passed 14 tests and the NumPy audit of labels, starting vectors, schedule and validation losses. Training took about 74 minutes across four models. The two CSVs preserve nine decimal places from the artifact. Weighting the date rows by 50, 50, 50 and 48 charts reproduces every overall metric within 0.000001. A separate local replay verified the archive checksum, matched the original quarterly records and reproduced both tables from saved vectors. To repeat the check with the seven-day monthly-audit artifact extracted under `work/monthly`, run

```bash
python -c 'from pathlib import Path; from experiments.shuffle import compare; compare(Path("work/monthly"))'
```
