# Where do our stocks sit in the public archive?

**Our sample reaches very little of the archive's least liquid stocks.** Only 106 of 7,093 selected stock observations (1.49%) fell in the hardest fifth by Amihud. By dollar volume, it was 129 observations (1.82%). A sample matching the archive distribution would have about 20% in each fifth.

| Same-date measure | Median percentile of our sample | Share in hardest fifth |
| --- | ---: | ---: |
| Amihud, higher means less liquid | 19.6th | 1.49% |
| Dollar volume, lower means less liquid | 77.0th | 1.82% |

The archive contained 7,195 stock ticker files, but only 321–357 stocks had usable records on a typical scoring date. Across 143 dates we found 50,015 eligible stock observations. Our 50 selected companies accounted for 7,093. Empty files remained in the inventory. No future returns entered the eligibility calculation.

**Interpretation.** This supports a coverage concern within this archive. It cannot place our sample precisely in the full historical US market. The small comparison pool also exposes how limited the archive is for these years. We cannot identify the authors' eligible US common stocks reliably from filenames alone. Historical revisions, missing securities and survivorship remain unresolved.

This audit does not show what the model would earn among the omitted stocks or explain why our fine-tuning results differ. A broader forecast test needs a defensible historical universe before additional training. Keep the current results as findings about our selected population.

[Inventory](../results/archive-coverage/inventory.csv) · [Our sample's percentiles](../results/archive-coverage/selected.csv) · [Weekly coverage](../results/archive-coverage/weekly.csv) · [2001 comparison pool](../results/archive-coverage/population-2001.csv) · [2002](../results/archive-coverage/population-2002.csv) · [2003](../results/archive-coverage/population-2003.csv)

The [Actions run](https://github.com/brandonjclark78/project-rhyme/actions/runs/49726338374) completed at $0 additional cost. A separate local audit checked the sorted distributions using binary searches and reproduced all percentiles and weekly shares. Run `python -m experiments.check_coverage` with Python 3.12, NumPy and pandas. The complete archive audit can be rerun with the **Archive liquidity coverage** workflow. The first attempt encountered empty files. The reader was corrected to retain them in the inventory and skip their calculations.

## Original plan

Audit the 143 dates and 50-stock measures from the liquidity test. Compare against all usable .us.txt files in the archive's stock folders, excluding ETF folders. This is an archive coverage check. Listing type, exchange, delistings and foreign incorporation cannot be reliably screened from these files. It is not the paper's CRSP universe.

Before calculating outcomes, require 21 positive finite closes and 20 positive finite volumes ending at the query close. Calculate the same 20-session Amihud and dollar-volume measures. Do not screen on later returns. Deduplicate identical ticker files, fail on conflicting copies, and retain a file inventory and hashes.

For each stock-date report its midpoint percentile in the eligible archive distribution. Higher Amihud and lower dollar volume indicate harder trading. Report the fraction in the hardest fifth on each measure and the archive count each week. Verify the selected stocks' measures against PR 24 before interpreting coverage.

The earlier chat comparison with the paper's Table 1 was conditional on units and construction. The paper does not fully specify those details. Do not present the claimed 33-fold gap or the cross-paper percentiles as established measurements. Same-date archive percentiles avoid that particular comparison, while the archive's own selection bias remains.

Use standard public CPU runners. No model training. Estimated cost $0.
