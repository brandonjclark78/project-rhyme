# Twenty companies, three years

Does a chart's resemblance to earlier charts help us rank stocks for the next five trading sessions? This is the next scale check after [the four-company pilot](../notebooks/02_cross_section.ipynb). It changes both the companies and the period. We cannot attribute differences between the two runs to either change alone.

[Weekly results](../results/deciles-weekly.csv) · [Research journal](../RESEARCH_LOG.md) · [Original run](https://github.com/brandonjclark78/project-rhyme/actions/runs/49472752834)

## Rules fixed before looking at returns

The study uses the frozen DINOv2-S model and the [paper's](https://arxiv.org/abs/2611.23723v1) 1,000 closest completed examples, with no extra spacing. The 20 deliberately selected tickers are AMZN, BA, CAT, CSCO, CVX, DIS, GE, HD, INTC, JNJ, JPM, KO, MCD, NKE, PEP, PG, UNH, V, WMT and XOM. None appeared in our pilot. All have long histories. The list is selected with hindsight and excludes firms that disappeared.

1. Read [Boris Marjanovic's Huge Stock Market Dataset](https://www.kaggle.com/datasets/borismarjanovic/price-volume-data-for-all-us-stocks-etfs), listed as CC0. Use the adjusted fields directly. Check positive prices and volume, high/low consistency, duplicate dates and every XNYS session from January 2013 through January 13, 2017. Duplicate archive paths must have identical contents.
2. Start with 2013 history. Draw 20 daily price bars with volume and a 20-day moving average. Use 39 observations per image, so even the first bar has its average. Keep the previous pilot's renderer, fixed model revision and normalization. No training.
3. On the last session of each week in 2014–2016, compare each stock with the expanding history available **up to that date**. A candidate's five-session outcome must already be complete. Pool firms, sort by cosine similarity and take the mean outcome of the closest 1,000. Date and then ticker order break equal similarities.
4. Rank the 20 stocks. Compare the next five sessions for the highest two and lowest two, with equal weights within each pair. Use alphabetical order for tied scores. Repeat with the prior five-session losers ranked first.
5. Report the mean weekly difference in percentage points, positive weeks, average Spearman rank correlation and the paired difference between methods. A positive difference between top and bottom favors the ranking. No trading costs or annualized returns. Twenty-six neighboring pairs of weekly outcomes overlap.

## Reproduce the run

Use Python 3.12 in a clean cloud environment with internet access. The initial archive is large. To reuse an existing copy, put it at `work/stocks.zip` under the repository root. Run these commands from that root.

```bash
python -m pip install numpy==2.2.6 pandas==2.3.3 pillow==11.3.0 exchange-calendars==4.13.4
python -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install transformers==4.57.3
python -m unittest discover -s tests
python experiments/deciles.py all
python experiments/audit_deciles.py
```

The [workflow](../.github/workflows/deciles.yml) splits encoding into ten pairs of companies. Each worker reads the same price panel. The single-machine command processes the pairs in order. Keep the generated `work/` directory out of Git. The model and prices may need disk space beyond the archive itself.

The audit rebuilds the calendar, realized changes and reversal scores from the price panel. It recomputes both rankings and summary statistics from the saved scores. It also removes each stock from final scoring in turn, keeping the original matches fixed and taking two names on each side. The sensitivity analysis resamples 13 consecutive weeks at a time, wrapping at the end, using 10,000 draws and seed 42. These additional checks are descriptive.

## Reading the evidence

In the [weekly CSV](../results/deciles-weekly.csv), date is the weekly query and end is the final outcome session. The cross column is the fraction of all selected neighbors from a different company. The vision and reversal columns are spreads in percentage points. Each method also records its top and bottom two tickers and the rank correlation with the realized changes (rho).

The first query had 4,220 eligible charts. The last had 19,300. The fixed 1,000 matches therefore represented roughly 24% of the library at the start and 5% at the end. On average 94.59% of matches were other firms, close to the 95% share of other firms in the balanced library. That proportion alone is not evidence for predictive skill.

## Limits

The original paper covers a much wider universe and longer period. Adjusted prices from a static archive can reflect later corporate actions. We have no independent verification that their construction matches CRSP. With two stocks per group a single company can move a weekly result substantially. The prior-week comparison measures short-term reversal and does not isolate the value of vision relative to every numerical alternative.
