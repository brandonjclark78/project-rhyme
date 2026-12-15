# Can we teach the model which charts belong together?

**We can train the full encoder on a free CPU runner. This pilot did not show better matching.** We recommend another small control experiment before paying for more compute or evaluating future returns.

[Run log](https://github.com/brandonjclark78/project-rhyme/actions/runs/49559796484) · [Training steps](../results/alignment-training.csv) · [Validation by date](../results/alignment-validation.csv) · [Input coverage](../results/alignment-coverage.csv) · [Run metrics](../results/alignment-metrics.json)

## What we learned

Imagine assigning 197 possible matches a score. The model can avoid a penalty for being confidently wrong by giving nearly the same score to every chart. That strategy can improve the training objective without improving which charts rise to the top.

We tested the same 198 validation charts three ways. Smaller loss means the model's similarity weights come closer to the weights implied by the realized five-session return ranks. Lower rank gaps mean the selected charts had more similar outcomes.

| Validation measure | Original DINOv2-S | After training | Equal weight for all other charts |
| --- | ---: | ---: | ---: |
| Alignment loss | 0.877348 | 0.858532 | 0.858591 |
| Average return-rank gap in the closest ten, percentile points | 33.06 | 33.56 | 34.18 across all pairs |
| Average cosine similarity | 0.95239 | 0.99829 | — |
| Average within-query spread of similarities (standard deviation) | 0.01533 | 0.00064 | — |

Training lowered loss by 2.14%. Giving every candidate equal weight captured **99.68% of that reduction**. The variation in similarity scores shrank by 95.8%. The ten closest matches were slightly farther apart in return rank after training, by about half a percentile point.

This is consistent with the model learning to be less selective. Small score differences can still preserve useful rankings. We cannot establish a cause or claim that the original paper has this problem. Four validation dates, a single random seed, a small survivor sample and guessed training settings all limit the result.

### Next decision

Keep the evaluation period sealed. First compare the same starting checkpoint under real return ranks and ranks shuffled within each training date, using identical batches and the same update schedule. Include the uniform control. Decide the settings and evaluation rules before the run. Preserve evidence of the model's ability to distinguish charts alongside the loss. Seek approval for this additional experiment and any expense. If we proceed to forecasts, retain the selected checkpoint and use it to encode both historical and query charts.

## What it cost

| Item | Observed or estimated |
| --- | --- |
| Spending | $0. No paid service or author contact. |
| Original model | 22,056,576 parameters |
| Training | 1,344 charts across 28 dates, 42 updates, 259.12 seconds on CPU |
| Validation | 198 charts across four dates in 2000, excluded from updates |
| Peak process memory | About 4.79 GiB on the Linux runner |
| All available daily rows in this sample | 94,977 over 1993–2000, including validation. Roughly 5.1 CPU hours at the measured training rate if all rows were processed at training speed. This is a scale estimate only. |

The time above excludes package installation, data preparation and validation. At about 5.2 examples per second, one million training examples would take about 54 hours on comparable hardware. The paper describes 24.2 million **out-of-sample** charts in its visual atlas. Storing those 384-value vectors as 32-bit floats takes about 37.2 GB per encoder before indexes and metadata. This is not a count of training examples.

A [free Colab GPU](https://research.google.com/colaboratory/faq.html) is a possible next benchmark if available. The [RunPod 4090 listing](https://www.runpod.io/gpu-models/rtx-4090) showed $0.89 per hour for Secure Cloud when checked. Four hours would be $3.56 for compute alone. No GPU throughput was measured, so four hours is an illustration, not a completion estimate. First measure a short free run before considering a rental. Extra compute cannot restore the missing historical securities or numerical settings.

## What we could reproduce

[When Price Charts Rhyme, version 1](https://arxiv.org/abs/2611.23723v1) describes the loss in equations 5–8, the time split in Appendix A.2 and the workflow in Figure A.2. Table 2 and Table 3 report gross equal-weighted spread Sharpe ratios of 2.81 and 6.37 with 1,000 matches. Those are later portfolio results. This exercise checks the earlier training step.

| Decision | Paper | Feasibility run |
| --- | --- | --- |
| Images | Normalized prices, volume, moving average | Existing Project Rhyme renderer, 224 × 224 with no center crop |
| Encoder | DINOv2-S, full update | [Frozen starting revision](https://huggingface.co/facebook/dinov2-small/tree/ed25f3a31f01632728cabb09d1542f84ab7b0056), all parameters offered to AdamW |
| Rank | Next five trading sessions within the original date | Average ties, scale ranks to 0–1 among eligible sample companies before mixing dates |
| Loss | Minimize KL from target neighbors to visual neighbors, excluding self | Same calculation, using normalized final CLS vectors and the two temperatures below |
| Schedule | One pass, linear warmup then cosine decay | One seeded shuffle, mixed dates, AdamW, 10% warmup then cosine decay |
| Training | 1993–1999, original US CRSP cross section | Same years, a 50-name pool and four dates per year |
| Selection | Hyperparameters and checkpoint chosen on complete 2000 validation data | One fixed configuration and the final step. Compare both encoders on four 2000 dates. No tuning or checkpoint search |
| Forecast evaluation | Re-encode history and queries for 2001–2025 | Deferred. No evaluation of post-2000 outcomes here |

### Where the assumptions enter

We used the previous [50 symbols](../experiments/holdout.py) and the [public price archive](https://www.kaggle.com/datasets/borismarjanovic/price-volume-data-for-all-us-stocks-etfs). Its retrospective adjustments and survival bias limit comparability. The eligible pool varies by date. Historical ranks therefore differ from ranks across the full US market. The sample cannot establish access to CRSP or a faithful market universe.

We targeted the first XNYS session on or after the 15th of February, May, August and November. The first input check stopped before training because only one company qualified on November 15, 1999. We added a fallback before the successful run. For a target with fewer than ten names, look up to 40 sessions either way within the quarter for the closest date with ten or more, preferring earlier ties and requiring the label to end in the same year. The only change was November 8, 1999 (49 names). This is a retrospective sampling choice because availability includes future closes. Do not use this fallback in a forecast backtest. Charts may draw on late 1992 for warm-up. Each chart needs 39 positive closes, complete positive bars for 20 sessions and five later closes. Labels must end in the same year as the query. The held-out calculation treats the entire 2000 subset as one comparison group for both encoders. The validation rows describe query dates within that group.

Appendix A.2 does not supply the numerical settings needed for an exact training run. We chose a maximum batch size of 32 with near-equal batches, seed 42, rank temperature 0.10, image temperature 0.07, peak learning rate 0.00001, weight decay 0.01 and gradient clipping at norm 1. These choices are engineering assumptions. They are not attributed to the authors. The two temperatures set how strongly each distribution favors very close matches.

The single-pass training log records loss and gradient norm before clipping for each batch. Losses from different batches have different comparison sets. Only compare the two validation losses directly.

### How we check it

The [audit](../experiments/check_alignment.py) uses NumPy to reconstruct the ranks from the recorded returns, checks the date boundaries and recalculates the loss from both sets of 384-value validation vectors. This checks the calculation, not the original data vendor or the image encoder independently.

The uniform control gives every other example equal weight. The ten-neighbor check asks how far apart the matched examples' realized percentile ranks are, on average. Lower gaps mean closer ranks. Neither diagnostic was used to tune the model. They are exploratory checks within validation, with no historical retrieval cutoff. They must not be interpreted as forecasts.

### Reproduce

Use a fresh Python 3.12 environment at the repository root and install the packages listed in [the CPU workflow](../.github/workflows/alignment.yml). A local copy of the original archive may be placed at `work/stocks.zip`. Otherwise the script downloads it.

```bash
python -m unittest discover -s tests -v
python -m experiments.alignment
python -m experiments.check_alignment
```

The benchmark saves the inputs needed to audit the validation calculation under `work/alignment/`. It does not retain deployable model weights. The original job kept audit files for one day. The [shuffled-return follow-up](shuffle.md) keeps them for seven days. The small tables in Git record the run after the temporary files expire. Training can vary by processor and numerical library.
