# Choosing data for a broader reproduction

Reviewed December 18, 2026. This updates the [initial feasibility review](data-feasibility.md) after the [archive audit](archive-coverage.md). These are provider descriptions and access requirements, not validated replacement datasets. No account, purchase or provider contact was initiated.

The next useful step is a small access and coverage test. More training on our 50 companies will not resolve the coverage question. Keep the current experiments as a limited public-data reproduction.

| Route | Historical coverage advertised | Cost and practical fit | Decision |
| --- | --- | --- | --- |
| QuantConnect hosted data | Listed and delisted securities from January 1998 | Free cloud candidate. Execution and data stay on its platform. Free research access needs confirmation. | First choice for an access test, not yet a working replacement |
| Sharadar full Prices history | Listed and delisted stocks from December 1997 | $39/month. Usage rights for a career showcase need clarification. | Affordable paid candidate after clarification and approval |
| Norgate US Platinum | Active and selected delisted securities back to 1990 | $346.50 for six months, plus a Windows-based data workflow | Exceeds the $100 budget |
| CRSP through licensed access | The source used by the paper | No verified individual price within budget | Closest reproduction, access unresolved |

## What each route changes

**QuantConnect.** Its [dataset description](https://www.quantconnect.com/data/algoseek-us-equities) covers a much broader universe than our archive and excludes OTC trades. The [security master](https://www.quantconnect.com/data/quantconnect-us-equity-security-master) handles historical corporate actions. [Universe history](https://www.quantconnect.com/docs/v2/research-environment/universes) offers an alternative to selecting today's surviving tickers.

The [tier documentation](https://www.quantconnect.com/docs/v2/cloud-platform/organizations/tier-features) describes a free research node, while the [upgrade comparison](https://www.quantconnect.com/upgrade) has a conflicting research entry. Confirm the actual account entitlement. Free access does not imply permission to download the data into Actions.

Under [terms section 2.6](https://www.quantconnect.com/terms), data and reconstructable derivatives stay hosted. Own code and qualifying strategy summaries may leave. We should not export bars, chart images, vectors or stock-level audit files as we did with the public archive. That changes the public evidence we can provide. Evaluate this route in the hosted environment before estimating its full runtime.

**Sharadar.** The [Prices page](https://sharadar.com/prices) advertises $39/month for full history, corporate actions and security metadata. One month leaves $61 of the budget before any other charges. The free sample covers recent Dow companies and does not solve our historical coverage problem.

The [personal license](https://sharadar.com/terms) distinguishes own research from professional use. Because this project explicitly supports Brandon's career, obtain written clarification before treating that license as suitable. Non-reconstructable research outputs may be retained. With fewer than twelve paid months, downloaded data generally must be deleted within 30 days of termination. A $39 payment would not buy permanent possession of the source history. An appropriate license would allow a code-driven cloud workflow, subject to its data-handling limits.

**Norgate.** The [package comparison](https://norgatedata.com/stockmarketpackages.php) puts Platinum's 1990 history and delisted coverage above budget. The [trial FAQ](https://norgatedata.com/data-package-faq.php) limits evaluation history to two years. Keep it as an alternative if the budget changes. Its [access model](https://norgatedata.com/) uses a Windows database, which also changes our workflow.

## Access check attempted December 18, 2026

The live terminal at https://www.quantconnect.com/terminal returned HTTP 403 with the message "Forbidden. Calls to this URL are not allowed." from the execution environment. The browser could not reach the application. This does not establish an account entitlement failure or a denial by QuantConnect itself. No sign-in, data query, model batch or new backtest was executed. The plugin directory had no QuantConnect connector available.

PR 25's merged report, code, inventory and all saved result files matched its reviewed commit. PR 26's roadmap link to this decision was restored after conflict resolution. The live access test remains the next technical dependency. No purchases or additional spending.

## Account access requirement observed

After creating an account and opening a notebook, Brandon received REF #IdVrfy01. QuantConnect required a billing card or verified identity before a free research notebook could run. Email verification alone was insufficient. The free research path is conditional on that additional step. A paid subscription has not been approved or purchased.

See [current project status](../STATUS.md) for the evidence map and remaining work. Grant outreach is on hold at Brandon's request.

## Small test before another forecast run

1. Confirm access without a purchase. Record the platform, entitlement and version. Report only permitted outputs.
2. Inspect the historical universe on January 5, 2001, August 16, 2002 and December 26, 2003. These span our comparison and include an archive gap. Count listed names and determine whether exchange, common-stock status and incorporation can be identified as of each date. Record unavailable filters.
3. Check representative split, dividend, ticker-change and delisting cases inside the data environment. Verify security identity and the final outcome. Do not assume that including a delisted ticker supplies a valid delisting return.
4. Recalculate liquidity using the same lookback, with the source's adjustment conventions documented. Compare the archive's 321–357 eligible names per date with the replacement's eligible counts. Keep price history gaps in the session calendar.
5. Time one batch of rendered charts through the pinned original DINOv2-S model. Record download access, memory, inference time and storage. No model training or forecast evaluation is required for this step.

Pass means the requested historical universe and corporate actions can be inspected and the model batch can execute under the actual entitlement. Failure should identify the specific missing field, date, library or access requirement. Do not call a vendor-coverage claim a completed validation.

## What a successful access test would enable

Neither QuantConnect nor Sharadar supplies the full 1993–1999 training period. They could support the paper's rolling eight-year retrieval variation with a later evaluation start, as discussed in the earlier review. That is a distinct pretrained-model test and needs a fixed universe, dates and forecast rules before scoring. It cannot reproduce the original return-alignment training.

Our recommended sequence is hosted access verification, broader universe coverage, then a costed forecast design. The full CRSP reproduction remains open. No new forecast results support changing our conclusions yet.

## Proposed clarification if a provider response becomes necessary

For Sharadar, describe an individual's unpaid public GitHub project, career-showcase purpose, planned model training, derived statistics, illustrative charts, cloud processing and deletion schedule. Ask which license applies and what may remain public after cancellation. This is a draft topic list. No message has been sent.
