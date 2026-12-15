# Project Rhyme · Research charter

## What makes this interesting?

Imagine you could remember every stock chart you'd ever seen, along with what happened next. You could look at today's chart and instantly recall thousands of similar ones. Would that make you any better at predicting what comes next?

I want to test one version of that idea. The authors of [*When Price Charts Rhyme*](https://arxiv.org/abs/2611.23723v1) turn charts into lists of numbers called vectors. That lets a computer search for visually similar charts and look up what happened afterward.

My question is whether those past outcomes help identify which stocks will do better than others over the next five trading days. A convincing visual match alone tells us very little about that.

## Why try this as an outsider?

I'm an enterprise architect. I'm curious how far modern AI can help someone outside quantitative finance get with a specialized research question. Can I use it to understand the study, spot a gap, build a test and contribute something the authors or another researcher can use?

I'll publish the work needed to check my conclusions, including where AI saved time, where it made mistakes and how I checked its work. A well-documented failed reproduction can be useful too.

## What would count as evidence?

I'll assess three questions separately.

| Question | Evidence I'll look for |
| --- | --- |
| Did I follow the method? | A side-by-side record of the paper's steps, my implementation, tests and differences. |
| Did the numbers agree? | Published and observed results on comparable samples, with the size of the gaps and uncertainty. |
| Is the approach promising? | Whether higher-ranked stocks tend to outperform lower-ranked ones on unseen dates, how consistently that happens and how sensitive the result is to timing and costs. |

Before running each test, I'll record what I'll measure, what would count as close agreement and what would leave the question open. I'll distinguish a result that challenges the paper from one that simply used different data. Each conclusion can support the finding, challenge it or remain inconclusive.

## Boundaries

- Reproduce the paper as closely as possible. Keep new experiments separate. This is a research project with no live trading.
- Provide a small, free browser demo and detailed instructions for the full experiment. Identify any inputs that others may need permission to use.
- Start with free resources. The total spending ceiling is **US$100**. Every expense needs my approval. At each cost decision, compare the free path, the paid path and what each means for the research.
- Document the design, requirements, alternatives and important decisions in plain English. Bring substantial design or method changes to me before proceeding.
- Keep a list of questions for the authors. Work independently as far as possible. If a specific gap remains, document what we've tried and why the answer matters. Contact is on hold unless I explicitly approve it.
- Work can proceed on branches. I'll review merges and decide which unexpected findings deserve separate experiments.

[Research plan and estimates](ROADMAP.md) · [Research journal](RESEARCH_LOG.md)
