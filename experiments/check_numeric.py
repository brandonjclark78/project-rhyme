"""Verify numerical vs image results from stored forecasts with Python 3.12 and NumPy."""
import csv
import math
import statistics as st
from collections import defaultdict
from pathlib import Path

import numpy as np


def read(folder,name):
    with (folder/(name+".csv")).open(newline="") as f:
        return list(csv.DictReader(f))


def verify(base=Path("results/weekly-study"), root=Path("results/numeric")):
    forecasts = read(root,"forecasts")
    numeric = {(r["date"],r["symbol"]):float(r["numeric"]) for r in forecasts}
    assert len(numeric)==len(forecasts)==7503
    days = defaultdict(list)
    for y in range(2001,2004):
        for r in read(base,"forecasts-"+str(y)):
            r["numeric"] = numeric.pop((r["date"],r["symbol"]))
            if r["actual"]:
                days[r["date"]].append(r)
    assert not numeric
    prior = [r for r in read(base,"weeks") if not r["reason"]]
    rows = read(root,"weeks")
    assert len(prior)==len(rows)==143
    models = ["numeric","original","real"]
    for old,row in zip(prior,rows):
        assert old["date"]==row["date"]
        f = days[row["date"]]
        k = math.floor(len(f)*.1+.5)
        assert len(f)==int(old["scored"])==int(row["stocks"])
        assert k==int(row["per_side"])
        for name in models:
            ordered = sorted(f,key=lambda r:(-float(r[name]),r["symbol"]))
            gap = st.mean(float(a["actual"])-float(b["actual"]) for a,b in zip(ordered[:k],ordered[-k:]))
            rho = st.correlation([float(r[name]) for r in f],[float(r["actual"]) for r in f],method="ranked")
            assert abs(gap-float(row[name]))<1e-12
            assert abs(rho-float(row[name+"_rho"]))<1e-12

    n = len(rows)
    start = np.random.default_rng(42).integers(0,n,(10000,36))
    counts = np.zeros((10000,n),dtype=int)
    for i in range(4):
        np.add.at(counts,(np.arange(10000)[:,None],(start[:,:len(range(i,n,4))]+i)%n),1)
    assert (counts.sum(axis=1)==n).all()
    def sr(values):
        x = np.asarray(values)
        sums = counts @ x
        variance = (counts @ (x*x)-sums*sums/n)/(n-1)
        return math.sqrt(52)*sums/n/np.sqrt(variance)

    baseline = sr([float(r["numeric"]) for r in rows])
    summary = read(root,"summary")
    assert len(summary)==12
    for result in summary:
        name, period = result["model"],result["period"]
        part = [r for r in rows if period=="all" or r["date"].startswith(period)]
        assert len(part)==int(result["weeks"])
        returns = [float(r[name]) for r in part]
        raw = [float(r["numeric"]) for r in part]
        ratio = math.sqrt(52)*st.mean(returns)/st.stdev(returns)
        expected = dict(annual_mean=st.mean(returns)*52,sharpe=ratio,
                        delta=ratio-math.sqrt(52)*st.mean(raw)/st.stdev(raw),
                        rank_corr=st.mean(float(r[name+"_rho"]) for r in part))
        if period=="all":
            expected["lower"],expected["upper"] = np.percentile(sr(returns)-baseline,[2.5,97.5])
        for field,value in expected.items():
            assert abs(value-float(result[field]))<1e-10, (field,value,result)
    print("Verified 7,503 predictions, 429 weekly spreads and correlations, and 12 summary rows")


if __name__=="__main__":
    verify()
