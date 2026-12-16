"""Keep the PR 20 numerical search fixed while changing price and volume scaling."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from experiments import numeric as baseline

OUT = Path("results/chart-scaling")
VARIANTS = ("chart", "price_only", "volume_only")
MODELS = ("numeric", *VARIANTS, "original", "real")


def scaled(bars, mask, mean, sd, variant):
    if variant not in VARIANTS:
        raise ValueError(variant)
    t, j = np.nonzero(mask)
    assert t.min() >= 38
    window = bars[t[:,None]-np.arange(38,-1,-1), j[:,None]]
    close = window["close"]
    ma = np.lib.stride_tricks.sliding_window_view(close,20,axis=1).mean(axis=2)
    daily = np.stack([ma if k=="ma20" else window[k][:,-20:] for k in baseline.FIELDS], axis=2)
    values = (daily-mean)/sd
    if variant in ("chart","price_only"):
        # In this archive adj_close == close. Use the same normalized range as render().
        p = daily[:,:,:5] / close[:,None,-20,None]
        lower = np.minimum(p[:,:,2].min(axis=1), p[:,:,4].min(axis=1))
        upper = np.maximum(p[:,:,1].max(axis=1), p[:,:,4].max(axis=1))
        values[:,:,:5] = (p-lower[:,None,None])/np.maximum(upper-lower,1e-10)[:,None,None]
    if variant in ("chart","volume_only"):
        vol = daily[:,:,5]
        values[:,:,5] = vol/vol.max(axis=1,keepdims=True)
    x = values.reshape(len(t),120)
    length = np.linalg.norm(x,axis=1,keepdims=True)
    assert np.isfinite(length).all() and (length>0).all()
    return x/length


def summarize(weekly):
    n = len(weekly)
    starts = np.random.default_rng(42).integers(n,size=(10000,(n+3)//4))
    draws = ((starts[:,:,None]+np.arange(4))%n).reshape(10000,-1)[:,:n]
    boot = {name:baseline.sharpe(weekly[name].to_numpy()[draws]) for name in MODELS}
    results = []
    for period in ["all",*map(str,baseline.YEARS)]:
        part = weekly if period=="all" else weekly[weekly.date.str.startswith(period)]
        for name in MODELS:
            ref = "chart" if name in ("original","real") else "numeric"
            r = part[name].to_numpy()
            lo,hi = (np.quantile(boot[name]-boot[ref],[.025,.975])
                     if period=="all" else (np.nan,np.nan))
            results.append(dict(period=period, model=name, reference=ref, weeks=len(part),
                                annual_mean=52*r.mean(), sharpe=baseline.sharpe(r),
                                delta=baseline.sharpe(r)-baseline.sharpe(part[ref].to_numpy()),
                                lower=lo,upper=hi,rank_corr=part[name+"_rho"].mean()))
    return pd.DataFrame(results)


def evaluate(predictions):
    weekly = pd.read_csv(baseline.OUT/"weeks.csv",float_precision="round_trip")
    fixed = weekly.drop(columns=["numeric","numeric_rho"])
    for name in VARIANTS:
        data = predictions[["date","symbol",name]].rename(columns={name:"numeric"})
        scores,_ = baseline.evaluate(data)
        pd.testing.assert_frame_equal(scores.drop(columns=["numeric","numeric_rho"]),
                                      fixed,
                                      check_exact=False,atol=1e-12,rtol=0)
        weekly[name] = scores.numeric
        weekly[name+"_rho"] = scores.numeric_rho
    return weekly,summarize(weekly)


def run():
    archive = Path("work/stocks.zip")
    archive.parent.mkdir(exist_ok=True)
    baseline.download(archive)
    mean,sd,n,fingerprint = baseline.calibration(archive)
    scale = pd.read_csv(baseline.OUT/"scale.csv",float_precision="round_trip")
    assert scale.field.tolist()==baseline.FIELDS and (scale.rows==n).all()
    assert (scale.sha256==fingerprint).all()
    np.testing.assert_allclose(scale[["mean","sd"]],np.column_stack([mean,sd]),rtol=1e-12)
    days,bars,mask = baseline.panel()
    ref = json.loads((baseline.BASE/"inputs.json").read_text())["original"]
    for key,data in (("dates",days),("bars",bars),("mask",mask)):
        assert baseline.digest(data)==ref[key], key
    assert mask.sum()==ref["rows"]
    old = pd.read_csv(baseline.OUT/"forecasts.csv",float_precision="round_trip")
    replay = baseline.forecast(days,bars,mask,baseline.representation(bars,mask,mean,sd))
    pd.testing.assert_frame_equal(old,replay,check_exact=False,atol=1e-13,rtol=0)
    print("Historical numerical forecasts reproduced",len(old),flush=True)
    predictions = old[["date","symbol"]].copy()
    for name in VARIANTS:
        x = scaled(bars,mask,mean,sd,name)
        result = baseline.forecast(days,bars,mask,x)
        pd.testing.assert_frame_equal(result[["date","symbol"]],old[["date","symbol"]])
        predictions[name] = result.numeric
        print("Checked",name,len(result),flush=True)
    weekly,summary = evaluate(predictions)
    OUT.mkdir(parents=True,exist_ok=True)
    for name,table in dict(forecasts=predictions,weeks=weekly,summary=summary).items():
        table.to_csv(OUT/(name+".csv"),index=False,float_format="%.17g")
    print(summary.to_string(index=False))


if __name__=="__main__":
    run()
