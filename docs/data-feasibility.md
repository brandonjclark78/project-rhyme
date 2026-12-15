# Can we test the idea with free data?

**First assessment · December 14, 2026 · No dataset selected**

We can test the software with artificial examples and explore chart matching with public price histories. I haven't verified a free source that reproduces the authors' full set of stocks and dates. The missing companies matter as much as the missing years. If a dataset leaves out companies that failed, a search for stocks that bounced back after a drop could look unusually good.

## What the authors used

[When Price Charts Rhyme, version 1](https://arxiv.org/abs/2611.23723v1), sections 2.1–2.3 and Appendix A, describes daily records from the Center for Research in Security Prices (CRSP). The authors used US common stocks on NYSE, AMEX and Nasdaq. They excluded depositary receipts, companies incorporated outside the US and observations with abnormal trading status.

They built the initial library from 1993–2000 and tested on 2001–2025. Table 1 reports 4,569,085 stock-week observations. Matching that count would be a useful first check. It wouldn't establish that we selected the same stocks.

| Input | What we need to check |
| --- | --- |
| Prices and volume | Daily open, high, low, close and volume. Rebuild prices from total returns as in section 2.1 and verify split and dividend dates. Avoid adjusting twice. |
| Identity and eligibility | Follow a security through ticker changes. Determine its exchange, share type, country of incorporation and trading status on each date. |
| Stocks that disappear | Keep companies that later failed. Record how final returns, suspensions and missing days are handled. Never choose today's candidates using next week's availability. |
| Timing | Search on the last trading day of each week. For every match, the following five market sessions must have ended by the query date. Use the exchange calendar, including holidays. |
| Company size | Obtain market capitalization as of each date to reproduce size weighting, screens and the paper's trading cost assumptions. |
| Later tests | Price bars alone cannot reconstruct buyer- and seller-initiated volume (Figure 7) or securities lending fees and analyst forecasts (Table 9). Check these separately before Phase 3. |

## Options worth investigating

This is a review of published descriptions. No data files have been inspected or licensed.

| Source | What it offers | Decision |
| --- | --- | --- |
| [CRSP through WRDS](https://wrds-www.wharton.upenn.edu/pages/about/data-vendors/center-for-research-in-security-prices-crsp/) | Closest match. CRSP documents [permanent security identifiers and delisting records](https://www.crsp.org/crsp_pdf/crsp-us-stock-indexes-databases-data-descriptions-guide-crspaccess/). | [Subscription access](https://wrds-www.wharton.upenn.edu/pages/classroom/accessing-data-via-the-wrds-api-and-excel/) is unconfirmed. No verified price within budget. Ask whether a researcher with licensed access could run our scripts and share permitted aggregate checks. |
| [Kaggle · Huge Stock Market Dataset](https://www.kaggle.com/datasets/borismarjanovic/price-volume-data-for-all-us-stocks-etfs) | Listed as CC0. Daily bars adjusted for splits and dividends, last updated in 2017. | First candidate for a free demonstration. Separate funds from stocks and audit missing companies. Cannot test any of the 2018–2025 period in Table C.7. |
| [Kaggle · US historical stock prices](https://www.kaggle.com/datasets/tsaustin/us-historical-stock-prices-with-earnings-data) | Over 7,000 stocks and about 20 years, with uneven update dates. The listing gives the license as unknown. | Insufficient for the full period. Keep out of public artifacts unless rights are clarified. |
| [Massive](https://massive.com/knowledge-base/article/how-much-historical-stock-data-does-massive-have) | Listed US stock bars start in September 2003 even with full history. | Skip a paid subscription for this purpose. It cannot supply the original training period or early test years. |

## First reproduction checks

These are the authors' published values. We have no experimental results yet. For Tables 2–4 the comparison below uses 1,000 neighbors, equal weights and gross annualized arithmetic returns. The spread is the top tenth's return minus the bottom tenth's return.

| Paper target | Test to implement | What could prevent a comparison |
| --- | --- | --- |
| Table 1 · 4,569,085 observations | Count eligible stock-weeks by year and record exclusions | Different listing histories or eligibility rules |
| Table 2 · pretrained model, 26% spread, 2.81 Sharpe | Rebuild the 20-day charts, retrieve dated matches and rank stocks weekly | Different price adjustments, stock coverage or chart rendering |
| Table 3 · fine-tuned model, 85% spread, 6.37 Sharpe | Train on 1993–1999, validate on 2000 and freeze before evaluation | Missing training history or settings |
| Table 4 · top 57%, bottom −28% | Reconcile each side with Appendix D.3 before comparing the spread | Unknown differences in return definitions or sample |

## Next decision

Start with a no-cost audit of the first public candidate. Record the file version, first and last dates, missing sessions, duplicates, price adjustments and evidence of delisted stocks. Mark unknowns explicitly. Keep the original method as the reference. Agree on any substitution and comparison thresholds before measuring performance.

The most useful early question for the authors is whether they can share their selection rules, handling of delistings and annual counts after each filter. Those checks could help us locate differences without requesting raw licensed data. No outreach has been sent.
