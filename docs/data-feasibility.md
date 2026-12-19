# Can we test the idea with free data?

**December 18 update.** See the [current data-source decision](data-source-decision.md). The archive coverage audit exposed a narrow historical pool. Provider access and publication constraints still need validation. Earlier prices and descriptions below are retained as the original review.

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

## A stronger free test from the paper itself

Appendix B.2, Table B.1 tests the pretrained model with only the preceding eight years available for retrieval. At 1,000 matches, the authors report a 22% annualized gross spread and a Sharpe ratio of 2.48 for 2001–2025. Their expanding library produces 26% and 2.81.

**Proposed test, pending approval.** Start with 1998 data and reserve 1998 for chart warm-up and calendar checks. Use full rolling eight-year histories for weekly queries in 2007–2025, including the entire 2018–2025 subperiod. Train nothing. Require that every historical outcome was known on the query date. Validate a small batch first. For the full run, report the shorter period separately. The published figures cover different dates and cannot serve as pass thresholds. Ask for a same-period breakdown if possible.

This preserves a published search rule without inventing a replacement for 1993–1997. It does not recreate the original expanding library, training period or stock selection. A limited demonstration cannot establish the full portfolio results.

### What the free cloud option buys us

[QuantConnect's US Equities feed](https://www.quantconnect.com/data/algoseek-us-equities) includes delisted names from January 1998. Its [daily universe](https://www.quantconnect.com/data/quantconnect-us-coarse-universe-constituents) helps avoid starting with today's survivors. [Free accounts](https://www.quantconnect.com/docs/v2/cloud-platform/organizations/tier-features) include a research node. Its [fundamental data documentation](https://www.quantconnect.com/docs/v2/writing-algorithms/datasets/morningstar/us-fundamental-data) warns that reference and classification fields can reflect current values on historical dates. Verify the original eligibility filters independently.

- Confirm a free notebook can load the exact DINOv2-S weights and process one batch under the platform rules. Measure memory, time and matches per second before estimating scale. No runtime test has been performed.
- Check one split, dividend, ticker change, delisting and holiday week against the documented behavior. Compare counts by year. A delisted name alone does not establish correct final returns.
- Keep platform data on the platform. The [terms](https://www.quantconnect.com/terms) allow source code and qualifying backtest summaries to leave, with restrictions. Do not move bars, reconstructed charts or embeddings into Colab or GitHub. Use synthetic or independently cleared examples for the public demonstration.

### Other options and the cost decision

| Source | Evidence | Implication |
| --- | --- | --- |
| [Morningstar CRSP](https://indexes.morningstar.com/research-data-products/crsp-us-stock-databases) | Subscription inquiry, no published individual price found. An [older CRSP sample guide](https://www.crsp.org/wp-content/uploads/2023/09/CRSP_Sample_Data_and_Software_Guide.pdf) mentions samples by request. | Ask about availability of a one-time research extract or sample and permitted outputs. No assumption of free access. A licensed collaborator running our code remains a separate possibility. |
| [Norgate US Platinum](https://norgatedata.com/stockmarketpackages.php) | Back to 1990 with delisted securities, $346.50 for six months. The [three-week trial](https://norgatedata.com/evaluating-norgate-data.php) includes only two years. | Calendar coverage looks promising. The paid option exceeds the whole budget and still differs from CRSP. |
| [Sharadar Prices](https://sharadar.com/prices) | Listed and delisted securities from December 1997, $39 per month for full history. [Personal terms](https://sharadar.com/terms) restrict professional use, publication and retention. | No advantage on the missing early years. Clarify the public project and retention rights before considering payment. |
| [EODHD](https://eodhd.com/financial-academy/financial-faq/historical-stock-prices-for-delisted-companies) | Vendor describes US delisted histories as mostly starting in January 2000. | Long histories of active stocks alone do not establish 1990s coverage for failed companies. |

## Next decision

Keep the full CRSP reproduction as the target. Spend $0 now. Verify cloud feasibility before deciding whether to approve the shorter test. Preserve the public dataset option for the standalone demonstration.

Questions for the authors or a licensed collaborator, subject to Brandon's approval before contact:

1. Can you share the CRSP release, security filters, treatment of delisting returns and annual counts after filtering?
2. Could you report Table B.1's eight-year results for 2007–2025 on your original data, including the number of weeks?
3. If licensing allows, could you run an independent script and share aggregate checks without transferring underlying records?

No accounts, subscriptions or outreach were initiated. Pricing and access descriptions are a snapshot, not vendor quotes.
