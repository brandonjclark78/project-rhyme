"""Independent weekly checks. CSV only by default, optional masked replay."""
import argparse
from pathlib import Path
from statistics import correlation

import numpy as np
import pandas as pd


def read(root, name):
    return pd.read_csv(root/(name+".csv"),float_precision="round_trip")


def verify(root):
    weekly = read(root,"weeks")
    forecasts = pd.concat([read(root,f"forecasts-{y}") for y in range(2001,2004)])
    methods = ["original","real","shuffle-101","shuffle-202","shuffle-303","reversal"]
    assert not forecasts.duplicated(["date","symbol"]).any()
    assert weekly.date.is_unique and weekly.date.is_monotonic_increasing
    assert set(forecasts.date) <= set(weekly.date)
    assert (weekly.date < weekly.end).all()
    kept = weekly[weekly.reason.isna()].set_index("date").copy()
    assert set(kept.index) <= set(forecasts.date)
    for day,data in forecasts.groupby("date"):
        row = weekly.loc[weekly.date == day].iloc[0]
        assert row.queries == len(data) and row.scored == data.actual.count()
        ok = data.dropna(subset=["actual"])
        if day not in kept.index:
            assert len(ok)<40 or ok[methods+["actual"]].nunique().min()<2
            continue
        assert len(ok)>=40 and row.library>=1000
        for method in methods:
            rho = correlation(ok[method].tolist(),ok.actual.tolist(),method="ranked")
            assert abs(row[method]-rho) < 1e-12
    kept["mean_shuffle"] = (kept["shuffle-101"]+kept["shuffle-202"]+kept["shuffle-303"])/3
    metrics = methods+["mean_shuffle"]
    values = kept[metrics].to_numpy()
    deltas = values[:,[1]]-values
    n = len(kept)
    starts = np.random.default_rng(42).integers(0,n,(10000,(n+3)//4))
    counts = np.zeros((10000,n),dtype=np.int32)
    for offset in range(4):
        width = len(range(offset,n,4))
        np.add.at(counts,(np.arange(10000)[:,None],(starts[:,:width]+offset)%n),1)
    assert (counts.sum(axis=1)==n).all()
    summary = read(root,"summary").set_index("method").loc[metrics]
    assert (summary.weeks == n).all()
    np.testing.assert_allclose(summary["mean"],values.mean(axis=0),atol=1e-12)
    np.testing.assert_allclose(summary.real_minus,deltas.mean(axis=0),atol=1e-12)
    np.testing.assert_allclose(summary[["lower","upper"]].to_numpy().T,
                               np.percentile(counts @ deltas/n,[2.5,97.5],axis=0),atol=1e-12)
    for _,row in read(root,"periods").iterrows():
        choose = kept.index.str.startswith(row.period[-4:])
        if row.period.startswith("omit"):
            choose = ~choose
        assert choose.sum() == row.weeks
        np.testing.assert_allclose(row[metrics].astype(float),values[choose].mean(axis=0),atol=1e-12)
    examples = read(root,"examples")
    assert (examples.match < examples.known).all() and (examples.known <= examples.date).all()
    print("Verified", n, "weeks,", len(forecasts), "stock rows and paired intervals")
    return forecasts, weekly


def replay(inputs, forecasts, weekly):
    from experiments.weekly_score import load_inputs
    days, close, mask, vectors, _ = load_inputs(inputs)
    date_idx, tickers = np.where(mask)
    symbols = np.load(inputs/"weekly-original"/"panel.npz")["symbols"]
    calendar = pd.Series(pd.to_datetime(days))
    fridays = calendar + pd.to_timedelta((4-calendar.dt.weekday)%7,unit="D")
    last = calendar.groupby(fridays).idxmax()
    expected = [str(days[i]) for i in last if "2001" <= str(days[i])[:4] <= "2003"]
    assert expected == weekly.date.tolist()
    matches = 0
    for row in weekly.itertuples():
        t = int(np.searchsorted(days,np.datetime64(row.date)))
        assert str(days[t+5]) == row.end
        query = np.flatnonzero(date_idx == t)
        assert len(query) == row.queries
        hidden = close.copy()
        hidden[t+1:] = np.nan
        valid = np.isfinite(hidden) & (hidden>0)
        complete = np.logical_and.reduce([valid[i:i+len(days)-5] for i in range(6)])
        known = np.nonzero(complete[date_idx,tickers])[0]
        assert len(known) == row.library and np.all(date_idx[known]+5 <= t)
        if len(known)<1000 or len(query)==0:
            continue
        stock = tickers[query]
        frame = forecasts[forecasts.date == row.date]
        assert frame.symbol.tolist() == symbols[stock].tolist()
        np.testing.assert_allclose(frame.reversal,1-close[t,stock]/close[t-5,stock],atol=1e-14)
        path = close[t:t+6,stock]
        actual = np.where((np.isfinite(path)&(path>0)).all(axis=0),path[-1]/path[0]-1,np.nan)
        np.testing.assert_allclose(frame.actual,actual,atol=1e-14)
        ret = hidden[date_idx[known]+5,tickers[known]]/hidden[date_idx[known],tickers[known]]-1
        for label,z in vectors.items():
            similarity = z[query] @ z[known].T
            threshold = np.partition(similarity,-1000,axis=1)[:,-1000]
            greater = similarity > threshold[:,None]
            tied = similarity == threshold[:,None]
            use = greater | (tied & (tied.cumsum(axis=1) <= (1000-greater.sum(axis=1))[:,None]))
            assert (use.sum(axis=1)==1000).all()
            matches += int(use.sum())
            np.testing.assert_allclose(frame[label],(use @ ret)/1000,rtol=0,atol=1e-13)
    print("Replayed",matches,"completed matches with all future prices masked")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--root",type=Path,default=Path("results/weekly-study"))
    p.add_argument("--inputs",type=Path)
    args = p.parse_args()
    data, scores = verify(args.root)
    if args.inputs:
        replay(args.inputs,data,scores)
