"""Appendix D proxy sorts. Keep the original forecast universe at formation."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from experiments.numeric import BASE, YEARS, calibration, download, panel, digest, read
from experiments.weekly_score import weeks, outcomes
from experiments.holdout import SYMBOLS

OUT = Path("results/liquidity")
MODELS = ["real", "original", "numeric", "reversal"]
MEASURES = ["amihud", "dollars"]
GROUPS = ["q1","q2","q3","q4","q5"]


def measures(close, volume):
    if len(close)!=21 or len(volume)!=20:
        raise ValueError("Need 21 closes and 20 volumes")
    dollars = close[1:]*volume
    returns = close[1:]/close[:-1]-1
    assert np.isfinite(dollars).all() and (dollars>0).all() and np.isfinite(returns).all()
    return (np.abs(returns)*1e6/dollars).mean(axis=0), dollars.mean(axis=0)


def prepare():
    archive = Path("work/stocks.zip")
    archive.parent.mkdir(exist_ok=True)
    download(archive)
    calibration(archive)  # screen duplicate paths and archive member sizes
    days,bars,mask = panel()
    ref = json.loads((BASE/"inputs.json").read_text())["original"]
    for name,x in [("dates",days),("bars",bars),("mask",mask)]:
        assert digest(x)==ref[name],name
    old = read("weeks")
    assert old.date.tolist()==[str(days[t]) for t in weeks(days)]
    rows = []
    for t,w in zip(weeks(days),old.itertuples()):
        if pd.notna(w.reason):
            continue
        ids = np.flatnonzero(mask[t])
        assert len(ids)==w.queries and str(days[t+5])==w.end
        a,d = measures(bars["close"][t-20:t+1,ids],bars["volume"][t-19:t+1,ids])
        actual = outcomes(bars["close"][t:t+6])[0,ids]
        rows.append(pd.DataFrame(dict(date=w.date,symbol=np.asarray(SYMBOLS)[ids],
                                      amihud=a,dollars=d,check=actual)))
    proxies = pd.concat(rows,ignore_index=True)
    merged = join(proxies)
    np.testing.assert_allclose(merged.actual,merged.check,atol=1e-14,rtol=0,equal_nan=True)
    return proxies.drop(columns="check")


def join(proxies):
    keys = ["date","symbol"]
    kept = read("weeks").dropna(subset=["original"])
    assert len(kept)==143 and kept.reason.isna().all()
    prior = pd.concat([read(f"forecasts-{y}") for y in YEARS],ignore_index=True)
    numeric = pd.read_csv("results/numeric/forecasts.csv",float_precision="round_trip")
    prior = prior.merge(numeric,on=keys,how="left",validate="one_to_one")
    data = prior[prior.date.isin(kept.date)].merge(proxies,on=keys,how="outer",
                                                   indicator=True,validate="one_to_one")
    assert data._merge.eq("both").all() and np.isfinite(data[MODELS+MEASURES]).all().all()
    counts = data.groupby("date").actual.agg(["size","count"])
    np.testing.assert_array_equal(counts.index,kept.date)
    np.testing.assert_array_equal(counts.to_numpy(),kept[["queries","scored"]].to_numpy())
    return data.sort_values(keys).reset_index(drop=True)


def quintile(values, groups):
    # Input is sorted alphabetically within each week. Ties keep that order.
    series = values.groupby(groups)
    return (5*(series.rank(method="first")-.5)/series.transform("size")).astype(int)+1


def analyze(data):
    output, grids, weekly = [],[],[]
    for proxy in MEASURES:
        bucket = quintile(data[proxy],data.date)
        for model in MODELS:
            rank = quintile(data[model],[data.date,bucket])
            cells = data.groupby([data.date,bucket.rename("group"),rank.rename("rank")]).actual
            table = cells.agg(["size","count","mean"])
            assert len(table)==143*25
            returns = table["mean"].unstack("rank")
            spreads = (returns[5]-returns[1]).unstack("group")
            spreads.columns = GROUPS
            valid = spreads.dropna()
            assert len(valid)>0
            oriented = valid if proxy=="amihud" else valid.iloc[:,::-1]
            diff = (oriented.iloc[:,-1]-oriented.iloc[:,0]).to_numpy()
            n = len(diff)
            starts = np.random.default_rng(42).integers(n,size=(10000,(n+3)//4))
            draws = ((starts[:,:,None]+np.arange(4))%n).reshape(10000,-1)[:,:n]
            lo,hi = np.quantile(52*diff[draws].mean(axis=1),[.025,.975])
            record = dict(proxy=proxy,model=model,weeks=n,empty=int((table["count"]==0).sum()),
                          **(52*valid.mean()).to_dict(),hard_minus_easy=52*diff.mean(),
                          lower=lo,upper=hi,rising=bool((np.diff(oriented.mean())>0).all()))
            for year in YEARS:
                take = valid.index.str.startswith(str(year))
                record[f"n{year}"] = int(take.sum())
                record[f"gap{year}"] = 52*diff[take].mean()
            output.append(record)
            weekly.append(spreads.reset_index().assign(proxy=proxy,model=model))
            common = table[table.index.get_level_values("date").isin(valid.index)]
            grid = common.groupby(level=["group","rank"]).agg(
                observations=("mean","count"),annual=("mean",lambda s:52*s.mean()),
                min_names=("count","min"),max_names=("count","max"))
            grids.append(grid.reset_index().assign(proxy=proxy,model=model))
    return {"summary":pd.DataFrame(output),"weekly":pd.concat(weekly),"grids":pd.concat(grids)}


if __name__=="__main__":
    proxies = prepare()
    tables = analyze(join(proxies))
    OUT.mkdir(exist_ok=True,parents=True)
    for name,df in dict(proxies=proxies,**tables).items():
        df.to_csv(OUT/(name+".csv"),index=False,float_format="%.17g")
    print("Eligible",len(proxies))
    print(tables["summary"].to_string(index=False))
