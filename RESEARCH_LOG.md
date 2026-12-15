# Research journal

## Project definition · December 14, 2026

Brandon chose this paper because visual search is an interesting way to use historical data and because he wants to see how closely an independent researcher can reproduce the work on a modest budget.

AI helped interpret the paper and propose a research plan. Brandon narrowed the scope to one study and chose to compare numerical and visual search only after the reproduction. He also asked to track the time spent learning an unfamiliar field.

**An example to verify.** An early AI review flagged a difference between the weekly returns in Appendix D.3 and the annual figures in Table 4. The combined spread appears to agree. Check how each side was calculated, including any adjustments and sample differences, before calling this an error. If the paper doesn't resolve it, add it to the questions for the authors.

No experiments have been run for this entry. Planning time was not tracked. No project purchases recorded. The initial amount available is $100, subject to individual approval.

## First data review · December 14, 2026

[Data feasibility and initial reproduction checks](docs/data-feasibility.md) compares the paper with four possible sources. AI checked the paper and provider descriptions. The first free candidate stops in 2017. The other Kaggle listing has an unknown license, a detail missing from the initial suggestions. Neither has been validated against actual files.

Next, audit the free candidate and look for a way to run the original method with licensed data. No substitution approved. No purchases or outreach. Human effort and time savings remain unmeasured.

## Follow-up on access and cost · December 14, 2026

The original review missed QuantConnect's free hosted history and the paper's own eight-year search in Appendix B.2. Together they suggest a better test than relying on a dataset ending in 2017. A proposed 2007–2025 run changes the dates and data source. It still requires approval, a model-loading test and confirmation of eligible stocks. The public demo needs separate data.

No individual CRSP price verified. No vendor contacted or expenses incurred. No runtime, human effort or savings measurements yet.

## First visual search · December 14, 2026

Can a free hosted CPU run the pretrained model and return dated matches? **Yes, on this small fixture.** [GitHub Actions run 2](https://github.com/brandonjclark78/project-rhyme/actions/runs/49433174388) rendered and encoded 997 candidates and one query in 87.14 seconds. This excludes setup and model download. The first workflow failed during checkout. Selecting the same-repository branch explicitly resolved that problem.

- Input: Matplotlib 3.10.8, goog.npz, 1,047 observations. SHA-256 `400917cf30e6b664f7b0da93d7c745860d3aa9008da8b7f160d2dd12e6a318b1`.
- Runtime: PyTorch 2.8.0 CPU, Transformers 4.57.3, facebook/dinov2-small revision `ed25f3a31f01632728cabb09d1542f84ab7b0056`. No training. [Notebook at the tested revision](https://github.com/brandonjclark78/project-rhyme/blob/631daaf33aa67ef39851972f1d50e3c00f18c051fa6042c281e93d54a2541754/notebooks/01_visual_search.ipynb).
- Query: October 3, 2008. Latest eligible chart ended September 26. The ten closest matches averaged +1.20% over their following five observations. The query stock moved −14.19% through October 10.
- Cross-check: a separate calculation from the same sample confirmed each of the ten outcome dates and rounded returns. The unrounded mean was +1.2048%. The model embeddings were not independently recomputed.
- Surprise: August 24, 25, 28 and 29 of 2006 all appear in the ten matches. Consecutive charts share 19 of 20 bars. A useful future check would count distinct episodes and compare against the unchanged baseline before drawing conclusions about repeated patterns.
- Limits: one company, one query, ten matches, observed rows as sessions and approximate chart rendering. The paper ranks many stocks against one another. This example cannot test that claim. No Colab or QuantConnect runtime was tested.

AI wrote the notebook and workflow, diagnosed checkout and checked the arithmetic. Human review time and time saved are unmeasured. $0 spent on the standard public runner. No outreach.

## How to record future work

For each significant decision or experiment, record the date, question, paper reference, code version, inputs, expected result, actual result and evidence someone else can check. Note who checked it, what AI contributed, any mistakes or corrections, remaining uncertainty and the next decision.

| Effort or cost | What to record |
| --- | --- |
| Human time | Learning, design, coding, testing, review and corrections in separate categories |
| Compute | Platform, hardware, elapsed runtime and any free credits used |
| Spending | Estimate, approval, actual charge, cumulative spending and remaining budget |
| Estimated AI time savings | A range for the same task without AI, why that range is plausible, and confidence in it |

Estimate unassisted effort before starting when possible. For learning time, name the material or skills that would have required study. Subtract all measured hands-on time, including checking and fixing AI output, from the estimated unassisted range. Allow negative savings. Leave the estimate blank when there is no credible basis. Keep these estimates separate from measured results.

Record surprises with a proposed follow-up, likely value, cost and Brandon's decision. Preserve unsuccessful tests and corrections alongside successful ones.
