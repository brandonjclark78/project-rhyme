"""Check prices, ranks and all outcomes. Resample matched weeks together."""
from pathlib import Path
import numpy as np
import pandas as pd

from experiments.holdout import PANEL, SYMBOLS

METHODS = ["k100", "k1000", "reversal"]


def verify(work=PANEL.parent):
    with np.load(work / "panel.npz", allow_pickle=False) as data:
        days = pd.DatetimeIndex(data["dates"]).as_unit("ns")
        prices = pd.DataFrame({s: data[s]["close"] for s in SYMBOLS}, index=days)
        volume = pd.DataFrame({s: data[s]["volume"] for s in SYMBOLS}, index=days)
    scores = pd.read_csv(work/"audit.csv", parse_dates=["date", "end"])
    weekly = pd.read_csv(work/"weekly.csv", parse_dates=["date", "end"]).set_index("date")
    checks = prices.groupby(pd.Grouper(freq="W-FRI")).tail(1).loc["2009":"2011"].index
    valid = prices.rolling(39).count().eq(39) & volume.rolling(20).min().gt(0)
    valid_week = valid.loc[checks].all(axis=1)
    observed = prices.shift(-5).loc[checks].notna().all(axis=1)
    print("Planned", len(checks), "incomplete inputs",int((~valid_week).sum()),
          "unavailable outcomes on remaining weeks", int((valid_week & ~observed).sum()))
    checks = checks[valid_week & observed]
    assert weekly.index.as_unit("ns").equals(checks) and len(scores) == len(checks)*50
    assert (weekly.end.values == days[days.get_indexer(checks)+5].values).all()
    assert (scores.end.values == weekly.loc[scores.date,"end"].values).all()
    actual = (prices.shift(-5)/prices-1).loc[checks]
    def wide(k):
        f = scores.pivot(index="date", columns="symbol", values=k).sort_index(axis=1)
        assert f.index.as_unit("ns").equals(checks) and list(f.columns) == SYMBOLS
        assert np.isfinite(f.values).all()
        return f

    np.testing.assert_allclose(wide("actual"), actual, atol=1e-12)
    np.testing.assert_allclose(wide("reversal"), -prices.pct_change(5, fill_method=None).loc[checks], atol=1e-12)
    # Cross-check BOTH retrieval counts directly from the saved vectors.
    # Use a partial sort per query and pandas windows built on the full calendar.
    bank = np.stack([np.load(work / f"{s}.npy", allow_pickle=False) for s in SYMBOLS], axis=1)
    usable = valid.to_numpy()[38:38+len(bank)]
    np.testing.assert_array_equal(np.isfinite(bank).all(axis=2), usable)
    complete_outcomes = prices.rolling(6).count().eq(6).shift(-5, fill_value=False)
    changes = prices.shift(-5)/prices - 1
    predictions = {k: wide(f"k{k}").to_numpy() for k in (100, 1000)}
    differences = []
    for row, t in enumerate(days.get_indexer(checks)):
        past = (valid & complete_outcomes).to_numpy()[38:t-4]
        outcomes = changes.to_numpy()[38:t-4][past]
        sims = bank[t-38] @ bank[:t-42][past].T
        for j, values in enumerate(sims):
            boundaries = np.partition(values, [-1000, -100])
            for k in predictions:
                above = np.flatnonzero(values > boundaries[-k])
                tied = np.flatnonzero(values == boundaries[-k])[:k-len(above)]
                assert len(above) + len(tied) == k
                forecast = (outcomes[above].sum()+outcomes[tied].sum()) / k
                differences.append(abs(forecast-predictions[k][row,j]))
    print("Checked",len(differences),"estimates. Largest absolute difference",max(differences))
    if max(differences) >= 1e-10:
        mismatch = np.array(differences).reshape(-1, 2) >= 1e-10
        raise ValueError(f"Estimate mismatches for K=100 and 1000: {mismatch.sum(axis=0)}. "
                         "Check BLAS settings and similarity ties. See docs/holdout.md.")
    omissions = {}
    for key in METHODS:
        f = wide(key)
        rank = f.rank(axis=1, ascending=False, method="first")
        spread = (actual.where(rank<=5).mean(axis=1)-actual.where(rank>45).mean(axis=1))*100
        rho = f.rank(axis=1).corrwith(actual.rank(axis=1), axis=1)
        np.testing.assert_allclose(spread, weekly[key], atol=1e-9)
        np.testing.assert_allclose(rho, weekly[key+"_rho"], atol=1e-9)
        for date, r in rank.iterrows():
            order = r.sort_values().index
            assert "+".join(order[:5]) == weekly.at[date,key+"_top"]
            assert "+".join(order[-5:]) == weekly.at[date,key+"_bottom"]
        omissions[key] = {}
        for name in SYMBOLS:
            sub = f.drop(columns=name).rank(axis=1, ascending=False, method="first")
            delta = actual.where(sub<=5).mean(axis=1)-actual.where(sub>44).mean(axis=1)
            omissions[key][name] = 100*delta.mean()
    omitted = pd.DataFrame(omissions)
    print("Verified", len(scores), "outcomes on",len(weekly),"weeks")
    print("Leave-one-out ranges", omitted.agg(["min","max"]))
    for key in METHODS[1:]:
        d = omitted.k100-omitted[key]
        print("Omission vs",key,d.min(),d.max(),(d>0).sum())
    return weekly.reset_index()


def summary(f):
    # Keep gaps on the weekly grid, so a 13-week block always spans 13 weeks.
    week = pd.DatetimeIndex(f.date).to_period("W-FRI")
    grid = pd.period_range("2009-01-02","2011-12-30",freq="W-FRI")
    n = len(grid)
    print("First and last",f.date.iloc[0],f.date.iloc[-1],"overlaps",
          int((f.date.values[1:] < f.end.values[:-1]).sum()))
    blocks = np.random.default_rng(42).integers(n, size=(10000,(n+12)//13,1))
    ix = ((blocks+np.arange(13))%n).reshape(len(blocks),-1)[:,:n]
    for label, values in [*[(k, f[k]) for k in METHODS],
                          ("100-1000", f.k100-f.k1000),
                          ("100-reversal", f.k100-f.reversal),
                          ("1000-reversal", f.k1000-f.reversal)]:
        aligned = pd.Series(values.to_numpy(), index=week).reindex(grid).to_numpy()
        interval = np.quantile(np.nanmean(aligned[ix],axis=1), [0.025,0.975])
        annual = values.groupby(pd.to_datetime(f.date).dt.year).mean()
        print(label, annual.round(6).to_dict(), "mean", values.mean(), "positive",
              int((values>0).sum()), "ties", int((values==0).sum()), "interval", interval,
              "rho", f[label+"_rho"].mean() if label in METHODS else "-")
    print(f.groupby(pd.to_datetime(f.date).dt.year)[METHODS].agg(["count","median"]))


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["--summary"]:
        summary(pd.read_csv(Path("results/holdout-weekly.csv"), parse_dates=["date","end"]))
    elif not sys.argv[1:]:
        summary(verify())
    else:
        raise SystemExit("Use --summary or no arguments")

