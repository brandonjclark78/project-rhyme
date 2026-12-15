"""Cross-check all estimates using a partial sort and an independent scoring path."""
from pathlib import Path

import numpy as np
import pandas as pd

from experiments.neighbor_counts import COUNTS


def verify(work=Path("work")):
    table = pd.read_csv(work / "neighbor-scores.csv")
    weekly = pd.read_csv(work / "neighbors-weekly.csv").set_index("date")
    with np.load(work / "panel.npz", allow_pickle=False) as data:
        symbols = sorted(set(data.files) - {"dates"})
        dates = data["dates"].astype(str).tolist()
        prices = np.column_stack([data[s]["close"] for s in symbols])
    bank = np.stack([np.load(work / (s + ".npy"), allow_pickle=False) for s in symbols], axis=1)
    changes = (prices[5:] - prices[:-5]) / prices[:-5]
    discrepancies = []
    for date, entries in table.groupby("date"):
        t = dates.index(date)
        assert dates[t+5] == weekly.loc[date, "end"]
        entries = entries.set_index("symbol").sort_index()
        assert list(entries.index) == symbols
        np.testing.assert_allclose(entries.actual, changes[t], atol=1e-12)
        y = changes[38:t-4].ravel()
        dots = bank[t-38] @ bank[:t-42].reshape(-1, 384).T
        assert dots.shape == (len(symbols), len(y))
        # Locate each cutoff without sorting the whole library. Resolve equal
        # scores by original row order, including the exact boundary.
        for i, sims in enumerate(dots):
            partition = np.partition(sims, [len(y)-k for k in COUNTS])
            for k in COUNTS:
                limit = partition[-k]
                above = np.flatnonzero(sims > limit)
                tied = np.flatnonzero(sims == limit)[:k-len(above)]
                assert len(above) + len(tied) == k
                estimate = (y[above].sum()+y[tied].sum())/k
                discrepancies.append(abs(estimate-entries.iloc[i][str(k)]))

    assert len(discrepancies) == 157*20*len(COUNTS)
    print("Checked", len(discrepancies), "max absolute difference", max(discrepancies))
    if max(discrepancies) > 1e-10:
        raise ValueError("Inspect score differences and near-ties before interpreting results")
    outcomes = table.pivot(index="date",columns="symbol",values="actual")
    for k in COUNTS:
        signals = table.pivot(index="date",columns="symbol",values=str(k))
        ranks = signals.rank(axis=1,ascending=False,method="first")
        gap = (outcomes.where(ranks<=2).mean(axis=1)-outcomes.where(ranks>=19).mean(axis=1))*100
        np.testing.assert_allclose(gap,weekly[f"k{k}"],atol=1e-9)
        rho = signals.rank(axis=1).corrwith(outcomes.rank(axis=1),axis=1)
        np.testing.assert_allclose(rho,weekly[f"rho{k}"],atol=1e-9)
        omissions = {}
        for name in symbols:
            sub = signals.drop(columns=name).rank(axis=1,ascending=False,method="first")
            omissions[name] = (outcomes.where(sub<=2).mean(axis=1) -
                               outcomes.where(sub>=18).mean(axis=1)).mean()*100
        print(k, "excluding best week", gap.nsmallest(len(gap)-1).mean(),
              "omission range", min(omissions.values()), max(omissions.values()))


if __name__ == "__main__":
    verify()
