# Project Rhyme

[Current status and evidence](STATUS.md) · Latest results, limitations, costs and remaining work.

## Why Project Rhyme?

One of the things I've enjoyed most throughout my career is exploring new technologies and figuring out whether they're worth pursuing.

I created Project Rhyme to show how I approach that work, from the initial idea through a working experiment.

I'll start by examining a recent research paper, understanding what the authors discovered, why it matters and where they might have gotten things wrong.

From there, I'll explore different ways to test their findings, compare the tools available, estimate costs, design a solution and build it myself.

Finally, I'll run the experiments, measure the results and share what I've learned, including whether I think the technology is worth further investment.

I'm not a quantitative analyst. I'm an enterprise architect with a healthy curiosity about emerging technology and a desire to understand how things work.

**The research is interesting. The real purpose of this project is to demonstrate how I turn curiosity into an informed technology decision.**

## The research

Inspired by [*When Price Charts Rhyme*](https://arxiv.org/abs/2611.23723), this project explores whether we can independently reproduce, challenge and improve upon the paper’s findings using publicly available data and affordable cloud computing.

## What makes this interesting?

What if you could remember every stock chart you'd ever seen and exactly what happened afterward? Would that make you any better at predicting what happens next?

I want to see whether a computer with that kind of visual memory can pick up useful patterns. I'm also curious how far modern AI can help someone outside quantitative finance contribute to the field.

- [Research charter](PROJECT_CHARTER.md) — What I'm testing and how I'll judge the evidence.
- [Roadmap](ROADMAP.md) — How I'll reproduce the study in three phases.
- [Research journal](RESEARCH_LOG.md) — What I learn, what AI gets wrong and what the work costs.
- [50-company experiment](docs/holdout.md) — How well did visual search work on different companies and dates?
- [Does scaling change what the computer finds?](docs/chart-scaling.md) — We tested what happens when the numbers are scaled like the charts.
