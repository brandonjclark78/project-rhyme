# Research plan and estimates

See [current status and evidence](STATUS.md) for the interim results and remaining deliverables. The original time estimates below are retained. Actual human effort has not been measured.

The study has three reproduction phases. The feasibility review comes first. Independent experiments and publication follow the reproduction. Author outreach is on hold. First use the paper, public documentation and independent tests. Record unresolved questions and their effect. Brandon decides whether any remaining gap warrants contact.

## Effort and timing

These are initial estimates of hands-on human time with AI assistance. They include review and troubleshooting. They exclude unattended compute, waiting for data access and author replies. At five hours a week, 65–120 hours would take roughly 13–24 weeks before those delays. That pace is an illustration, not a commitment.

| Milestone | Estimated hours | Actual hours | What marks completion |
| --- | ---: | ---: | --- |
| Feasibility review | 5–10 | — | Data, tools, costs, missing details and design documented |
| 1 · Pretrained model | 12–20 | — | A repeatable baseline and comparison with the paper |
| 2 · Fine-tuned model | 15–30 | — | Measured change from the baseline under comparable conditions |
| 3 · Supporting findings | 18–35 | — | Supporting tests assessed and remaining gaps explained |
| Independent comparison | 5–10 | — | Visual and numerical searches compared on the same data |
| Report, demo and article | 10–15 | — | Public materials tested and article reviewed together |
| **Total** | **65–120** | **—** | |

A dash means unmeasured. Record actual time in the [journal](RESEARCH_LOG.md). After each milestone, explain differences and update the remaining forecast without erasing the original.

## Feasibility review

Start a table with one row per result we want to check. Record the paper section, required inputs, implementation, test, result and any differences. Start with Tables 2–4 and Appendix A.

Compare accessible data against the study's CRSP history, including delistings, corporate actions and the dates each stock was eligible. Compare hosted compute options and estimate storage, runtime and cost from a small trial. Draw the proposed architecture and record why each major tool was chosen. Flag any trade-off that changes the method or costs money before proceeding.

### Phase 2 feasibility

[The first training benchmark](docs/alignment.md) ran on a free CPU runner. Validation loss fell, but uniform weights achieved almost the same reduction. [Three matched shuffles](docs/shuffle.md) each produced a smaller average rank gap than training on real returns. [Monthly training](docs/monthly.md) beat two of three shuffles by the matching measure, with a small lead over their average. The evidence remains inconclusive. [A three-date forecast check](docs/dated-forecasts.md) verified historical cutoffs within the 2000 validation sample. The average lead over shuffled training depended on November. The [weekly test](docs/weekly-results.md) covered 143 usable weeks in 2001–2003. The trained model trailed the original on average. The interval included zero. A simple reversal rule led the comparison. The [follow-up on reversal](docs/beyond-reversal.md) found no clear benefit from adding vision to that rule on the same weeks.

### First independent check

[Timing notebook](notebooks/00_timing_check.ipynb) · [Open in Colab](https://colab.research.google.com/github/brandonjclark78/project-rhyme/blob/main/notebooks/00_timing_check.ipynb) (main branch after merge)

The default CPU check uses one historical sample and synthetic vectors. It verifies the five-session eligibility boundary, including a deliberately invalid perfect match, and checks that changing future prices leaves the result unchanged. The optional two-image model check is separate. Neither measures forecasting performance.

## The three phases

1. **Establish the baseline.** Use the original pretrained DINOv2-S model with 20-day charts. Search a daily historical library each week. Test that every match's five-day outcome was known by the query date. Compare the published stock rankings and portfolio results where available. Label small demonstrations separately.
2. **Test the effect of training.** Follow the paper's 1993–1999 training, 2000 validation and 2001–2025 evaluation periods wherever possible. Document missing settings and compare the two models using identical inputs and dates.
3. **Check the broader findings.** Map the supporting studies, including alternative models, statistical controls, trading costs, changes over time and the authors' explanation of what the model learned. Report which findings we could reproduce, which remain open and why.

[Liquidity comparison](docs/liquidity.md) · Two measures from Appendix D gave inconclusive results within the 50-company sample. The seven-factor test and the question of how well we covered less liquid stocks remain open.

For each phase, save the configuration, data source, code version, tests, estimated and actual costs, and a plain-language verdict. A blocked test stays open.

## Follow the surprises

Record unexpected results as they happen. For a promising lead, explain why it matters, propose the smallest useful test and estimate its cost. Bring it to Brandon for a decision before expanding the scope. Keep the original test intact.

**Correction from the paper review.** My AI assistant initially described a search using the underlying numbers as an independent addition. [Appendix B.6 and Table B.5](https://arxiv.org/abs/2611.23723v1) already compare raw numbers, text and images. [The equal-weighted comparison of numbers and charts](docs/numeric-vs-vision.md) found no clear visual advantage on our smaller sample. The text and capped value-weighted comparisons remain open. The authors report equal-weighted Sharpe ratios of 2.47 for raw numbers and 2.81 for pretrained DINO. Those figures alone do not establish that the difference is reliable. Table C.4 also compares retrieval with direct prediction using the same image features.

The [independent scaling experiment](docs/chart-scaling.md) changed how the numbers were scaled while holding search and dates fixed. Scaling both price and volume within each chart lowered the observed Sharpe ratio. The interval included zero. Keep historical scaling as the benchmark.

## Share the work

Publish a reusable repository, a one-click Colab demonstration and a GitHub Pages site where visitors can inspect matched charts and their outcomes. Provide a full report covering the method, evidence, limitations, cost and recommendation.

Draft a separate article for LinkedIn and the authors. Brandon and the AI assistant will review the evidence, wording, figures and conclusions together in detail. Keep drafts private until Brandon approves publication. Sending anything to the authors requires separate approval.

[Archive coverage audit](docs/archive-coverage.md) · Our sample rarely entered the least liquid fifth of the available archive on the same dates. The archive itself had usable data for only 321–357 names per date. Broader historical universe coverage remains unresolved.

[Broader data decision](docs/data-source-decision.md) · Verify platform access and historical coverage before another forecast or training run. Free and paid options remain unvalidated.
