# Research plan and estimates

The study has three reproduction phases. The feasibility review comes first. Independent experiments and publication follow the reproduction.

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

## The three phases

1. **Establish the baseline.** Use the original pretrained DINOv2-S model with 20-day charts. Search a daily historical library each week. Test that every match's five-day outcome was known by the query date. Compare the published stock rankings and portfolio results where available. Label small demonstrations separately.
2. **Test the effect of training.** Follow the paper's 1993–1999 training, 2000 validation and 2001–2025 evaluation periods wherever possible. Document missing settings and compare the two models using identical inputs and dates.
3. **Check the broader findings.** Map the supporting studies, including alternative models, statistical controls, trading costs, changes over time and the authors' explanation of what the model learned. Report which findings we could reproduce, which remain open and why.

For each phase, save the configuration, data source, code version, tests, estimated and actual costs, and a plain-language verdict. A blocked test stays open.

## Follow the surprises

Record unexpected results as they happen. For a promising lead, explain why it matters, propose the smallest useful test and estimate its cost. Bring it to Brandon for a decision before expanding the scope. Keep the original test intact.

After reproduction, compare chart images with a search using the underlying numbers. Hold the stocks, dates, available information, number of matches and scoring rules constant. Report this as an independent experiment.

## Share the work

Publish a reusable repository, a one-click Colab demonstration and a GitHub Pages site where visitors can inspect matched charts and their outcomes. Provide a full report covering the method, evidence, limitations, cost and recommendation.

Draft a separate article for LinkedIn and the authors. Brandon and the AI assistant will review the evidence, wording, figures and conclusions together in detail. Keep drafts private until Brandon approves publication. Sending anything to the authors requires separate approval.
