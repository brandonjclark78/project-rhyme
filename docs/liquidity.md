# Does chart matching work better in less liquid stocks?

## Plan before scoring

Follow [*When Price Charts Rhyme*, Section 4.1 and Appendix D.1](https://arxiv.org/abs/2611.23723v1). Tables D.1 and D.2, panels B and C, sort stocks separately by Amihud illiquidity and dollar volume. These are the two measures we can approximate with our archive. Table 9 combines seven measures from 2008 onward. We lack point-in-time shares outstanding for size and turnover, short interest for days to cover, securities lending fees and analyst forecasts. We cannot reconstruct Table 9.

**Question.** Within our 50 stocks, is the return difference between the highest and lowest forecasts larger for harder-to-trade stocks? We cannot use this comparison to infer the returns of omitted companies.

- Reuse PR 18's fixed 143 included weeks in 2001–2003, original and return-trained DINO forecasts and realized five-session returns. Keep the original 1,000 matches. Use reversal and the PR 20 numerical search as contextual checks. No retraining. Confirm the dates, eligibility and price hashes and match the stored outcomes.
- Use the last 20 trading sessions through the forecast close. This is our lookback assumption. The paper does not give every construction detail. Dollar volume is the average daily product of archive close and volume. Amihud is the average daily absolute close-to-close return divided by that day's dollar volume, expressed per million dollars. Archive adjustments can affect these estimates.
- First sort all eligible names into five groups from low to high on each measure, then sort within each group by forecast into five more groups. Assign by midpoint rank, breaking ties alphabetically. Form groups before looking at future returns. Average available outcomes within cells equally. Count missing outcomes and empty cells. Report full grids. For each method and measure compare all five spreads on weeks with both extreme forecast cells observed in every liquidity group. Report the number of weeks. Never replace a missing stock.
- The primary comparison uses the trained model and Amihud. Within each liquidity group subtract the bottom forecast group's return from the top group's. Compare the least liquid group's spread with the most liquid group's spread (Q5 minus Q1 for Amihud, Q1 minus Q5 for dollar volume). Annualize by 52. Show annual results and check whether spreads rise at every step toward less liquidity.
- Use paired circular four-week blocks on the retained weeks, 10,000 draws, seed 42, trimming to the original length. A middle 95% interval above zero supports the predicted direction here. Below zero challenges it. Including zero leaves it open. Other measures and models are descriptive. With roughly two stocks per cell, report uncertainty even if the ordering looks compelling.

This is an exploratory partial reproduction using previously examined weeks. Use standard public GitHub CPU resources only. Estimated additional cost $0.
