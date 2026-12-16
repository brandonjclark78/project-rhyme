"""Run the frozen weekly study from the five vector artifacts."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from experiments.weekly_vectors import MODELS, REV, SYMBOLS, digest

ROOT = Path("work/weekly-study")
OUT = Path("results/weekly-study")
METHODS = [*MODELS, "reversal"]
YEARS = [2001, 2002, 2003]


def load_inputs(root):
    manifests, vectors = {}, {}
    for model, seed in MODELS.items():
        path = root/("weekly-"+model)
        m = json.loads((path/"manifest.json").read_text())
        assert m["model"] == model and m["revision"] == REV
        if model != "original":
            run = m["training"]
            assert (run["shuffle_seed"], run["train"], run["validation"], run["steps"],
                    run["seed"]) == (seed, 3984, 198, 125, 42)
        with np.load(path/"panel.npz", allow_pickle=False) as data:
            days, close, mask = data["days"], data["close"], data["mask"]
            assert data["symbols"].tolist() == SYMBOLS
        assert mask.dtype == bool and mask.shape == close.shape == (len(days), len(SYMBOLS))
        assert np.all(days[1:] > days[:-1]) and digest(days) == m["dates"]
        assert digest(mask) == m["mask"] and mask.sum() == m["rows"]
        key = (m["dates"], m["bars"], m["mask"], m["sample"], digest(close))
        if not manifests:
            reference = key
        assert key == reference, "Model input mismatch"
        z = np.load(path/"vectors.npy", allow_pickle=False)
        assert z.shape == (m["rows"],384) and digest(z) == m["vectors"]
        z = z.astype(np.float64)
        z /= np.linalg.norm(z,axis=1,keepdims=True)
        assert np.isfinite(z).all()
        vectors[model], manifests[model] = z, m
    return days, close, mask, vectors, manifests


def weeks(days):
    idx = pd.DatetimeIndex(days)
    ends = idx.to_period("W-FRI")
    return np.flatnonzero((ends[1:] != ends[:-1]) & np.isin(idx.year[:-1], YEARS))


def outcomes(close):
    prices = np.where(np.isfinite(close) & (close > 0),close,np.nan)
    valid = np.lib.stride_tricks.sliding_window_view(np.isfinite(prices),6,axis=0).all(-1)
    y = np.full(prices.shape,np.nan)
    y[:-5] = np.where(valid,prices[5:]/prices[:-5]-1,np.nan)
    return y


def historical(t, dates, names, close):
    # Truncate prices at the query close before computing candidate returns.
    stop = np.searchsorted(dates,t-5,side="right")
    r = outcomes(close[:t+1])[dates[:stop],names[:stop]]
    keep = np.flatnonzero(np.isfinite(r))
    return keep, r[keep]


def nearest(x, query, pool, k=1000):
    if len(pool) < k:
        raise ValueError("Insufficient history")
    scores = x[query] @ x[pool].T
    return np.argsort(-scores,axis=1,kind="stable")[:,:k]


def correlations(frame):
    ok = frame.dropna(subset=["actual"])
    if len(ok) < 40:
        return {}, "fewer than 40 outcomes"
    assert np.isfinite(ok[METHODS].to_numpy()).all()
    ranks = ok[METHODS+["actual"]].rank(method="average")
    if ranks.nunique().min() < 2:
        return {}, "undefined correlation"
    return {name:ranks[name].corr(ranks.actual) for name in METHODS}, ""


def evaluate(days, close, mask, vectors):
    dates, names = np.nonzero(mask)  # date then ticker for stable ties
    forecasts, weekly, trace, exclusions = [], [], [], []
    for t in weeks(days):
        day = str(days[t])
        query = np.flatnonzero(dates == t)
        stocks = names[query]
        for j in np.flatnonzero(~mask[t]):
            exclusions.append((day,SYMBOLS[j],"ineligible chart"))
        pool, past = historical(t,dates,names,close)
        row = dict(date=day,end=str(days[t+5]),queries=len(query),library=len(pool))
        if len(pool) < 1000 or not len(query):
            weekly.append(dict(row,scored=0,reason="insufficient history or no queries"))
            continue
        part = pd.DataFrame(dict(date=day,symbol=np.asarray(SYMBOLS)[stocks],
                                 reversal=1-close[t,stocks]/close[t-5,stocks]))
        for label,x in vectors.items():
            chosen = nearest(x,query,pool)
            part[label] = past[chosen].mean(axis=1)
            assert (dates[pool[chosen]]+5 <= t).all()
            # First eligible ticker and its nearest match on each forecast date.
            i = chosen[0,0]
            j = pool[i]
            trace.append((day,SYMBOLS[stocks[0]],label,str(days[dates[j]]),
                          SYMBOLS[names[j]],str(days[dates[j]+5]),past[i]))
        # Join the following five sessions only after every prediction is fixed.
        part["actual"] = outcomes(close[t:t+6])[0,stocks]
        for symbol in part.loc[part.actual.isna(),"symbol"]:
            exclusions.append((day,symbol,"outcome unavailable"))
        rho, reason = correlations(part)
        weekly.append(dict(row,scored=part.actual.notna().sum(),reason=reason,**rho))
        forecasts.append(part)
    return (pd.concat(forecasts,ignore_index=True),pd.DataFrame(weekly),
            pd.DataFrame(trace,columns=["date","symbol","model","match","ticker","known","return5"]),
            pd.DataFrame(exclusions,columns=["date","symbol","reason"]))


def summarize(scores):
    kept = scores[scores.reason.fillna("") == ""].copy()
    kept["mean_shuffle"] = kept[[s for s in MODELS if s.startswith("shuffle")]].mean(axis=1)
    n = len(kept)
    if not n:
        raise ValueError("No eligible weeks")
    starts = np.random.default_rng(42).integers(n,size=(10000,(n+3)//4))
    draws = ((starts[:,:,None]+np.arange(4))%n).reshape(10000,-1)[:,:n]
    rows = []
    for method in [*METHODS,"mean_shuffle"]:
        diff = (kept.real-kept[method]).to_numpy()
        low, high = np.quantile(diff[draws].mean(axis=1),[.025,.975])
        rows.append(dict(method=method,weeks=n,mean=kept[method].mean(),
                         real_minus=diff.mean(),lower=low,upper=high))
    periods = {}
    for year in YEARS:
        subset = kept.date.str.startswith(str(year))
        for label,select in [(str(year),subset),("omit-"+str(year),~subset)]:
            periods[label] = dict(weeks=int(select.sum()),**kept.loc[select,METHODS+["mean_shuffle"]].mean())
    return pd.DataFrame(rows), pd.DataFrame.from_dict(periods,orient="index").rename_axis("period").reset_index()


def run(root=ROOT, out=OUT):
    days, close, mask, vectors, manifests = load_inputs(root)
    predictions, scores, trace, excluded = evaluate(days,close,mask,vectors)
    summary, periods = summarize(scores)
    out.mkdir(parents=True,exist_ok=True)
    (out/"inputs.json").write_text(json.dumps(manifests,indent=2)+"\n")
    tables = dict(weeks=scores,examples=trace,exclusions=excluded,summary=summary,periods=periods)
    for year in YEARS:
        tables[f"forecasts-{year}"] = predictions[predictions.date.str.startswith(str(year))]
    for name,table in tables.items():
        table.to_csv(out/(name+".csv"),index=False,float_format="%.17g")
    print(summary.to_string(index=False))
    print(periods.to_string(index=False))
    print("Coverage","insufficient" if summary.weeks.min() < 140 else "sufficient")
    print("Forecast rows",len(predictions),"exclusions",len(excluded))


if __name__ == "__main__":
    run()
