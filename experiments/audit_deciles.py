"""Recompute ranks and realized returns independently from the experiment files."""
from pathlib import Path

import numpy as np
import pandas as pd


def check_neighbors(work, prices, table):
    """Recompute the nearest-neighbor average using a partial sort."""
    symbols = prices.columns
    x = prices.to_numpy()
    outcomes = (x[5:] - x[:-5]) / x[:-5]
    bank = np.stack([np.load(work / f"{s}.npy", allow_pickle=False) for s in symbols], axis=1)
    errors = []
    for date, rows in table.groupby("date"):
        t = prices.index.get_loc(date)
        q = t - 38
        eligible = bank[:q-4].reshape(-1, 384)
        y = outcomes[38:t-4].ravel()
        assert len(eligible) == len(y)
        similarities = bank[q] @ eligible.T
        scores = rows.set_index("symbol").vision
        for symbol, sim in zip(symbols, similarities):
            threshold = np.partition(sim, -1000)[-1000]
            above = np.flatnonzero(sim > threshold)
            tied = np.flatnonzero(sim == threshold)[:1000-len(above)]
            assert len(above) + len(tied) == 1000
            forecast = (y[above].sum() + y[tied].sum()) / 1000
            errors.append(abs(forecast - scores[symbol]))
    print("Secondary search", len(errors), "estimates, largest difference", max(errors),
          "differences over 1e-10", sum(err > 1e-10 for err in errors))
    # Different BLAS libraries can reorder near-ties. Inspect mismatches.
    assert max(errors) < 1e-10, "Check boundary ties and input precision"


def verify(work):
    work = Path(work)
    with np.load(work / "panel.npz", allow_pickle=False) as panel:
        dates = pd.DatetimeIndex(panel["dates"]).as_unit("ns")
        prices = pd.DataFrame({key: panel[key]["close"] for key in panel.files if key != "dates"},
                              index=dates).sort_index(axis=1)
    table = pd.read_csv(work / "audit.csv", parse_dates=["date", "end"])
    weekly = pd.read_csv(work / "weekly.csv", parse_dates=["date", "end"]).set_index("date")
    # A partial year-end week may finish in the next calendar year.
    expected = prices.groupby(pd.Grouper(freq="W-FRI")).tail(1).loc["2014":"2016"].index
    assert weekly.index.as_unit("ns").equals(expected)
    assert len(table) == len(expected) * 20
    assert not table.duplicated(["date", "symbol"]).any()
    assert (weekly.end.values == dates[dates.get_indexer(expected)+5].values).all()
    assert (table.end.values == weekly.loc[table.date, "end"].values).all()
    values = {key: table.pivot(index="date", columns="symbol", values=key).sort_index(axis=1)
              for key in ("vision", "reversal", "actual")}
    future = (prices.shift(-5) / prices - 1).loc[expected]
    reverse = -prices.pct_change(5).loc[expected]
    np.testing.assert_allclose(values["actual"], future, atol=1e-12)
    np.testing.assert_allclose(values["reversal"], reverse, atol=1e-12)
    for key in ("vision", "reversal"):
        scores = values[key]
        assert scores.columns.equals(prices.columns) and scores.index.as_unit("ns").equals(expected)
        ranks = scores.rank(axis=1, method="first", ascending=False)
        gap = (future.where(ranks <= 2).mean(axis=1) - future.where(ranks >= 19).mean(axis=1))*100
        corr = scores.rank(axis=1).corrwith(future.rank(axis=1), axis=1)
        np.testing.assert_allclose(gap, weekly[key], atol=1e-9)
        np.testing.assert_allclose(corr, weekly[key+"_rho"], atol=1e-9)
        for day, line in ranks.iterrows():
            ordered = line.sort_values().index
            assert "+".join(ordered[:2]) == weekly.at[day, key+"_top"]
            assert "+".join(ordered[-2:]) == weekly.at[day, key+"_bottom"]
    print("Verified", len(table), "company outcomes and", len(expected), "weekly summaries.")
    check_neighbors(work, prices, table)
    # Re-score after leaving one name out. Keep original retrieval scores fixed.
    # Both sides still contain exactly two stocks.
    for omit in prices:
        ranks = values["vision"].drop(columns=omit).rank(axis=1, method="first", ascending=False)
        gap = (future.where(ranks <= 2).mean(axis=1) - future.where(ranks >= 18).mean(axis=1))*100
        print("Omit", omit, round(float(gap.mean()), 6))

    rng = np.random.default_rng(42)
    n = len(weekly)
    starts = rng.integers(0, n, size=(10000, (n+12)//13, 1))
    indices = ((starts+np.arange(13)) % n).reshape(10000, -1)[:, :n]
    for label, series in [("Spread", weekly.vision), ("Paired", weekly.vision-weekly.reversal)]:
        means = series.to_numpy()[indices].mean(axis=1)
        print(label, "13-week block range:", np.quantile(means, [0.025, 0.975]))


if __name__ == "__main__":
    verify("work")
