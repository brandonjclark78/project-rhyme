"""Neighbor-count sensitivity on the frozen twenty-stock experiment."""
from pathlib import Path

import numpy as np
import pandas as pd

from experiments.deciles import PANEL, START, SYMBOLS, query_rows, spread

COUNTS = (5, 10, 30, 100, 500, 1000)
REFERENCE = Path("results/deciles-weekly.csv")


def estimates(bank, close, counts=COUNTS):
    """One shared ranking, exact cosine on normalized vectors, oldest ties first."""
    if len(bank) != len(close) - START or bank.shape[1] != close.shape[1]:
        raise ValueError("Expected a chart for each stock and date from row 38")
    library = bank[:-5].reshape(-1, bank.shape[-1])
    if min(counts) < 1 or max(counts) > len(library):
        raise ValueError("Not enough completed matches or invalid count")
    sim = bank[-1] @ library.T
    order = np.argsort(-sim, axis=1, kind="stable")[:, :max(counts)]
    returns = (close[START+5:] / close[START:-5] - 1).ravel()
    if len(returns) != len(library):
        raise ValueError("Outcome grid does not match chart library")
    known = returns[order]
    return {k: known[:, :k].mean(axis=1) for k in counts}


def run(work=PANEL.parent):
    reference = pd.read_csv(REFERENCE).set_index("date")
    with np.load(work / "panel.npz", allow_pickle=False) as panel:
        dates = panel["dates"]
        prices = np.column_stack([panel[s]["close"] for s in SYMBOLS])
    qs = query_rows(dates)
    assert list(dates[qs].astype(str)) == reference.index.tolist()
    bank = np.stack([np.load(work / f"{s}.npy", allow_pickle=False) for s in SYMBOLS], axis=1)
    assert bank.shape == (qs[-1]-START+1, len(SYMBOLS), 384)
    np.testing.assert_allclose(np.linalg.norm(bank, axis=2), 1, atol=1e-5)
    weekly, audit = [], []
    for t in qs:
        z, x = bank[:t-START+1], prices[:t+1]
        scores = estimates(z, x)
        day = str(dates[t])
        original = reference.loc[day]
        assert original.end == str(dates[t+5])
        actual = prices[t+5]/prices[t]-1
        row = dict(date=day, end=original.end, reversal=original.reversal)
        for k, signal in scores.items():
            gap, hi, lo = spread(signal, actual)
            rho = pd.Series(signal).rank().corr(pd.Series(actual).rank())
            row[f"k{k}"] = round(float(gap), 9)
            row[f"rho{k}"] = round(float(rho), 9)
            if k == 1000:
                assert row["k1000"] == original.vision and row["rho1000"] == original.vision_rho
                assert "+".join(SYMBOLS[i] for i in hi) == original.vision_top
                assert "+".join(SYMBOLS[i] for i in lo) == original.vision_bottom
        weekly.append(row)
        for j, symbol in enumerate(SYMBOLS):
            audit.append([day, symbol, actual[j], *(scores[k][j] for k in COUNTS)])
    pd.DataFrame(audit, columns=["date", "symbol", "actual", *map(str, COUNTS)]).to_csv(
        work / "neighbor-scores.csv", index=False)
    return pd.DataFrame(weekly)


def summarize(frame):
    """Resample identical weekly blocks across all methods, including reversal."""
    n = len(frame)
    rng = np.random.default_rng(42)
    starts = rng.integers(n, size=(10000, (n+12)//13, 1))
    ix = ((starts + np.arange(13)) % n).reshape(len(starts), -1)[:, :n]
    for k in COUNTS:
        v = frame[f"k{k}"].to_numpy()
        annual = frame.groupby(frame.date.str[:4])[f"k{k}"].mean()
        print(k, "years", annual.round(5).to_dict(), "mean", v.mean(),
              "positive", int((v > 0).sum()), "rho", frame[f"rho{k}"].mean())
        for label in ("k1000", "reversal"):
            d = v - frame[label].to_numpy()
            bounds = np.quantile(d[ix].mean(axis=1), [0.025, 0.975])
            print("vs", label, "mean", d.mean(), "wins", int((d>0).sum()), "range", bounds)


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["--summary"]:
        result = pd.read_csv("results/neighbors-weekly.csv")
    elif not sys.argv[1:]:
        result = run()
        result.to_csv("work/neighbors-weekly.csv", index=False)
    else:
        raise SystemExit("Run with no arguments or --summary")
    summarize(result)
