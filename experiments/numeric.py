"""Partial reproduction of Table B.5 on the fixed PR 18 forecast panel."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from experiments.deciles import download
from experiments.weekly_score import historical, nearest, outcomes, weeks
from experiments.weekly_vectors import SYMBOLS, digest, panel

BASE = Path("results/weekly-study")
OUT = Path("results/numeric")
FIELDS = ["open", "high", "low", "close", "ma20", "volume"]
MODELS = ["numeric", "original", "real"]
YEARS = (2001, 2002, 2003)


def calibration(archive):
    import exchange_calendars as xc
    days = xc.get_calendar("XNYS", start="1992-09-01", end="2001-01-31").sessions_in_range(
        "1992-10-01", "2000-12-31").tz_localize(None)
    pooled = []
    with ZipFile(archive) as z:
        for symbol in SYMBOLS:
            paths = [p for p in z.namelist() if Path(p).name.lower() == symbol.lower()+".us.txt"]
            if not paths or any(z.getinfo(p).file_size > 20000000 for p in paths):
                raise ValueError(symbol)
            if len(paths)>1 and len({hashlib.sha256(z.read(p)).digest() for p in paths}) != 1:
                raise ValueError("Conflicting duplicates for "+symbol)
            with z.open(paths[0]) as stream:
                df = pd.read_csv(stream, parse_dates=["Date"], index_col="Date")
            df.columns = df.columns.str.lower()
            df = df.reindex(days)[["open","high","low","close","volume"]].astype(float)
            close = df.close.where(np.isfinite(df.close) & (df.close>0))
            df["ma20"] = close.rolling(20).mean()
            valid = ((days.year>=1993) & np.isfinite(df).all(axis=1) & (df>0).all(axis=1)
                     & (df.high>=df[["open","close"]].max(axis=1))
                     & (df.low<=df[["open","close"]].min(axis=1)))
            pooled.append(df.loc[valid,FIELDS].to_numpy())
    data = np.vstack(pooled)
    mean, sd = data.mean(axis=0), data.std(axis=0)
    assert len(data)>0 and (sd>0).all()
    return mean, sd, len(data), digest(data)


def representation(bars, mask, mean, sd):
    t, j = np.nonzero(mask)
    assert min(t) >= 38
    # Every example uses only its 39 ending sessions, including 19 for MA warm-up.
    window = bars[t[:,None]-np.arange(38,-1,-1),j[:,None]]
    moving = np.lib.stride_tricks.sliding_window_view(window["close"],20,axis=1).mean(axis=2)
    daily = np.stack([moving if name=="ma20" else window[name][:,-20:] for name in FIELDS], axis=2)
    x = ((daily-mean)/sd).reshape(len(t),120)
    length = np.linalg.norm(x,axis=1,keepdims=True)
    assert np.isfinite(length).all() and (length>0).all()
    return x/length


def read(name):
    return pd.read_csv(BASE/(name+".csv"),float_precision="round_trip")


def forecast(days, bars, mask, x):
    close = bars["close"]
    dates, names = np.nonzero(mask)
    prior = pd.concat([read(f"forecasts-{y}") for y in YEARS])
    scores = read("weeks")
    assert scores.date.tolist() == [str(days[t]) for t in weeks(days)]
    predictions = []
    for t, row in zip(weeks(days),scores.itertuples()):
        ids = np.flatnonzero(dates==t)
        firms = names[ids]
        f = prior[prior.date==row.date].copy()
        assert str(days[t+5]) == row.end and len(ids) == row.queries == len(f)
        assert f.symbol.tolist() == np.asarray(SYMBOLS)[firms].tolist()
        pool, returns = historical(t,dates,names,close)
        assert len(pool) == row.library and (dates[pool]+5<=t).all()
        chosen = nearest(x,ids,pool)
        f["numeric"] = returns[chosen].mean(axis=1)
        # Independent threshold selection with stable ties and masked future prices.
        hidden = close.copy()
        hidden[t+1:] = np.nan
        valid = np.isfinite(hidden) & (hidden>0)
        complete = np.logical_and.reduce([valid[dates+i,names] for i in range(6)])
        known = np.flatnonzero(complete)
        np.testing.assert_array_equal(pool,known)
        sim = x[ids] @ x[known].T
        cutoff = np.partition(sim,-1000,axis=1)[:,[-1000]]
        high, equal = sim>cutoff, sim==cutoff
        use = high | (equal & (equal.cumsum(axis=1)<=1000-high.sum(axis=1,keepdims=True)))
        assert (use.sum(axis=1)==1000).all()
        ret = hidden[dates[known]+5,names[known]]/hidden[dates[known],names[known]]-1
        np.testing.assert_allclose(use @ ret/1000, f.numeric, atol=1e-13, rtol=0)
        actual = outcomes(close[t:t+6])[0,firms]
        np.testing.assert_allclose(f.actual,actual,rtol=0,atol=1e-14,equal_nan=True)
        assert f.actual.count()==row.scored
        predictions.append(f[["date","symbol","numeric"]])
    return pd.concat(predictions,ignore_index=True)


def spread(f, model):
    size = (len(f)+5)//10
    ordered = f.sort_values([model,"symbol"],ascending=[False,True])
    return ordered.actual.iloc[:size].mean()-ordered.actual.iloc[-size:].mean()


def sharpe(x):
    return np.sqrt(52)*x.mean(axis=-1)/x.std(axis=-1,ddof=1)


def evaluate(numeric):
    prior = pd.concat([read(f"forecasts-{y}") for y in YEARS])
    frame = prior.merge(numeric,on=["date","symbol"],how="outer",validate="one_to_one",indicator=True)
    assert frame._merge.eq("both").all() and np.isfinite(frame.numeric).all()
    scores = read("weeks")
    rows = []
    for w in scores[scores.reason.isna()].itertuples():
        f = frame[frame.date==w.date].dropna(subset=["actual"])
        assert len(f)==w.scored and len(f)>=40
        row = dict(date=w.date,stocks=len(f),per_side=(len(f)+5)//10)
        for name in MODELS:
            row[name] = spread(f,name)
            rho = f[name].rank().corr(f.actual.rank())
            if name != "numeric":
                assert abs(rho-getattr(w,name))<1e-12
            row[name+"_rho"] = rho
        rows.append(row)
    weekly = pd.DataFrame(rows)
    n = len(weekly)
    assert n==143 and weekly.stocks.sum()==7086
    starts = np.random.default_rng(42).integers(n,size=(10000,(n+3)//4))
    draws = ((starts[:,:,None]+np.arange(4))%n).reshape(10000,-1)[:,:n]
    ref = sharpe(weekly.numeric.to_numpy()[draws])
    results = []
    for period in ["all", *map(str,YEARS)]:
        d = weekly if period=="all" else weekly[weekly.date.str.startswith(period)]
        for name in MODELS:
            r = d[name].to_numpy()
            lo, hi = (np.quantile(sharpe(r[draws])-ref,[.025,.975])
                      if period=="all" else (np.nan,np.nan))
            results.append(dict(period=period,model=name,weeks=len(r),annual_mean=52*r.mean(),
                                sharpe=sharpe(r),delta=sharpe(r)-sharpe(d.numeric.to_numpy()),
                                lower=lo,upper=hi,rank_corr=d[name+"_rho"].mean()))
    return weekly, pd.DataFrame(results)


def run():
    archive = Path("work/stocks.zip")
    archive.parent.mkdir(exist_ok=True)
    download(archive)
    mean, sd, n, fingerprint = calibration(archive)
    days,bars,mask = panel()
    ref = json.loads((BASE/"inputs.json").read_text())["original"]
    for key,values in [("dates",days),("bars",bars),("mask",mask)]:
        if digest(values)!=ref[key]:
            raise ValueError("Mismatch with weekly study: "+key)
    x = representation(bars,mask,mean,sd)
    assert len(x)==ref["rows"]
    predictions = forecast(days,bars,mask,x)
    weekly, summary = evaluate(predictions)
    scale = pd.DataFrame(dict(field=FIELDS,mean=mean,sd=sd,rows=n,sha256=fingerprint))
    OUT.mkdir(exist_ok=True,parents=True)
    for name,table in dict(scale=scale,forecasts=predictions,weeks=weekly,summary=summary).items():
        table.to_csv(OUT/(name+".csv"),index=False,float_format="%.17g")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    run()
