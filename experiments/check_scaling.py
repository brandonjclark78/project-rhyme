"""Rebuild the scaling results from published predictions using Python 3.12 and NumPy."""
import math
import statistics as st
from collections import defaultdict
from pathlib import Path

import numpy as np

from experiments.check_numeric import read

ROOT = Path("results/chart-scaling")
BASE = Path("results/weekly-study")
VARIANTS = ["chart","price_only","volume_only"]
MODELS = ["numeric",*VARIANTS,"original","real"]


def verify():
    data = {}
    for y in range(2001,2004):
        for row in read(BASE,f"forecasts-{y}"):
            key = (row["date"],row["symbol"])
            assert key not in data
            data[key] = row
    assert len(data)==7503
    for folder,fields in [(Path("results/numeric"),["numeric"]),(ROOT,VARIANTS)]:
        todo = set(data)
        for row in read(folder,"forecasts"):
            key = (row["date"],row["symbol"])
            todo.remove(key)
            for field in fields:
                value = float(row[field])
                assert math.isfinite(value)
                data[key][field] = value
        assert not todo

    days = defaultdict(list)
    for (day,_),row in data.items():
        if row["actual"]:
            days[day].append(row)
    kept = [r for r in read(BASE,"weeks") if not r["reason"]]
    weekly = read(ROOT,"weeks")
    assert len(weekly)==len(kept)==143
    for old,row in zip(kept,weekly):
        assert old["date"]==row["date"]
        group = days[row["date"]]
        k = math.floor(len(group)/10+.5)
        assert len(group)==int(old["scored"])==int(row["stocks"]) and k==int(row["per_side"])
        for model in MODELS:
            ordered = sorted(group,key=lambda r:(-float(r[model]),r["symbol"]))
            gap = st.mean(float(a["actual"])-float(b["actual"]) for a,b in zip(ordered[:k],ordered[-k:]))
            rho = st.correlation([float(r[model]) for r in group],[float(r["actual"]) for r in group],
                                 method="ranked")
            assert abs(gap-float(row[model]))<1e-12
            assert abs(rho-float(row[model+"_rho"]))<1e-12

    n = len(weekly)
    counts = np.zeros((10000,n),dtype=int)
    starts = np.random.default_rng(42).integers(n,size=(10000,36))
    for i in range(4):
        np.add.at(counts,(np.arange(10000)[:,None],(starts[:,:len(range(i,n,4))]+i)%n),1)
    assert np.all(counts.sum(axis=1)==n)

    def resample(values):
        x = np.array(values)
        sums = counts @ x
        var = (counts @ (x*x)-sums*sums/n)/(n-1)
        return math.sqrt(52)*sums/n/np.sqrt(var)

    summary = read(ROOT,"summary")
    assert len(summary)==24 and len({(r["period"],r["model"]) for r in summary})==24
    for result in summary:
        model, period = result["model"],result["period"]
        ref = "chart" if model in ["original","real"] else "numeric"
        assert result["reference"]==ref
        part = [r for r in weekly if period=="all" or r["date"].startswith(period)]
        assert len(part)==int(result["weeks"])
        x,y = [[float(r[k]) for r in part] for k in (model,ref)]
        sr = math.sqrt(52)*st.mean(x)/st.stdev(x)
        expected = dict(annual_mean=52*st.mean(x),sharpe=sr,
                        delta=sr-math.sqrt(52)*st.mean(y)/st.stdev(y),
                        rank_corr=st.mean(float(r[model+"_rho"]) for r in part))
        if period=="all":
            expected["lower"],expected["upper"] = np.percentile(resample(x)-resample(y),[2.5,97.5])
        for field,value in expected.items():
            assert abs(value-float(result[field]))<1e-10,(field,result)
    print("Verified 858 weekly spreads and correlations, 24 summary rows and paired intervals")


if __name__=="__main__":
    verify()
