# Where do our stocks sit in the public archive?

Audit the 143 dates and 50-stock measures from the liquidity test. Compare against all usable .us.txt files in the archive's stock folders, excluding ETF folders. This is an archive coverage check. Listing type, exchange, delistings and foreign incorporation cannot be reliably screened from these files. It is not the paper's CRSP universe.

Before calculating outcomes, require 21 positive finite closes and 20 positive finite volumes ending at the query close. Calculate the same 20-session Amihud and dollar-volume measures. Do not screen on later returns. Deduplicate identical ticker files, fail on conflicting copies, and retain a file inventory and hashes.

For each stock-date report its midpoint percentile in the eligible archive distribution. Higher Amihud and lower dollar volume indicate harder trading. Report the fraction in the hardest fifth on each measure and the archive count each week. Verify the selected stocks' measures against PR 24 before interpreting coverage.

The earlier chat comparison with the paper's Table 1 was conditional on units and construction. The paper does not fully specify those details. Do not present the claimed 33-fold gap or the cross-paper percentiles as established measurements. Same-date archive percentiles avoid that particular comparison, while the archive's own selection bias remains.

Use standard public CPU runners. No model training. Estimated cost $0.
