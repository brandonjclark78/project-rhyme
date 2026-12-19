# QuantConnect access test

[Open the empty notebook](../notebooks/quantconnect_access.ipynb). Status is **prepared; successful execution on QuantConnect remains unverified**. We checked the code's syntax locally. The environment cannot currently reach the QuantConnect terminal.

The notebook makes three small checks. It requests historical universe collections around January 5, 2001, August 16, 2002 and December 26, 2003. It requests one stock's daily OHLCV history with fill-forward disabled and raw normalization explicit. Finally, it loads our pinned DINOv2-S checkpoint and times a two-image synthetic batch.

## Confirmed access gate

In Brandon's session, attempting to start a notebook returned REF #IdVrfy01. The platform stated that a free-plan notebook requires a billing card on the organization or a verified identity. The account's email was verified, but that alone did not enable execution. Kernel selection also prompted for a QuantConnect research server.

This is observed account behavior, not a completed runtime test. No card, identity-verification completion or paid-plan selection is recorded in the project. Do not infer authorization to purchase from opening this notebook.

## Run location and access

This code depends on QuantConnect's Research environment and data entitlement. It is not intended for Colab or our Actions jobs. Import the empty notebook into a QuantConnect Research project with a Python environment that provides the required packages. Check the account's actual research entitlement and free resources before execution. No subscription change is made by the notebook. If a request or model download fails, preserve the failing stage as an unresolved access issue. Do not claim a successful preflight from local syntax checks.

The earlier [data-source review, PR 26](https://github.com/brandonjclark78/project-rhyme/pull/26) describes the account and publication questions. It is still a separate review. The live terminal returned HTTP 403 with an execution-environment restriction before login. That did not test the user's account.

## What to inspect inside QuantConnect

Universe response times may be delivery times rather than the market session being measured. Inspect the full timestamps. Count the names on each date, then check stable security identifiers and the availability of historical exchange, share type and incorporation fields. We request the full available universe rather than selecting today's tickers or only liquid names.

Do not assume a nonempty universe contains precisely the paper's common-stock population. The single-stock price test cannot establish delisting coverage, adjustment correctness or complete exchange-calendar history. The notebook leaves those validations open. Before forecasting, verify at least one split, dividend, ticker change and delisting case against the provider's documented treatment and build the actual chart eligibility on market sessions.

The synthetic batch checks library availability and checkpoint loading. It cannot provide a reliable estimate for encoding an entire market. Record the actual environment versions and repeat with representative charts inside the platform before estimating scale.

## Keeping the repository reproducible

The repository stores source code and an empty notebook. Provider observations stay inside QuantConnect. Do not download an executed notebook containing its data, historical universe snapshots, rendered price charts or embeddings. Its [terms, section 2.6](https://www.quantconnect.com/terms), limit data export and distinguish own code and qualifying strategy summaries. The notebook makes no file or network export of provider data. Any later published result must follow the applicable terms.

A completed access test would justify designing the coverage validation. It would not supply 1993–1997 history or reproduce the original return-aligned training. There is no new forecast result and no new cost.

## Sources checked December 18, 2026

- [Universe history API](https://www.quantconnect.com/docs/v2/research-environment/universes)
- [Daily equity history and normalization](https://www.quantconnect.com/docs/v2/research-environment/datasets/us-equity)
- [PyTorch in Research](https://www.quantconnect.com/docs/v2/research-environment/machine-learning/popular-libraries/pytorch)

## Local review

Each code cell compiles in Python, every cell has a stable identifier and the notebook has no outputs or execution counts. The pinned model revision matches our original renderer experiment. The platform-specific API calls and model download have not been executed here.
